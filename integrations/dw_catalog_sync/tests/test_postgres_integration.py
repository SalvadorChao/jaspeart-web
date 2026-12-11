from decimal import Decimal
import os
from pathlib import Path

import psycopg
import pytest
from psycopg.rows import dict_row

from dw_catalog_sync import CatalogError
from dw_catalog_sync.config import Settings
from dw_catalog_sync.dev_cleanup import clean_dev_residues, residual_sha256
from dw_catalog_sync.extract import extract_current_dw_catalog
from dw_catalog_sync.main import parse_args, run
import dw_catalog_sync.load as loader


ROOT = Path(__file__).resolve().parents[3]
MIGRATIONS = ROOT / "prisma" / "migrations"
BASE_SQL = (MIGRATIONS / "20260904191452_init_core_catalog_v0" / "migration.sql").read_text(encoding="utf-8")
WAVE_SQL = (MIGRATIONS / "20261209120000_wave1_catalog_contract" / "migration.sql").read_text(encoding="utf-8")
COMMERCIAL_SQL = (MIGRATIONS / "20261209180000_catalog_commercial_status" / "migration.sql").read_text(encoding="utf-8")
DW_SCHEMA = """
    CREATE SCHEMA dw;
    CREATE TABLE dw.fixture (
        prod_cod text PRIMARY KEY, descripcion text, marca_nombre text,
        familia_cod text, familia_nombre text, subfamilia_cod text, subfamilia_nombre text,
        tamano_cod text, formato text, precio_web numeric, catalog_status text, quality_reason text
    );
    CREATE TABLE dw.ecommerce_wave_producto (
        wave_code text, prod_cod text, decision_status text, PRIMARY KEY (wave_code, prod_cod)
    );
    CREATE VIEW dw.v_ecommerce_producto_v1 AS
        SELECT p.* FROM dw.fixture p
        WHERE EXISTS (
            SELECT 1 FROM dw.ecommerce_wave_producto a
            WHERE a.prod_cod = p.prod_cod AND a.decision_status = 'APPROVED'
        )
        AND current_setting('transaction_read_only') = 'on'
        AND current_setting('transaction_isolation') = 'repeatable read';
"""


@pytest.fixture
def postgres_databases():
    dw_url = os.getenv("JASPEART_TEST_DW_DATABASE_URL")
    ecommerce_url = os.getenv("JASPEART_TEST_ECOMMERCE_DATABASE_URL")
    if not dw_url or not ecommerce_url:
        pytest.skip("Set the two JASPEART_TEST database URLs for disposable local PostgreSQL databases")
    with psycopg.connect(dw_url) as dw, psycopg.connect(ecommerce_url) as ecommerce:
        for connection, name in ((dw, "jaspeart_dw_test"), (ecommerce, "jaspeart_ecommerce_test")):
            actual = connection.execute("SELECT current_database(), host(inet_server_addr()), inet_server_port()").fetchone()
            assert actual[0] == name and actual[1] in {"127.0.0.1", "::1"} and actual[2] != 5432
        dw.execute("DROP SCHEMA IF EXISTS dw CASCADE")
        dw.execute(DW_SCHEMA)
        ecommerce.execute("DROP SCHEMA public CASCADE")
        ecommerce.execute("CREATE SCHEMA public")
        ecommerce.execute(BASE_SQL)
    return Settings(dw_url, ecommerce_url, "test")


@pytest.fixture
def migrated_databases(postgres_databases):
    with psycopg.connect(postgres_databases.ecommerce_database_url, autocommit=True) as db:
        db.execute(WAVE_SQL)
        db.execute(COMMERCIAL_SQL)
    return postgres_databases


def add_product(dw, key, *, name="Original", wave="WAVE1"):
    dw.execute("""
        INSERT INTO dw.fixture VALUES
            (%s, %s, 'Marca', '01', 'Familia', '0002', 'Subfamilia',
             '0039', '37 ML', 9.1234, 'READY', 'READY')
    """, (key, name))
    dw.execute("INSERT INTO dw.ecommerce_wave_producto VALUES (%s, %s, 'APPROVED')", (wave, key))


def sync(settings, *args):
    return run(settings, parse_args(list(args)))


