import psycopg
import pytest

from dw_catalog_sync import CatalogError
from dw_catalog_sync.load import ecommerce_transaction
from dw_catalog_sync.pim_enrich import enrich, review
from dw_catalog_sync.pim_origin import extract_pim_origin, validate_row
from dw_catalog_sync.pim_rules import extract_candidates

from test_pim_evidence_ingest import add_products, seed_origin
from test_pim_origin import observation, origin
from test_postgres_integration import MIGRATIONS, migrated_databases, pim_databases, postgres_databases


PAPER = "BLOC FAB1264 ESBOZO A5 90G 60H VERT"


def test_contextual_paper_units_do_not_turn_opaque_percentages_into_facts():
    row = validate_row(origin(observations=[
        observation(descripcion=PAPER + " 25%", familia_cod="10", subfamilia_cod="0120")
    ]))
    candidates = extract_candidates(row)
    attributes = {c.field: c.value for c in candidates if c.operation == "ATTRIBUTE"}
    assert attributes == {"paper_size": "A5", "paper_weight": 90, "sheet_count": 60, "orientation": "PORTRAIT"}
    assert any(c.rule == "paper-material-binding" and c.review for c in candidates)


def test_conflicting_erp_color_codes_never_create_a_color_fact():
    row = validate_row(origin(observations=[
        observation(descripcion="OLEO VAN GOGH 40ML AMARILLO 224", clacol="AMARILLO 244", familia_cod="1")
    ]))
    candidates = extract_candidates(row)
    assert not any(c.operation == "COLOR" for c in candidates)
    assert any(c.rule == "color-code-conflict" for c in candidates)
    assert "color" not in next(c.value for c in candidates if c.operation == "MEMBERSHIP")


@pytest.fixture
def internal(pim_databases):
    p = MIGRATIONS / "20261211153000_pim_internal_resolution" / "migration.sql"
    with psycopg.connect(pim_databases.ecommerce_database_url, autocommit=True) as db:
        db.execute(p.read_text(encoding="utf-8"))
    seed_origin(pim_databases, [
        origin("00123", [observation(1, descripcion=PAPER, familia_cod="10")],
               catalog_status="BLOCKED", quality_reason="PVP_INVALID"),
        origin("00001", [observation(2, descripcion="ACUARELA VAN GOGH 10ML VERDE 675", clacol="VERDE 675")]),
    ], preview_only=("00001",))
    add_products(pim_databases, "00123", "00001")
    with psycopg.connect(pim_databases.ecommerce_database_url) as db:
        db.execute("UPDATE product SET commercial_status='APPROVED', erp_name=%s WHERE erp_code='00123'", (PAPER,))
    return pim_databases


def run(cfg, *, apply):
    verified = extract_pim_origin(cfg.dw_database_url)
    return enrich(cfg, apply=apply, expect_count=1, expect_sha256=verified.sha256)


def test_first_load_and_repeat_are_scoped_and_traceable(internal):
    dry = run(internal, apply=False)
    assert dry["blocked"] == 1
    assert dry["operations"]["MEMBERSHIP:pending"] == 1
    assert dry["fields"]["paper_weight:auto"] == 1
    with psycopg.connect(internal.ecommerce_database_url) as db:
        assert db.execute("SELECT count(*) FROM pim_evidence").fetchone()[0] == 0
    result = run(internal, apply=True)
    assert result["operations"] == dry["operations"]
    repeat = run(internal, apply=True)
    assert repeat["batch_id"] is None
    assert repeat["evidence"]["new"] == 0
    assert all(key.endswith(":existing") for key in repeat["operations"])
    with psycopg.connect(internal.ecommerce_database_url) as db:
        resolved = db.execute("""
            SELECT resolved FROM pim_resolve(ARRAY(SELECT id FROM product WHERE erp_code='00123'))
        """).fetchone()[0]
        assert resolved["attributes"]["paper_weight"]["value"] == 90
        assert resolved["attributes"]["paper_weight"]["sources"][0]["evidence_id"]
        assert resolved["attributes"]["sheet_count"]["value"] == 60
        assert resolved["range_id"] is None
        assert db.execute("SELECT count(*) FROM pim_evidence WHERE literal->>'prod_cod'='00001'").fetchone()[0] == 0


def test_shared_writer_lock_and_rollback(internal):
    with ecommerce_transaction(internal.ecommerce_database_url, dry_run=False):
        with pytest.raises(CatalogError, match="Another catalog writer"):
            run(internal, apply=True)
    with psycopg.connect(internal.ecommerce_database_url) as db:
        db.execute("""
            CREATE FUNCTION pg_temp.block_value() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'fixture failure'; END $$;
            CREATE TRIGGER test_fail BEFORE INSERT ON attribute_value FOR EACH ROW EXECUTE FUNCTION pg_temp.block_value()
        """)
        db.commit()
        with pytest.raises(psycopg.errors.RaiseException, match="fixture failure"):
            run(internal, apply=True)
        assert db.execute("SELECT count(*) FROM pim_evidence").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM pim_proposal").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM product WHERE product_type_id IS NOT NULL").fetchone()[0] == 0


