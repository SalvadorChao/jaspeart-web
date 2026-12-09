from dataclasses import replace

import psycopg
import pytest
from psycopg.rows import dict_row

from dw_catalog_sync import CatalogError
from dw_catalog_sync.config import Settings, preview_environment
from dw_catalog_sync.extract import preview_manifest
from test_postgres_integration import (
    COMMERCIAL_SQL,
    WAVE_SQL,
    add_product,
    migrated_databases,
    postgres_databases,
    sync,
)


VIEWS = """
    CREATE VIEW dw.v_ecommerce_producto_preview_v1 AS
    SELECT p.* FROM dw.fixture p
    WHERE EXISTS (
        SELECT 1 FROM dw.ecommerce_wave_producto ewp
        WHERE ewp.prod_cod = p.prod_cod
          AND (
            ewp.decision_status = 'APPROVED'
            OR (ewp.wave_code = 'WAVE2' AND ewp.decision_status = 'CANDIDATE'
                AND ewp.prod_cod = ANY (ARRAY['preview','blocked']::text[]))
          )
    ) AND current_setting('transaction_read_only') = 'on'
      AND current_setting('transaction_isolation') = 'repeatable read';
"""


def seed_preview(cfg):
    with psycopg.connect(cfg.dw_database_url) as dw:
        add_product(dw, "approved")
        for code in ("preview", "blocked", "unlisted"):
            add_product(dw, code, wave="WAVE2")
        dw.execute("UPDATE dw.ecommerce_wave_producto SET decision_status='CANDIDATE' WHERE wave_code='WAVE2'")
        dw.execute("""
            UPDATE dw.fixture SET precio_web=NULL, catalog_status='BLOCKED', quality_reason='PVP_INVALID'
            WHERE prod_cod='blocked'
        """)
        dw.execute(VIEWS)


def ecommerce_rows(cfg):
    with psycopg.connect(cfg.ecommerce_database_url, row_factory=dict_row) as db:
        return {r["erp_code"]: r for r in db.execute("SELECT * FROM public.product")}


def test_preview_reconciles_scopes_and_preserves_identity_and_editorial_data(migrated_databases):
    cfg = migrated_databases
    seed_preview(cfg)
    assert sync(cfg, "--apply")["source"]["by_commercial_status"] == {"APPROVED": 1}
    official_uuid = ecommerce_rows(cfg)["approved"]["id"]
    preview = sync(cfg, "--mode", "PREVIEW")
    assert preview["source"]["by_commercial_status"] == {"APPROVED": 1, "PROVISIONAL": 2}
    assert preview["source"]["by_status"] == {"READY": 2, "BLOCKED": 1}
    assert preview["sync"]["product"]["inserted"] == 2
    assert len(ecommerce_rows(cfg)) == 1

    sync(cfg, "--mode", "PREVIEW", "--apply", "--expect-sha256", preview["source"]["sha256"])
    first = ecommerce_rows(cfg)
    assert set(first) == {"approved", "preview", "blocked"}
    assert first["approved"]["id"] == official_uuid
    assert first["preview"]["catalog_status"] == "READY"
    assert first["blocked"]["commercial_status"] == "PROVISIONAL"
    assert all(not row["is_published"] for row in first.values())
    assert sync(cfg, "--mode", "PREVIEW", "--apply")["sync"]["product"]["unchanged"] == 3
    assert ecommerce_rows(cfg) == first

    with pytest.raises(psycopg.errors.CheckViolation, match="product_commercial_publication_check"):
        with psycopg.connect(cfg.ecommerce_database_url) as db:
            db.execute("UPDATE product SET is_published=true WHERE erp_code='preview'")
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        db.execute("UPDATE product SET commerce_name='Manual', short_description='Editorial' WHERE erp_code='preview'")
        db.execute("INSERT INTO product_image(product_id,storage_key) VALUES (%s,'test-image')", (first["preview"]["id"],))
    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("UPDATE dw.ecommerce_wave_producto SET decision_status='APPROVED' WHERE prod_cod='preview'")
    official = sync(cfg, "--apply")
    assert official["diagnostics"]["reconciled_out_of_scope"] == 1
    promoted = ecommerce_rows(cfg)
    assert promoted["preview"]["commercial_status"] == "APPROVED"
    assert promoted["preview"]["id"] == first["preview"]["id"]
    assert promoted["preview"]["commerce_name"] == "Manual"
    assert promoted["preview"]["price_synced_at"] == first["preview"]["price_synced_at"]
    assert not promoted["preview"]["is_published"]
    assert promoted["blocked"]["commercial_status"] == "OUT_OF_SCOPE"
    assert promoted["blocked"]["id"] == first["blocked"]["id"]

    with psycopg.connect(cfg.ecommerce_database_url) as db:
        db.execute("UPDATE product SET is_published=true WHERE erp_code='preview'")
    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("UPDATE dw.ecommerce_wave_producto SET decision_status='EXCLUDED' WHERE prod_cod='preview'")
    sync(cfg, "--mode", "PREVIEW", "--apply")
    demoted = ecommerce_rows(cfg)
    assert demoted["preview"]["commercial_status"] == "OUT_OF_SCOPE"
    assert not demoted["preview"]["is_published"]
    assert demoted["preview"]["id"] == first["preview"]["id"]
    assert demoted["preview"]["short_description"] == "Editorial"
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        assert db.execute("SELECT count(*) FROM product_image WHERE product_id=%s", (first["preview"]["id"],)).fetchone()[0] == 1