def test_postgres_pipeline_preserves_identity_ownership_and_timestamps(migrated_databases, monkeypatch):
    cfg = migrated_databases
    with psycopg.connect(cfg.dw_database_url) as dw:
        add_product(dw, "000A")
        add_product(dw, "A", wave="WAVE2")
        dw.execute("INSERT INTO dw.ecommerce_wave_producto VALUES ('WAVE2', '000A', 'APPROVED')")
        dw.execute("UPDATE dw.fixture SET familia_cod='02', familia_nombre='Otra' WHERE prod_cod='A'")
        add_product(dw, "excluded")
        dw.execute("UPDATE dw.ecommerce_wave_producto SET decision_status='EXCLUDED' WHERE prod_cod='excluded'")

    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        kept_id = db.execute("INSERT INTO product (erp_code, erp_name) VALUES ('000A', 'Previous') RETURNING id").fetchone()["id"]
        db.execute("INSERT INTO product (erp_code, erp_name, commerce_name) VALUES ('legacy', 'Name', 'Manual')")
    original_plan = loader._plan_master

    def assert_preview_readonly(cur, *args):
        cur.execute("SHOW transaction_read_only")
        assert cur.fetchone()["transaction_read_only"] == "on"
        return original_plan(cur, *args)

    with monkeypatch.context() as patch:
        patch.setattr(loader, "_plan_master", assert_preview_readonly)
        preview = sync(cfg)
    assert preview["source"]["approved_by_wave"] == {"WAVE1": 1, "WAVE2": 2}
    assert preview["sync"]["product"]["inserted"] == 1
    assert preview["sync"]["product"]["updated"] == 1
    assert preview["diagnostics"]["destination_outside_contract"] == 1

    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        assert db.execute("SELECT count(*) AS n FROM brand").fetchone()["n"] == 0
        assert db.execute("SELECT catalog_status FROM product WHERE erp_code = '000A'").fetchone()["catalog_status"] is None
    applied = sync(cfg, "--apply")
    assert applied["sync"] == preview["sync"]
    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        rows = {r["erp_code"]: r for r in db.execute("SELECT * FROM product")}
        assert set(rows) == {"000A", "A", "legacy"}
        assert rows["000A"]["id"] == kept_id
        assert rows["000A"]["family_id"] != rows["A"]["family_id"]
        assert rows["000A"]["subfamily_id"] == rows["A"]["subfamily_id"]
        assert rows["000A"]["price"] == Decimal("9.1234")
        assert rows["legacy"]["catalog_status"] is None
        db.execute("""
            UPDATE product
            SET is_published = true, commerce_name = 'Manual', slug = 'custom',
                short_description = 'Short', long_description = 'Long',
                vat_rate = 21, stock_quantity = 5, stock_status = 'IN_STOCK', stock_synced_at = now()
            WHERE erp_code = '000A'
        """)
        db.execute("UPDATE product SET is_published = true WHERE erp_code = 'A'")
        db.execute("INSERT INTO product_image (product_id, storage_key) VALUES (%s, 'existing')", (kept_id,))
        published = db.execute("SELECT * FROM product WHERE id=%s", (kept_id,)).fetchone()

    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("""
            UPDATE dw.fixture
            SET descripcion = ' ', marca_nombre = NULL, familia_nombre = NULL, subfamilia_cod = NULL,
                tamano_cod = '0040', formato = NULL, precio_web = NULL,
                catalog_status = 'BLOCKED', quality_reason = 'PVP_INVALID'
            WHERE prod_cod = '000A'
        """)
        dw.execute("DELETE FROM dw.ecommerce_wave_producto WHERE prod_cod='A'")
    update = sync(cfg, "--apply")
    assert update["sync"]["product_by_status"]["BLOCKED"]["updated"] == 1
    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        blocked = db.execute("SELECT * FROM product WHERE id=%s", (kept_id,)).fetchone()
        assert blocked["price"] is None
        assert blocked["is_published"] is False
        assert blocked["quality_reason"] == "PVP_INVALID"
        for col in (
            "erp_name", "brand_id", "family_id", "subfamily_id", "commerce_name",
            "slug", "short_description", "long_description", "vat_rate", "stock_quantity",
            "stock_status", "stock_synced_at",
        ):
            assert blocked[col] == published[col]
        assert (blocked["size_code"], blocked["format"]) == ("0040", None)
        assert blocked["price_synced_at"] > published["price_synced_at"]
        assert db.execute("SELECT count(*) AS n FROM product_image").fetchone()["n"] == 1
        absent = db.execute(
            "SELECT commercial_status, catalog_status, is_published FROM product WHERE erp_code='A'"
        ).fetchone()
        assert absent == {"commercial_status": "OUT_OF_SCOPE", "catalog_status": "READY", "is_published": False}
        assert update["diagnostics"]["reconciled_out_of_scope"] == 1

    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("""
            UPDATE dw.fixture SET precio_web = 10.1122, catalog_status = 'READY', quality_reason = 'READY'
            WHERE prod_cod = '000A'
        """)
    sync(cfg, "--apply")
    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        before = db.execute("SELECT * FROM product ORDER BY erp_code").fetchall()
    assert before[0]["price"] == Decimal("10.1122")
    assert before[0]["is_published"] is False
    assert before[0]["price_synced_at"] > blocked["price_synced_at"]
    assert sync(cfg, "--apply")["sync"]["product"]["unchanged"] == 1
    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        assert db.execute("SELECT * FROM product ORDER BY erp_code").fetchall() == before


