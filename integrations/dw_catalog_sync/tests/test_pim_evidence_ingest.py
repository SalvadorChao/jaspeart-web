from datetime import date

import psycopg
import psycopg.conninfo
import psycopg.errors
import pytest
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from dw_catalog_sync import CatalogError
from dw_catalog_sync.config import Settings
from dw_catalog_sync.pim_evidence import EvidenceRecord
from dw_catalog_sync.pim_evidence_cli import parse_args, run
import dw_catalog_sync.pim_evidence as evidence_module
from test_pim_origin import observation, origin
from test_postgres_integration import ROOT, add_pim_catalog, migrated_databases, pim_databases, postgres_databases

PROJECTION = """
    SELECT prod_cod, catalog_status, quality_reason, source_extract_month, source_row_count,
           master_state, referencia_fabricante, clacol, field_states, source_rows
    FROM dw.pim_origin_fixture
    WHERE {flag} AND current_setting('transaction_read_only') = 'on'
      AND current_setting('transaction_isolation') = 'repeatable read'
"""
DW_PIM = """
    CREATE TABLE dw.pim_origin_fixture (
        prod_cod varchar(50) PRIMARY KEY, catalog_status text, quality_reason text,
        source_extract_month date, source_row_count integer, master_state text,
        referencia_fabricante text, clacol text, field_states jsonb, source_rows jsonb,
        in_official boolean NOT NULL DEFAULT true, in_preview boolean NOT NULL DEFAULT true
    );
    CREATE VIEW dw.v_pim_articulo_origen_official_v1 AS {official};
    CREATE VIEW dw.v_pim_articulo_origen_preview_v1 AS {preview};
""".format(official=PROJECTION.format(flag="in_official"), preview=PROJECTION.format(flag="in_preview"))
COLUMNS = (
    "prod_cod", "catalog_status", "quality_reason", "source_extract_month", "source_row_count",
    "master_state", "referencia_fabricante", "clacol", "field_states", "source_rows",
)


def seed_origin(cfg, rows, *, preview_only=()):
    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("DROP VIEW IF EXISTS dw.v_pim_articulo_origen_official_v1, dw.v_pim_articulo_origen_preview_v1")
        dw.execute("DROP TABLE IF EXISTS dw.pim_origin_fixture")
        dw.execute(DW_PIM)
        for raw in rows:
            values = [Jsonb(raw[c]) if c in ("field_states", "source_rows") else raw[c] for c in COLUMNS]
            dw.execute(
                f"INSERT INTO dw.pim_origin_fixture ({', '.join(COLUMNS)}, in_official) "
                f"VALUES ({', '.join(['%s'] * len(COLUMNS))}, %s)",
                (*values, raw["prod_cod"] not in preview_only),
            )


def add_products(cfg, *codes):
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        brand = db.execute("INSERT INTO brand (name) VALUES ('Marca') ON CONFLICT DO NOTHING RETURNING id").fetchone()
        brand = brand[0] if brand else db.execute("SELECT id FROM brand LIMIT 1").fetchone()[0]
        for code in codes:
            db.execute("""
                INSERT INTO product (erp_code, erp_name, brand_id, commercial_status, catalog_status, quality_reason)
                VALUES (%s, 'Fixture', %s, 'PROVISIONAL', 'BLOCKED', 'PRICE_WEB_MISSING')
            """, (code, brand))


def ingest(cfg, *args):
    return run(cfg, parse_args(list(args)))


def evidence(cfg):
    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        return db.execute("SELECT * FROM pim_evidence ORDER BY locator").fetchall()


def standard_rows():
    return [
        origin("00123", [observation(1, referencia_fabricante="R-1", clacol="ROJO 07")]),
        origin("8712079417796", [observation(2, referencia_fabricante="R-2")],
               catalog_status="BLOCKED", quality_reason="PVP_INVALID"),
        origin("ABSENT1", source_extract_month=date(2026, 10, 1), master_state="ABSENT"),
        origin("CONFLICT1", [observation(3, referencia_fabricante="X1"), observation(4, referencia_fabricante="X2")]),
    ]


@pytest.fixture
def seeded(pim_databases):
    seed_origin(pim_databases, standard_rows())
    add_products(pim_databases, "00123", "8712079417796", "ABSENT1", "CONFLICT1")
    return pim_databases


def test_dry_run_is_default_and_never_writes(seeded):
    summary = ingest(seeded)

    assert summary["mode"] == "dry-run" and summary["catalog_mode"] == "OFFICIAL"
    assert summary["source"]["skus"] == 4 and summary["source"]["observations"] == 4
    assert summary["evidence"]["planned"] == summary["evidence"]["new"] == 8
    assert evidence(seeded) == []