def test_human_decision_requires_review_of_the_current_revision(internal):
    run(internal, apply=True)
    with psycopg.connect(internal.ecommerce_database_url) as db:
        pid = db.execute("SELECT id FROM pim_proposal WHERE operation='MEMBERSHIP'").fetchone()[0]
    preview = review(internal, [pid])
    assert preview["impact"]["changes"][0]["sku"] == "00123"
    with psycopg.connect(internal.ecommerce_database_url) as db:
        assert db.execute("SELECT count(*) FROM product_range").fetchone()[0] == 0
        db.execute("UPDATE product SET format='A5' WHERE erp_code='00123'")
    with pytest.raises(CatalogError, match="Catalog revision changed"):
        review(internal, [pid], decision="ACCEPTED", actor="reviewer",
               expected_revision=preview["impact"]["revision"], expected_impact=preview["impact_sha256"])
    preview = review(internal, [pid])
    decision = review(internal, [pid], decision="ACCEPTED", actor="reviewer",
                      expected_revision=preview["impact"]["revision"], expected_impact=preview["impact_sha256"])
    assert decision["decision"] == "ACCEPTED"
    with pytest.raises(CatalogError, match="already decided"):
        review(internal, [pid])


def test_new_source_does_not_replace_an_accepted_fact(internal):
    run(internal, apply=True)
    seed_origin(internal, [
        origin("00123", [observation(1, descripcion=PAPER.replace("90G", "120G"), familia_cod="10")])
    ])
    result = run(internal, apply=True)
    assert result["fields"]["paper_weight:pending"] == 1
    with psycopg.connect(internal.ecommerce_database_url) as db:
        assert db.execute("""
            SELECT decimal_value FROM attribute_value a
            JOIN attribute_definition d ON d.id=a.definition_id WHERE d.code='paper_weight'
        """).fetchone()[0] == 90


def test_equal_axes_keep_both_sources_and_conflict_does_not_fall_back(internal):
    run(internal, apply=True)
    with psycopg.connect(internal.ecommerce_database_url) as db:
        pid, brand, ev = db.execute("""
            SELECT id, brand_id, product_type_evidence_id FROM product WHERE erp_code='00123'
        """).fetchone()
        rid = db.execute("""
            INSERT INTO product_range(brand_id,code,name,evidence_id) VALUES (%s,'R','Range',%s) RETURNING id
        """, (brand, ev)).fetchone()[0]
        presentation = db.execute("""
            INSERT INTO range_presentation(range_id,code,name,evidence_id) VALUES (%s,'P','Presentation',%s) RETURNING id
        """, (rid, ev)).fetchone()[0]
        color = db.execute("""
            INSERT INTO range_color(range_id,code,name,evidence_id) VALUES (%s,'C','Color',%s) RETURNING id
        """, (rid, ev)).fetchone()[0]
        db.execute("""
            UPDATE product SET range_id=%s,range_presentation_id=%s,range_color_id=%s,
                membership_evidence_id=%s WHERE id=%s
        """, (rid, presentation, color, ev, pid))
        db.execute("""
            INSERT INTO attribute_value (definition_id,kind,state,range_id,presentation_id,color_id,sale_scope,evidence_id,int_value)
            SELECT d.id,d.kind,'VALUE',v.r,v.p,v.c,'BOTH',%s,v.n FROM attribute_definition d
            CROSS JOIN (VALUES (%s::uuid,NULL::uuid,NULL::uuid,25),(NULL,%s,NULL,60),(NULL,NULL,%s,60)) v(r,p,c,n)
            WHERE d.code='sheet_count'
        """, (ev, rid, presentation, color))
        read = "SELECT resolved->'attributes'->'sheet_count' FROM pim_resolve(ARRAY[%s::uuid])"
        assert db.execute(read, (pid,)).fetchone()[0]["sources"][0]["owner"] == "SKU"
        db.execute("DELETE FROM attribute_value WHERE product_id=%s AND kind='INTEGER'", (pid,))
        same = db.execute(read, (pid,)).fetchone()[0]
        assert same["value"] == 60 and len(same["sources"]) == 2
        db.execute("UPDATE attribute_value SET int_value=70 WHERE color_id=%s", (color,))
        conflict = db.execute(read, (pid,)).fetchone()[0]
        assert conflict["state"] == "CONFLICT" and conflict["value"] is None
        db.execute("UPDATE attribute_value SET state='UNKNOWN_EXCEPTION', int_value=NULL WHERE presentation_id=%s",
                   (presentation,))
        assert db.execute(read, (pid,)).fetchone()[0]["state"] == "CONFLICT"
        db.execute("DELETE FROM attribute_value WHERE color_id=%s", (color,))
        assert db.execute(read, (pid,)).fetchone()[0]["state"] == "UNKNOWN_EXCEPTION"