def test_target_insert_without_description_is_rejected_before_writes(migrated_databases):
    cfg = migrated_databases
    with psycopg.connect(cfg.dw_database_url) as dw:
        add_product(dw, "000A")
        add_product(dw, "bad", name=None)
    with pytest.raises(CatalogError, match="Missing required description"):
        sync(cfg, "--apply")
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        assert db.execute("SELECT count(*) FROM product").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM brand").fetchone()[0] == 0


def test_contract_data_is_validated_even_beyond_preview_limit(migrated_databases):
    cfg = migrated_databases
    with psycopg.connect(cfg.dw_database_url) as dw:
        add_product(dw, "000A")
        add_product(dw, "bad")
        dw.execute("UPDATE dw.fixture SET precio_web=1.23456 WHERE prod_cod='bad'")
    with pytest.raises(CatalogError, match="cannot be stored exactly"):
        sync(cfg, "--limit", "1")


def test_wrong_view_type_is_rejected_before_processing(migrated_databases):
    cfg = migrated_databases
    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("DROP VIEW dw.v_ecommerce_producto_v1")
        dw.execute("""
            CREATE VIEW dw.v_ecommerce_producto_v1 AS
            SELECT 123 AS prod_cod, descripcion, marca_nombre, familia_cod, familia_nombre,
                   subfamilia_cod, subfamilia_nombre, tamano_cod, formato, precio_web, catalog_status, quality_reason
            FROM dw.fixture
        """)
    with pytest.raises(CatalogError, match="Invalid database type for catalog column prod_cod"):
        extract_current_dw_catalog(cfg.dw_database_url)


def test_writer_rolls_back_products_and_masters_on_database_error(migrated_databases):
    cfg = migrated_databases
    with psycopg.connect(cfg.dw_database_url) as dw:
        add_product(dw, "000A")
        add_product(dw, "ZZ-fail")
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        db.execute("ALTER TABLE product ADD CONSTRAINT fixture_fail CHECK (erp_code <> 'ZZ-fail')")
    with pytest.raises(psycopg.errors.CheckViolation, match="fixture_fail"):
        sync(cfg, "--apply")
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        for table in ("product", "brand", "family", "subfamily"):
            assert db.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 0


@pytest.mark.parametrize(("status", "price", "reason", "published"), [
    (None, None, None, True),
    (None, None, "READY", False),
    ("BLOCKED", None, "PVP_INVALID", True),
    ("BLOCKED", Decimal("1"), "PVP_INVALID", False),
    ("BLOCKED", None, None, False),
    ("BLOCKED", None, " \t", False),
    ("READY", None, "READY", False),
    ("READY", Decimal("NaN"), "READY", False),
    ("READY", Decimal("1"), None, False),
])
def test_database_constraints_reject_invalid_publication_and_quality(
    migrated_databases, status, price, reason, published
):
    with pytest.raises(psycopg.errors.CheckViolation, match="product_catalog_quality_check"):
        with psycopg.connect(migrated_databases.ecommerce_database_url) as db:
            db.execute("""
                INSERT INTO product (erp_code, erp_name, catalog_status, price, quality_reason, is_published)
                VALUES ('new', 'New', %s, %s, %s, %s)
            """, (status, price, reason, published))


@pytest.mark.parametrize("dependency", ["range", "subfamily", "view"])
def test_migration_aborts_before_losing_data_or_dependencies(postgres_databases, dependency):
    url = postgres_databases.ecommerce_database_url
    with psycopg.connect(url) as db:
        if dependency == "range":
            id_ = db.execute("INSERT INTO product_range (name) VALUES ('Range') RETURNING id").fetchone()[0]
            db.execute("INSERT INTO product_image (storage_key, range_id) VALUES ('image', %s)", (id_,))
        elif dependency == "subfamily":
            id_ = db.execute("INSERT INTO family (source_family_id, name) VALUES ('01', 'Family') RETURNING id").fetchone()[0]
            db.execute("INSERT INTO subfamily (source_subfamily_id, name, family_id) VALUES ('01', 'Subfamily', %s)", (id_,))
        else:
            db.execute("CREATE VIEW range_dependency AS SELECT range_id FROM product")
    with pytest.raises(psycopg.Error):
        with psycopg.connect(url, autocommit=True) as db:
            db.execute(WAVE_SQL)
    with psycopg.connect(url) as db:
        assert db.execute("SELECT to_regclass('product_range')").fetchone()[0] == "product_range"
        assert db.execute("SELECT to_regtype('catalog_status_enum')").fetchone()[0] is None


def seed_cleanup(db):
    db.execute("""
        INSERT INTO product (erp_code, erp_name, imported_from_dw_at)
        SELECT code, 'Legacy', now()
        FROM unnest(ARRAY['approved','000X','Y']) AS code
    """)