def test_apply_is_idempotent_and_reruns_create_no_duplicates(seeded):
    first = ingest(seeded, "--apply")
    stored = evidence(seeded)
    second = ingest(seeded, "--apply")

    assert first["evidence"]["new"] == 8 and first["evidence"]["by_kind"]["erp_observation"]["new"] == 4
    assert second["evidence"]["new"] == 0 and second["evidence"]["existing"] == 8
    assert evidence(seeded) == stored
    assert {row["source_kind"] for row in stored} == {"ERP", "DW"} and {row["method"] for row in stored} == {"IMPORT"}


def test_blocked_absent_and_conflicting_skus_are_preserved(seeded):
    ingest(seeded, "--apply")
    by_locator = {row["locator"]: row["literal"] for row in evidence(seeded)}

    assert by_locator["sku:8712079417796"]["values"]["referencia_fabricante"] == "R-2"
    assert by_locator["sku:ABSENT1"]["master_state"] == "ABSENT" and by_locator["sku:ABSENT1"]["observations"] == []
    conflict = by_locator["sku:CONFLICT1"]
    assert conflict["field_states"]["referencia_fabricante"] == "CONFLICT"
    assert conflict["values"]["referencia_fabricante"] is None
    assert {by_locator[f"articulo_maestro:arti646.CSV:{n}"]["values"]["referencia_fabricante"] for n in (3, 4)} == {"X1", "X2"}


def test_unknown_codes_are_reported_and_leading_zeros_are_not_normalised(pim_databases):
    seed_origin(pim_databases, [origin("00123", [observation(1)]), origin("123", [observation(2)]), origin("999", [])])
    add_products(pim_databases, "00123")
    summary = ingest(pim_databases, "--apply")

    assert summary["reconciliation"] == {"known": 1, "unknown": 2, "unknown_sample": ["123", "999"]}
    assert {row["literal"]["prod_cod"] for row in evidence(pim_databases)} == {"00123"}
    with psycopg.connect(pim_databases.ecommerce_database_url) as db:
        assert db.execute("SELECT count(*) FROM product").fetchone()[0] == 1


def test_same_cut_with_new_observations_adds_only_new_evidence(seeded):
    ingest(seeded, "--apply")
    before = {row["fingerprint"]: row for row in evidence(seeded)}
    rows = standard_rows()
    rows[0] = origin("00123", [rows[0]["source_rows"][0], observation(9, referencia_fabricante="R-1", clacol="ROJO 07")])
    rows.append(origin("NEW1", [observation(10)]))
    seed_origin(seeded, rows)
    add_products(seeded, "NEW1")
    summary = ingest(seeded, "--apply")

    # New observation and refreshed state for 00123, plus observation and state for NEW1.
    assert summary["evidence"]["new"] == 4 and summary["evidence"]["existing"] == 7
    after = {row["fingerprint"]: row for row in evidence(seeded)}
    assert len(after) == 12 and all(after[key] == value for key, value in before.items())


def test_existing_enrichment_and_master_data_are_untouched(pim_databases):
    with psycopg.connect(pim_databases.ecommerce_database_url) as db:
        add_pim_catalog(db)
    seed_origin(pim_databases, [origin("00001", [observation(1, clacol="OTRO")])])
    tables = ("product", "product_range", "range_presentation", "range_color", "pim_evidence")

    def snapshot():
        with psycopg.connect(pim_databases.ecommerce_database_url) as db:
            return {t: db.execute(f"SELECT md5(string_agg(x::text, '|' ORDER BY x::text)) FROM {t} x").fetchone()[0] for t in tables}

    before = snapshot()
    summary = ingest(pim_databases, "--apply")
    after = snapshot()

    assert summary["evidence"]["new"] == 2
    assert {t: v for t, v in after.items() if t != "pim_evidence"} == {t: v for t, v in before.items() if t != "pim_evidence"}
    assert after["pim_evidence"] != before["pim_evidence"]


def test_failure_in_the_middle_rolls_back_the_whole_batch(seeded, monkeypatch):
    original = EvidenceRecord.parameters

    def broken(self, extracted_at):
        values = original(self, extracted_at)
        if self.locator == "sku:CONFLICT1":
            values["method"] = "NOT_A_METHOD"
        return values

    monkeypatch.setattr(evidence_module.EvidenceRecord, "parameters", broken)
    with pytest.raises(psycopg.Error):
        ingest(seeded, "--apply")
    assert evidence(seeded) == []


