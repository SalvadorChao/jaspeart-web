import json

import psycopg
import pytest
from PIL import Image

from dw_catalog_sync import CatalogError
from dw_catalog_sync.load import ecommerce_transaction
from dw_catalog_sync.pim_acquire import BATCH_SOURCE, acquire, replay_cut
from dw_catalog_sync.pim_external import feed_records
from dw_catalog_sync.pim_origin import extract_pim_origin

from test_pim_enrich import internal
from test_postgres_integration import MIGRATIONS, migrated_databases, pim_databases, postgres_databases


def test_csv_preserves_identifiers_and_skips_empty_source_fields():
    rows = feed_records(b"Ref,Weight,Unmapped\n0012,,alpha\n", "csv", {
        "key": "Ref", "kind": "REFERENCIA_COMERCIAL",
        "fields": {"manufacturer_reference": "Ref", "paper_weight": "Weight", "external_attribute": "Unmapped"},
    })
    assert rows[0]["key"] == "0012"
    assert [(a["predicate"], a["literal"]) for a in rows[0]["assertions"]] == [
        ("manufacturer_reference", "0012"), ("external_attribute", "alpha")
    ]


def test_acquisition_preserves_canonical_and_replays(tmp_path, internal):
    db_url = internal.ecommerce_database_url
    migration = MIGRATIONS / "20261214120000_pim_acquisition" / "migration.sql"
    with psycopg.connect(db_url, autocommit=True) as db:
        before = db.execute("SELECT to_jsonb(p) FROM product p ORDER BY id").fetchall()
        db.execute(migration.read_text(encoding="utf-8"))
    cut = extract_pim_origin(internal.dw_database_url)
    plan = tmp_path / "plan.json"
    report = tmp_path / "report.html"
    source = {"code": "fixture", "editor": "Fixture", "kind": "MANUFACTURER", "home_url": "https://example.test/"}
    captures = [{"source": source, "url": "https://example.test/catalogue", "captured_at": "2026-12-14T12:00:00+01:00",
                 "rights_ref": "fixture grant", "access": "AUTHORIZED", "file": "source.json", "adapter": "json"},
                {"source": source, "url": "https://example.test/other", "captured_at": "2026-12-14T12:00:00+01:00",
                 "rights_ref": "fixture terms", "access": "REFERENCE_ONLY", "media_references": [
                     {"url": "https://example.test/other.png", "scope": "GAMA", "view": "BACK", "purpose": "DETAIL"}
                 ]}]
    plan.write_text(json.dumps({"captures": captures}), encoding="utf-8")
    Image.new("RGB", (5, 3)).save(tmp_path / "image.png")
    media = {"url": "https://example.test/image.png", "scope": "REFERENCIA_COMERCIAL", "view": "FRONT",
             "purpose": "PACKSHOT", "file": "image.png", "mime_type": "image/png", "rights_ref": "fixture retention grant"}
    rows = [{"key": key, "kind": "REFERENCIA_COMERCIAL", "locator": key,
             "media": [media], "assertions": []} for key in ("current", "future")]
    data = tmp_path / "source.json"
    data.write_text(json.dumps(rows), encoding="utf-8")
    args = {"expected_count": 1, "expected_hash": cut.sha256, "plan": plan, "storage": tmp_path / "store", "report": report}
    with pytest.raises(CatalogError, match="retention rights"):
        acquire(internal, **args, apply=True)
    media["retention_allowed"] = True
    data.write_text(json.dumps(rows), encoding="utf-8")
    preview = acquire(internal, **args, apply=False)
    assert preview["batch_id"] is None and not args["storage"].exists()
    with ecommerce_transaction(db_url, dry_run=False):
        with pytest.raises(CatalogError, match="Another catalog writer"):
            acquire(internal, **args, apply=True)
    loaded = acquire(internal, **args, apply=True)
    assert loaded == acquire(internal, **args, apply=True)
    assert loaded["assertions"] > 0 and loaded["records"] == {"REFERENCIA_COMERCIAL": 2}
    assert loaded["originals"] == 1 and loaded["media_references"] == 3
    with ecommerce_transaction(db_url, dry_run=True) as db:
        batch = db.execute("SELECT manifest FROM pim_batch WHERE source_ref=%s", (BATCH_SOURCE,)).fetchone()["manifest"]
        assert len(replay_cut(db, batch)) == 1
        assert batch["rows"][0]["row"]["catalog_status"] == "BLOCKED"
        assert db.execute("SELECT count(*) AS n FROM pim_proposal").fetchone()["n"] == 0
        assert db.execute("SELECT width, height FROM media_asset").fetchall() == [{"width": 5, "height": 3}]
        assert db.execute("SELECT count(*) AS n FROM pim_evidence WHERE external_record_id IS NOT NULL").fetchone()["n"] == 2
    with psycopg.connect(db_url) as db:
        assert db.execute("SELECT to_jsonb(p) FROM product p ORDER BY id").fetchall() == before
    assert "sin matching confirmado" in report.read_text(encoding="utf-8")