def test_dev_cleanup_requires_reviewed_exact_set_and_leaves_existing_approved_uuid(migrated_databases):
    url = migrated_databases.ecommerce_database_url
    with psycopg.connect(url) as db:
        seed_cleanup(db)
        kept = db.execute("SELECT id FROM product WHERE erp_code='approved'").fetchone()[0]
        db.execute("INSERT INTO brand (source_brand_id, name) VALUES ('Unused', 'Unused')")
    preview = clean_dev_residues(url, ["approved"])
    assert preview["erp_codes"] == ["000X", "Y"]
    assert preview["deleted"] == 0
    arguments = dict(apply=True, confirm_database="jaspeart_ecommerce_test", expected_count=2)
    with pytest.raises(CatalogError, match="differs from the reviewed set"):
        clean_dev_residues(url, ["approved"], expected_sha256=residual_sha256(["000X", "Z"]), **arguments)
    with psycopg.connect(url) as db:
        assert db.execute("SELECT count(*) FROM product").fetchone()[0] == 3
    assert clean_dev_residues(url, ["approved"], expected_sha256=preview["residual_sha256"], **arguments)["deleted"] == 2
    with psycopg.connect(url) as db:
        assert db.execute("SELECT id FROM product").fetchall() == [(kept,)]
        assert db.execute("SELECT count(*) FROM brand").fetchone()[0] == 1


@pytest.mark.parametrize("protection", ["image", "enrichment", "foreign_key", "vat"])
def test_dev_cleanup_stops_with_protected_products(migrated_databases, protection):
    url = migrated_databases.ecommerce_database_url
    with psycopg.connect(url) as db:
        seed_cleanup(db)
        kept = db.execute("SELECT id FROM product WHERE erp_code='Y'").fetchone()[0]
        if protection == "image":
            db.execute("INSERT INTO product_image (storage_key, product_id) VALUES ('manual', %s)", (kept,))
        elif protection == "enrichment":
            db.execute("UPDATE product SET commerce_name='Manual' WHERE id=%s", (kept,))
        elif protection == "vat":
            db.execute("UPDATE product SET vat_rate=21 WHERE id=%s", (kept,))
        else:
            db.execute("CREATE TABLE product_dependency (product_id uuid REFERENCES product(id) ON DELETE CASCADE)")
            db.execute("INSERT INTO product_dependency VALUES (%s)", (kept,))
    with pytest.raises(CatalogError, match="Protected products|Unreviewed product dependencies"):
        clean_dev_residues(
            url, ["approved"], apply=True, confirm_database="jaspeart_ecommerce_test", expected_count=2,
            expected_sha256=residual_sha256(["000X", "Y"]),
        )
    with psycopg.connect(url) as db:
        assert db.execute("SELECT count(*) FROM product").fetchone()[0] == 3


def test_destination_brand_collision_never_creates_a_second_brand(migrated_databases):
    cfg = migrated_databases
    with psycopg.connect(cfg.dw_database_url) as dw:
        add_product(dw, "000A")
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        db.execute("INSERT INTO brand (name) VALUES (' marca ')")
    with pytest.raises(CatalogError, match="Ambiguous destination brand"):
        sync(cfg, "--apply")
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        assert db.execute("SELECT count(*) FROM brand").fetchone()[0] == 1


def test_source_fingerprint_detects_membership_change_with_same_product_set(migrated_databases):
    cfg = migrated_databases
    with psycopg.connect(cfg.dw_database_url) as dw:
        add_product(dw, "000A")
    initial = sync(cfg)["source"]["sha256"]
    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("INSERT INTO dw.ecommerce_wave_producto VALUES ('WAVE2', '000A', 'APPROVED')")
    assert sync(cfg)["source"]["sha256"] != initial
    with pytest.raises(CatalogError, match="differs from reviewed snapshot"):
        sync(cfg, "--apply", "--expect-sha256", initial)
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        assert db.execute("SELECT count(*) FROM product").fetchone()[0] == 0


def test_parallel_writer_is_rejected_before_taking_a_source_snapshot(migrated_databases, monkeypatch):
    cfg = migrated_databases

    def unexpected_extract(*args, **kwargs):
        pytest.fail("A concurrent writer must not start a source snapshot")

    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        with db.cursor() as cur:
            loader.lock_catalog_writer(cur)
        monkeypatch.setattr("dw_catalog_sync.main.extract_current_dw_catalog", unexpected_extract)
        with pytest.raises(CatalogError, match="Another catalog writer"):
            sync(cfg, "--apply")


PIM_MIGRATION = MIGRATIONS / "20261211130000_pim_core" / "migration.sql"
PIM_SEED = MIGRATIONS / "20261211130100_pim_dictionaries" / "migration.sql"