def test_official_and_preview_projections_share_evidence_without_duplicates(pim_databases):
    rows = [origin("00123", [observation(1)]), origin("PREVIEWONLY", [observation(2)])]
    seed_origin(pim_databases, rows, preview_only={"PREVIEWONLY"})
    add_products(pim_databases, "00123", "PREVIEWONLY")

    official = ingest(pim_databases, "--apply")
    preview = ingest(pim_databases, "--apply", "--mode", "PREVIEW")

    assert official["source"]["skus"] == 1 and official["evidence"]["new"] == 2
    assert preview["source"]["skus"] == 2
    assert (preview["evidence"]["new"], preview["evidence"]["existing"]) == (2, 2)
    assert len(evidence(pim_databases)) == 4


def test_preview_requires_an_explicit_local_environment(seeded):
    with pytest.raises(CatalogError, match="PREVIEW requires explicit"):
        ingest(Settings(seeded.dw_database_url, seeded.ecommerce_database_url), "--mode", "PREVIEW")


def test_ingestion_has_no_wave_dependency(seeded):
    with psycopg.connect(seeded.dw_database_url) as dw:
        dw.execute("DROP VIEW dw.v_ecommerce_producto_v1")
        dw.execute("DROP TABLE dw.ecommerce_wave_producto")
    assert ingest(seeded, "--apply")["evidence"]["new"] == 8


def test_expected_count_and_snapshot_guards_abort_before_writes(seeded):
    with pytest.raises(CatalogError, match="Expected 776 SKU"):
        ingest(seeded, "--apply", "--expect-count", "776")
    with pytest.raises(CatalogError, match="differs from reviewed snapshot"):
        ingest(seeded, "--apply", "--expect-sha256", "0" * 64)
    assert evidence(seeded) == []


def test_invalid_source_aborts_before_writes(seeded):
    with psycopg.connect(seeded.dw_database_url) as dw:
        dw.execute("UPDATE dw.pim_origin_fixture SET master_state = 'SINGLE' WHERE prod_cod = 'ABSENT1'")
    with pytest.raises(CatalogError, match="Row count does not match"):
        ingest(seeded, "--apply")
    assert evidence(seeded) == []


def test_wrong_column_type_is_rejected(seeded):
    with psycopg.connect(seeded.dw_database_url) as dw:
        dw.execute("DROP VIEW dw.v_pim_articulo_origen_official_v1")
        dw.execute("""
            CREATE VIEW dw.v_pim_articulo_origen_official_v1 AS
            SELECT prod_cod, catalog_status, quality_reason, source_extract_month::text AS source_extract_month,
                   source_row_count, master_state, referencia_fabricante, clacol, field_states, source_rows
            FROM dw.pim_origin_fixture
        """)
    with pytest.raises(CatalogError, match="Invalid database type"):
        ingest(seeded)


def test_missing_pim_schema_is_reported(migrated_databases):
    seed_origin(migrated_databases, standard_rows())
    with pytest.raises(CatalogError, match="PIM evidence schema"):
        ingest(migrated_databases)


ROLE = "jaspeart_pim_dw_reader"
ROLE_SCRIPT = ROOT.parent / "jaspeart-analytics" / "sql" / "dw" / "ecommerce" / "pim_articulo_origen_consumer_role.sql"


@pytest.mark.skipif(not ROLE_SCRIPT.exists(), reason="Sibling jaspeart-analytics repository not available")
def test_least_privilege_role_reads_only_the_two_projections(seeded):
    script = "".join(
        line for line in ROLE_SCRIPT.read_text(encoding="utf-8").splitlines(keepends=True)
        if not line.startswith("\\")
    )
    role_url = psycopg.conninfo.make_conninfo(seeded.dw_database_url, user=ROLE)
    try:
        with psycopg.connect(seeded.dw_database_url, autocommit=True) as admin:
            admin.execute(script)
            admin.execute(script)
        with psycopg.connect(role_url) as reader:
            reader.read_only = True
            reader.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
            assert reader.execute("SELECT count(*) FROM dw.v_pim_articulo_origen_official_v1").fetchone()[0] == 4
            reader.rollback()
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                reader.execute("SELECT 1 FROM dw.pim_origin_fixture")
            reader.rollback()
            reader.read_only = False
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                reader.execute("INSERT INTO dw.v_pim_articulo_origen_official_v1 (prod_cod) VALUES ('x')")
            reader.rollback()
        assert ingest(Settings(role_url, seeded.ecommerce_database_url, "test"), "--apply")["evidence"]["new"] == 8
    finally:
        with psycopg.connect(seeded.dw_database_url, autocommit=True) as admin:
            if admin.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (ROLE,)).fetchone():
                admin.execute(f"DROP OWNED BY {ROLE}")
                admin.execute(f"DROP ROLE {ROLE}")


def test_dry_run_after_apply_reports_everything_as_existing(seeded):
    ingest(seeded, "--apply")
    summary = ingest(seeded)

    assert summary["evidence"]["new"] == 0 and summary["evidence"]["existing"] == 8