@pytest.mark.parametrize("scenario,message", [
    ("missing", "PREVIEW view.*is unavailable"),
    ("extra", "Approved catalog mismatch"),
    ("omitted_official", "Approved catalog mismatch"),
    ("different_attributes", "PREVIEW and OFFICIAL attributes differ"),
])
def test_bad_preview_aborts_before_destination_writes(migrated_databases, scenario, message):
    cfg = migrated_databases
    seed_preview(cfg)
    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("DROP VIEW dw.v_ecommerce_producto_preview_v1")
        if scenario == "extra":
            dw.execute(VIEWS.replace(") AND current_setting", ") OR p.prod_cod = 'unlisted' AND current_setting", 1))
        elif scenario == "omitted_official":
            dw.execute(VIEWS.replace(") AND current_setting", ") AND p.prod_cod <> 'approved' AND current_setting", 1))
        elif scenario == "different_attributes":
            dw.execute(VIEWS.replace(
                "SELECT p.*",
                "SELECT p.prod_cod, 'Change'::text AS descripcion, marca_nombre, familia_cod, familia_nombre, "
                "subfamilia_cod, subfamilia_nombre, tamano_cod, formato, precio_web, catalog_status, quality_reason",
            ))
    with pytest.raises(CatalogError, match=message):
        sync(cfg, "--mode", "PREVIEW", "--apply")
    assert ecommerce_rows(cfg) == {}


@pytest.mark.parametrize("environment,uri", [
    (None, "postgresql://localhost:5432/jaspeart_ecommerce"),
    ("production", "postgresql://localhost:5432/jaspeart_ecommerce"),
    ("development", "postgresql://prod.example:5432/jaspeart_ecommerce"),
    ("development", "postgresql://127.0.0.1:5432/jaspeart_ecommerce_prod"),
    ("development", "postgresql://localhost/jaspeart_ecommerce"),
    ("development", "postgresql://localhost:5432/jaspeart_ecommerce?hostaddr=198.51.100.10"),
    ("test", "postgresql://127.0.0.1:5432/jaspeart_ecommerce_test"),
])
def test_preview_rejects_production_remote_or_ambiguous_destinations(environment, uri):
    with pytest.raises(CatalogError, match="PREVIEW"):
        preview_environment(Settings("unused", uri, environment))


def test_preview_manifest_preserves_opaque_codes():
    definition = (
        "ewp.wave_code = 'WAVE2'::text AND ewp.decision_status = 'CANDIDATE'::text AND "
        "ewp.prod_cod = ANY (ARRAY['001'::text, 'x,'']'::text])"
    )
    assert preview_manifest(definition) == ["001", "x,']"]
    with pytest.raises(CatalogError, match="Unsupported"):
        preview_manifest("ewp.decision_status = 'CANDIDATE'")


def test_preview_reconciliation_failure_rolls_back_upserts(migrated_databases):
    cfg = migrated_databases
    seed_preview(cfg)
    sync(cfg, "--apply")
    before = ecommerce_rows(cfg)
    with psycopg.connect(cfg.ecommerce_database_url) as db:
        db.execute("""
            ALTER TABLE product ADD CONSTRAINT fixture_disallow_exit
            CHECK (erp_code <> 'approved' OR commercial_status <> 'OUT_OF_SCOPE')
        """)
    with psycopg.connect(cfg.dw_database_url) as dw:
        dw.execute("UPDATE dw.ecommerce_wave_producto SET decision_status='EXCLUDED' WHERE prod_cod='approved'")
    with pytest.raises(psycopg.errors.CheckViolation, match="fixture_disallow_exit"):
        sync(cfg, "--mode", "PREVIEW", "--apply")
    assert ecommerce_rows(cfg) == before


def test_migration_safely_unpublishes_unverified_existing_products(postgres_databases):
    cfg = postgres_databases
    with psycopg.connect(cfg.ecommerce_database_url, autocommit=True) as db:
        db.execute(WAVE_SQL)
        old_id = db.execute("""
            INSERT INTO product(erp_code,erp_name,is_published,price,catalog_status,quality_reason)
            VALUES ('old','Old',true,1,'READY','READY') RETURNING id
        """).fetchone()[0]
        db.execute(COMMERCIAL_SQL)
    row = ecommerce_rows(cfg)["old"]
    assert row["id"] == old_id
    assert row["commercial_status"] == "OUT_OF_SCOPE"
    assert not row["is_published"]