def apply_pim_migrations(url):
    with psycopg.connect(url, autocommit=True) as db:
        db.execute(PIM_MIGRATION.read_text(encoding="utf-8"))
        db.execute(PIM_SEED.read_text(encoding="utf-8"))


@pytest.fixture
def pim_databases(migrated_databases):
    apply_pim_migrations(migrated_databases.ecommerce_database_url)
    return migrated_databases


def add_pim_evidence(db, fingerprint="fixture"):
    return db.execute("""
        INSERT INTO pim_evidence (source_kind, source_ref, locator, extracted_at, method, literal, fingerprint)
        VALUES ('MANUFACTURER', 'sample source', 'item', now(), 'IMPORT', '{"observed": true}', %s)
        RETURNING id
    """, (fingerprint,)).fetchone()[0]


def add_pim_catalog(db):
    brand = db.execute("INSERT INTO brand (name) VALUES ('One') RETURNING id").fetchone()[0]
    other_brand = db.execute("INSERT INTO brand (name) VALUES ('Two') RETURNING id").fetchone()[0]
    product = db.execute("""
        INSERT INTO product (erp_code, erp_name, brand_id, commercial_status, catalog_status, quality_reason)
        VALUES ('00001', 'Fixture', %s, 'PROVISIONAL', 'BLOCKED', 'PRICE_WEB_MISSING') RETURNING id
    """, (brand,)).fetchone()[0]
    evidence = add_pim_evidence(db)
    root, child, unrelated = (
        db.execute("""
            INSERT INTO product_range (brand_id, code, name, evidence_id)
            VALUES (%s, %s, %s, %s) RETURNING id
        """, (b, code, code, evidence)).fetchone()[0]
        for b, code in ((brand, "root"), (brand, "child"), (other_brand, "other"))
    )
    db.execute("UPDATE product_range SET parent_id = %s WHERE id = %s", (root, child))
    presentation = db.execute("""
        INSERT INTO range_presentation (range_id, code, name, evidence_id)
        VALUES (%s, 'tube', 'Tube', %s) RETURNING id
    """, (child, evidence)).fetchone()[0]
    color = db.execute("""
        INSERT INTO range_color (range_id, code, name, manufacturer_code, evidence_id)
        VALUES (%s, 'red', 'Red', '708', %s) RETURNING id
    """, (child, evidence)).fetchone()[0]
    return brand, other_brand, product, evidence, root, child, unrelated, presentation, color


def assert_rejected(db, error, statement, params=()):
    with pytest.raises(error), db.transaction():
        db.execute(statement, params)


def test_pim_preserves_previous_schema_and_sync_respects_enrichment(migrated_databases):
    cfg = migrated_databases
    with psycopg.connect(cfg.dw_database_url) as dw:
        add_product(dw, "000A")
    sync(cfg, "--apply")
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        product, brand = db.execute("""
            UPDATE product SET commerce_name = 'Manual', slug = 'catalog-product', short_description = 'Text'
            WHERE erp_code = '000A' RETURNING id, brand_id
        """).fetchone()
        db.execute("INSERT INTO product_image (product_id, storage_key) VALUES (%s, 'existing')", (product,))
        db.execute("CREATE TABLE product_before AS SELECT * FROM product")
        db.execute("CREATE TABLE image_before AS SELECT * FROM product_image")

    apply_pim_migrations(cfg.ecommerce_database_url)
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        assert db.execute("""
            SELECT to_jsonb(p) @> to_jsonb(previous) FROM product p JOIN product_before previous USING (id)
        """).fetchone() == (True,)
        assert db.execute("""
            SELECT to_jsonb(i) = to_jsonb(previous) FROM product_image i JOIN image_before previous USING (id)
        """).fetchone() == (True,)
        evidence = add_pim_evidence(db)
        product_range = db.execute("""
            INSERT INTO product_range (brand_id, code, name, evidence_id)
            VALUES (%s, 'series', 'Series', %s) RETURNING id
        """, (brand, evidence)).fetchone()[0]
        db.execute("""
            UPDATE product SET range_id = %s, membership_evidence_id = %s,
                product_type_id = (SELECT id FROM product_type WHERE code = 'OIL_PAINT'),
                product_type_evidence_id = %s, sale_form = 'INDIVIDUAL', sale_form_evidence_id = %s
            WHERE id = %s
        """, (product_range, evidence, evidence, evidence, product))
        attr = db.execute("""
            INSERT INTO attribute_value (definition_id, kind, state, range_id, sale_scope, evidence_id, decimal_value)
            SELECT id, kind, 'VALUE', %s, 'INDIVIDUAL', %s, 37 FROM attribute_definition WHERE code = 'volume'
            RETURNING id
        """, (product_range, evidence)).fetchone()[0]

    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("""UPDATE dw.fixture SET descripcion = 'ERP change', marca_nombre = 'Other ERP brand',
            catalog_status = 'BLOCKED', quality_reason = 'PRICE_WEB_MISSING', precio_web = NULL WHERE prod_cod = '000A'""")
    sync(cfg, "--apply")
    result = sync(cfg, "--apply")
    assert result["sync"]["product"]["unchanged"] == 1
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        assert db.execute("""
            SELECT p.id, p.erp_code, p.erp_name, p.commerce_name, p.catalog_status::text,
                   p.is_published, p.range_id, p.membership_evidence_id, p.sale_form::text, b.name
            FROM product p JOIN brand b ON b.id = p.brand_id WHERE erp_code = '000A'
        """).fetchone() == (
            product, "000A", "ERP change", "Manual", "BLOCKED", False, product_range, evidence,
            "INDIVIDUAL", "Other ERP brand",
        )
        assert db.execute("SELECT id, decimal_value, evidence_id FROM attribute_value").fetchall() == [
            (attr, Decimal("37"), evidence)
        ]
        assert db.execute("SELECT count(*) FROM product_image").fetchone() == (1,)


def test_pim_seed_and_natural_keys_are_idempotent(pim_databases):
    url = pim_databases.ecommerce_database_url
    with psycopg.connect(url, autocommit=True) as db:
        snapshots = {}
        for table in ("product_type", "technique", "color_family", "attribute_definition",
                      "attribute_option", "product_type_attribute"):
            snapshots[table] = db.execute(
                f"SELECT to_jsonb(t) FROM {table} t ORDER BY to_jsonb(t)"
            ).fetchall()
            assert snapshots[table]
        db.execute(PIM_SEED.read_text(encoding="utf-8"))
        for table, rows in snapshots.items():
            assert db.execute(f"SELECT to_jsonb(t) FROM {table} t ORDER BY to_jsonb(t)").fetchall() == rows
        assert db.execute("""
            SELECT count(*) FROM product_type WHERE code IN ('PENCIL', 'PAINTING_SUPPORT', 'DRAWING_MARKER')
        """).fetchone() == (3,)
        assert db.execute("""
            SELECT kind::text, magnitude, canonical_unit FROM attribute_definition WHERE code = 'stroke_width'
        """).fetchone() == ("NUMERIC_INTERVAL", "LENGTH", "mm")
        assert db.execute("SELECT count(*) FROM product").fetchone() == (0,)

    with psycopg.connect(url) as db:
        _, _, product, evidence, _, _, _, _, _ = add_pim_catalog(db)
        evidence_copy = """
            INSERT INTO pim_evidence (source_kind, source_ref, locator, extracted_at, method, literal, fingerprint)
            SELECT source_kind, source_ref, locator, now(), method, literal, fingerprint FROM pim_evidence
            WHERE id = %s ON CONFLICT (fingerprint) DO NOTHING
        """
        attr_upsert = """
            INSERT INTO attribute_value (definition_id, kind, state, product_id, sale_scope, evidence_id, text_value)
            SELECT id, kind, 'VALUE', %s, 'INDIVIDUAL', %s, '0/2' FROM attribute_definition WHERE code = 'brush_size'
            ON CONFLICT (product_id, definition_id) WHERE product_id IS NOT NULL
            DO UPDATE SET text_value = EXCLUDED.text_value RETURNING id
        """
        db.execute(evidence_copy, (evidence,))
        first = db.execute(attr_upsert, (product, evidence)).fetchone()
        db.execute(evidence_copy, (evidence,))
        assert db.execute(attr_upsert, (product, evidence)).fetchone() == first
        assert db.execute("SELECT count(*) FROM attribute_value").fetchone() == (1,)
        assert db.execute("SELECT count(*) FROM pim_evidence").fetchone() == (1,)
        assert db.execute("SELECT commercial_status::text, catalog_status::text, is_published FROM product").fetchone() == (
            "PROVISIONAL", "BLOCKED", False,
        )


def test_pim_membership_and_color_constraints(pim_databases):
    with psycopg.connect(pim_databases.ecommerce_database_url) as db:
        _, _, product, evidence, root, child, other, presentation, color = add_pim_catalog(db)
        assert_rejected(db, psycopg.errors.ForeignKeyViolation,
                        "UPDATE product_range SET parent_id = %s WHERE id = %s", (other, child))
        assert_rejected(db, psycopg.errors.CheckViolation,
                        "UPDATE product_range SET parent_id = %s WHERE id = %s", (child, root))
        assert_rejected(db, psycopg.errors.CheckViolation,
                        "UPDATE product_range SET parent_id = id WHERE id = %s", (root,))
        assert_rejected(db, psycopg.errors.CheckViolation,
                        "UPDATE product_range SET brand_id = (SELECT brand_id FROM product_range WHERE id = %s) WHERE id = %s",
                        (other, child))
        assert_rejected(db, psycopg.errors.CheckViolation, """
            UPDATE product SET range_id = %s, membership_evidence_id = %s WHERE id = %s
        """, (other, evidence, product))
        assert_rejected(db, psycopg.errors.CheckViolation,
                        "UPDATE product SET range_presentation_id = %s WHERE id = %s", (presentation, product))
        assert_rejected(db, psycopg.errors.ForeignKeyViolation, """
            UPDATE product SET range_id = %s, range_presentation_id = %s, membership_evidence_id = %s WHERE id = %s
        """, (root, presentation, evidence, product))
        assert_rejected(db, psycopg.errors.ForeignKeyViolation, """
            UPDATE product SET range_id = %s, range_color_id = %s, membership_evidence_id = %s WHERE id = %s
        """, (root, color, evidence, product))

        primary = db.execute("SELECT id FROM color_family WHERE code = 'RED'").fetchone()[0]
        secondary = db.execute("SELECT id FROM color_family WHERE code = 'PINK'").fetchone()[0]
        direct = """
            INSERT INTO color_classification (product_id, primary_family_id, evidence_id)
            VALUES (%s, %s, %s) RETURNING id
        """
        classification = db.execute(direct, (product, primary, evidence)).fetchone()[0]
        link_secondary = """
            INSERT INTO color_classification_secondary (classification_id, primary_family_id, family_id, evidence_id)
            VALUES (%s, %s, %s, %s)
        """
        assert_rejected(db, psycopg.errors.CheckViolation, link_secondary, (classification, primary, primary, evidence))
        assert_rejected(db, psycopg.errors.ForeignKeyViolation, link_secondary,
                        (classification, secondary, primary, evidence))
        db.execute(link_secondary, (classification, primary, secondary, evidence))
        assert_rejected(db, psycopg.errors.UniqueViolation, link_secondary, (classification, primary, secondary, evidence))

        set_membership = """
            UPDATE product SET range_id = %s, range_presentation_id = %s, range_color_id = %s,
                membership_evidence_id = %s WHERE id = %s
        """
        assert_rejected(db, psycopg.errors.CheckViolation, set_membership, (child, presentation, color, evidence, product))
        db.execute("DELETE FROM color_classification WHERE id = %s", (classification,))
        db.execute(set_membership, (child, presentation, color, evidence, product))
        assert_rejected(db, psycopg.errors.CheckViolation, direct, (product, primary, evidence))
        assert_rejected(db, psycopg.errors.ForeignKeyViolation, "DELETE FROM range_color WHERE id = %s", (color,))
        assert_rejected(db, psycopg.errors.CheckViolation,
                        "INSERT INTO technique_assignment (sale_scope, evidence_id) VALUES ('BOTH', %s)", (evidence,))
        assignment = db.execute("""
            INSERT INTO technique_assignment (product_id, sale_scope, evidence_id)
            VALUES (%s, 'BOTH', %s) RETURNING id
        """, (product, evidence)).fetchone()[0]
        assert db.execute("""
            SELECT count(*) FROM technique_assignment_member WHERE assignment_id = %s
        """, (assignment,)).fetchone() == (0,)


def test_pim_typed_values_reject_wrong_shapes_and_options(pim_databases):
    with psycopg.connect(pim_databases.ecommerce_database_url) as db:
        _, _, product, evidence, _, child, _, presentation, color = add_pim_catalog(db)
        insert_stroke = """
            INSERT INTO attribute_value (definition_id, kind, state, product_id, sale_scope, evidence_id, min_value, max_value)
            SELECT id, kind, 'VALUE', %s, 'INDIVIDUAL', %s, %s, %s
            FROM attribute_definition WHERE code = 'stroke_width' RETURNING id
        """
        for low, high in ((2, 1), (None, 1), (1, "NaN")):
            assert_rejected(db, psycopg.errors.CheckViolation, insert_stroke, (product, evidence, low, high))
        stroke = db.execute(insert_stroke, (product, evidence, Decimal("0.20"), Decimal("0.20"))).fetchone()[0]
        assert_rejected(db, psycopg.errors.UniqueViolation, insert_stroke, (product, evidence, 0, 1))
        assert_rejected(db, psycopg.errors.CheckViolation, """
            UPDATE attribute_definition SET canonical_unit = 'cm' WHERE code = 'stroke_width'
        """)
        assert_rejected(db, psycopg.errors.CheckViolation,
                        "UPDATE attribute_value SET state = 'UNKNOWN_EXCEPTION' WHERE id = %s", (stroke,))
        db.execute("""
            UPDATE attribute_value SET state = 'UNKNOWN_EXCEPTION', min_value = NULL, max_value = NULL WHERE id = %s
        """, (stroke,))
        assert_rejected(db, psycopg.errors.CheckViolation,
                        "UPDATE attribute_value SET range_id = %s WHERE id = %s", (child, stroke))
        assert_rejected(db, psycopg.errors.CheckViolation,
                        "UPDATE attribute_value SET product_id = NULL WHERE id = %s", (stroke,))

        other_option = db.execute("SELECT id FROM attribute_option WHERE code = 'OPAQUE'").fetchone()[0]
        insert_finish = """
            INSERT INTO attribute_value (definition_id, kind, state, color_id, sale_scope, evidence_id, option_id)
            SELECT id, kind, 'VALUE', %s, 'INDIVIDUAL', %s, %s FROM attribute_definition WHERE code = 'finish'
        """
        assert_rejected(db, psycopg.errors.ForeignKeyViolation, insert_finish, (color, evidence, other_option))
        assert_rejected(db, psycopg.errors.ForeignKeyViolation, """
            INSERT INTO attribute_value (definition_id, kind, state, presentation_id, sale_scope, evidence_id, text_value)
            SELECT id, 'TEXT', 'VALUE', %s, 'INDIVIDUAL', %s, '0.2' FROM attribute_definition WHERE code = 'stroke_width'
        """, (presentation, evidence))
        assert_rejected(db, psycopg.errors.CheckViolation, """
            INSERT INTO attribute_value (definition_id, kind, state, range_id, sale_scope, evidence_id, text_items)
            SELECT id, kind, 'VALUE', %s, 'INDIVIDUAL', %s, ARRAY['PR101', NULL]
            FROM attribute_definition WHERE code = 'pigments'
        """, (child, evidence))
        binder_value, binder_definition = db.execute("""
            INSERT INTO attribute_value (definition_id, kind, state, presentation_id, sale_scope, evidence_id)
            SELECT id, kind, 'VALUE', %s, 'INDIVIDUAL', %s FROM attribute_definition WHERE code = 'binder'
            RETURNING id, definition_id
        """, (presentation, evidence)).fetchone()
        good_option = db.execute("SELECT id FROM attribute_option WHERE definition_id = %s LIMIT 1",
                                 (binder_definition,)).fetchone()[0]
        member_insert = "INSERT INTO attribute_value_option (value_id, definition_id, option_id) VALUES (%s, %s, %s)"
        assert_rejected(db, psycopg.errors.ForeignKeyViolation, member_insert, (binder_value, binder_definition, other_option))
        db.execute(member_insert, (binder_value, binder_definition, good_option))
        assert_rejected(db, psycopg.errors.UniqueViolation, member_insert, (binder_value, binder_definition, good_option))
        assert_rejected(db, psycopg.errors.ForeignKeyViolation,
                        "UPDATE attribute_value SET state = 'NOT_APPLICABLE' WHERE id = %s", (binder_value,))


def test_pim_failed_write_rolls_back_the_batch(pim_databases):
    with psycopg.connect(pim_databases.ecommerce_database_url) as db:
        _, _, product, _, _, _, _, _, _ = add_pim_catalog(db)
        with pytest.raises(psycopg.errors.CheckViolation), db.transaction():
            evidence = add_pim_evidence(db, "failed-batch")
            db.execute("UPDATE product SET sale_form = 'SET', sale_form_evidence_id = %s WHERE id = %s",
                       (evidence, product))
            db.execute("""
                INSERT INTO attribute_value (definition_id, kind, state, product_id, sale_scope, evidence_id, decimal_value)
                SELECT id, kind, 'VALUE', %s, 'SET', %s, 'NaN' FROM attribute_definition WHERE code = 'volume'
            """, (product, evidence))
        assert db.execute("SELECT count(*) FROM pim_evidence WHERE fingerprint = 'failed-batch'").fetchone() == (0,)
        assert db.execute("SELECT sale_form FROM product WHERE id = %s", (product,)).fetchone() == (None,)
        assert db.execute("SELECT count(*) FROM attribute_value").fetchone() == (0,)


def test_pim_failed_migration_rolls_back_ddl(migrated_databases):
    with psycopg.connect(migrated_databases.ecommerce_database_url, autocommit=True) as db:
        original_id = db.execute("""
            INSERT INTO product (erp_code, erp_name) VALUES ('00001', 'Original') RETURNING id
        """).fetchone()[0]
        db.execute("CREATE TABLE pim_evidence (legacy_marker text)")
        with pytest.raises(psycopg.errors.DuplicateTable):
            db.execute(PIM_MIGRATION.read_text(encoding="utf-8"))
        db.execute("ROLLBACK")

        assert db.execute("SELECT id, erp_name FROM product WHERE erp_code = '00001'").fetchone() == (
            original_id, "Original",
        )
        assert db.execute("SELECT to_regtype('public.sale_form'), to_regclass('public.product_range')").fetchone() == (
            None, None,
        )
        assert db.execute("""
            SELECT count(*) FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = 'product' AND column_name = 'range_id'
        """).fetchone() == (0,)
