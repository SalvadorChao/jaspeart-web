from datetime import date

import pytest

from dw_catalog_sync import CatalogError
from dw_catalog_sync.pim_evidence import build_evidence
from dw_catalog_sync.pim_evidence_cli import parse_args
from dw_catalog_sync.pim_origin import derived_field_state, validate_row, validate_rows

MONTH = date(2026, 10, 1)


def observation(row=1, **values):
    base = {
        "source_file": "arti646.CSV", "source_row": row, "source_row_hash": f"hash{row}",
        "descripcion": "ACUARELA 10ML", "marca_cod": "0016", "familia_cod": "3",
        "subfamilia_cod": "0071", "tamano_cod": "0010", "referencia_fabricante": None, "clacol": None,
    }
    return {**base, **values}


def origin(code="00123", observations=(), **overrides):
    observations = list(observations)
    raw = {
        "prod_cod": code, "catalog_status": "READY", "quality_reason": "READY",
        "source_extract_month": MONTH if observations or overrides.get("master_state") == "ABSENT" else None,
        "source_row_count": len(observations),
        "master_state": {0: "NO_SNAPSHOT", 1: "SINGLE"}.get(len(observations), "MULTIPLE"),
        "field_states": {
            field: derived_field_state([o[field] for o in observations])
            for field in ("referencia_fabricante", "clacol")
        } if observations else {},
        "source_rows": observations,
    }
    for field in ("referencia_fabricante", "clacol"):
        values = {o[field] for o in observations} - {None}
        raw[field] = values.pop() if raw["field_states"].get(field) == "PRESENT" else None
    return {**raw, **overrides}


def test_exact_codes_and_literals_survive_validation_and_evidence():
    row = validate_row(origin("000123", [observation(referencia_fabricante=" Ref 7 ", clacol="ROJO 07")]))
    records = build_evidence(row)

    assert row.prod_cod == "000123"
    observed, state = records
    assert observed.literal["prod_cod"] == state.literal["prod_cod"] == "000123"
    assert observed.literal["values"]["referencia_fabricante"] == " Ref 7 "
    assert state.literal["values"] == {"referencia_fabricante": " Ref 7 ", "clacol": "ROJO 07"}
    assert observed.locator == "articulo_maestro:arti646.CSV:1"
    assert (observed.source_version, observed.source_hash) == ("2026-10-01", "hash1")


def test_fingerprint_ignores_operational_state_and_changes_with_evidence():
    base = validate_row(origin(observations=[observation(clacol="AZUL 1")]))
    blocked = validate_row(origin(
        observations=[observation(clacol="AZUL 1")], catalog_status="BLOCKED", quality_reason="PVP_INVALID",
    ))
    changed = validate_row(origin(observations=[observation(clacol="AZUL 2")]))

    assert [r.fingerprint for r in build_evidence(base)] == [r.fingerprint for r in build_evidence(blocked)]
    assert {r.fingerprint for r in build_evidence(base)}.isdisjoint(r.fingerprint for r in build_evidence(changed))


def test_absence_and_missing_snapshot_are_kept_as_facts():
    no_snapshot = build_evidence(validate_row(origin("A")))
    absent = build_evidence(validate_row(origin("B", source_extract_month=MONTH, master_state="ABSENT")))

    assert [r.kind for r in no_snapshot + absent] == ["sku_state", "sku_state"]
    assert no_snapshot[0].literal["master_state"] == "NO_SNAPSHOT" and no_snapshot[0].source_version is None
    assert absent[0].literal["master_state"] == "ABSENT" and absent[0].literal["source_row_count"] == 0
    assert absent[0].source_hash is None


def test_conflicts_and_partial_values_keep_every_observation():
    conflict = validate_row(origin(observations=[
        observation(1, referencia_fabricante="A1"), observation(2, referencia_fabricante="A2"),
    ]))
    partial = validate_row(origin("B", observations=[
        observation(1, clacol="ROJO"), observation(2),
    ]))

    assert conflict.field_states["referencia_fabricante"] == "CONFLICT" and conflict.referencia_fabricante is None
    assert partial.field_states["clacol"] == "PARTIAL" and partial.clacol is None
    kinds = [r.kind for r in build_evidence(conflict)]
    assert kinds == ["erp_observation", "erp_observation", "sku_state"]
    assert {r.literal["values"]["referencia_fabricante"] for r in build_evidence(conflict)[:2]} == {"A1", "A2"}


def test_incomplete_provenance_is_flagged_without_hiding_the_literal():
    row = validate_row(origin(observations=[observation(source_row_hash=None, clacol="ROJO")]))
    observed = build_evidence(row)[0]

    assert observed.literal["provenance_complete"] is False
    assert observed.literal["values"]["clacol"] == "ROJO"
    assert observed.source_hash is None and observed.locator == "articulo_maestro:00123:observation-1"


@pytest.mark.parametrize("change", [
    {"master_state": "SINGLE"},
    {"source_row_count": 3},
    {"field_states": {"clacol": "PRESENT", "referencia_fabricante": "PRESENT"}},
    {"clacol": "MADE UP"},
    {"source_extract_month": None},
    {"master_state": "UNKNOWN"},
    {"source_rows": "[]"},
])
def test_incoherent_contract_rows_are_rejected(change):
    with pytest.raises(CatalogError):
        validate_row(origin(observations=[observation(clacol="ROJO"), observation(2, clacol="ROJO")], **change))


def test_unknown_observation_shape_is_rejected():
    extra = observation()
    extra["inferred_family"] = "x"
    with pytest.raises(CatalogError, match="Malformed source observation"):
        validate_row(origin(observations=[extra]))
    with pytest.raises(CatalogError, match="Invalid source_row type"):
        validate_row(origin(observations=[observation(source_row="1")]))


def test_snapshot_level_integrity():
    with pytest.raises(CatalogError, match="Duplicate prod_cod"):
        validate_rows([origin("A"), origin("A")])
    with pytest.raises(CatalogError, match="mixes source extract months"):
        validate_rows([origin("A", [observation(1)]), {**origin("B", [observation(2)]), "source_extract_month": date(2026, 11, 1)}])
    with pytest.raises(CatalogError, match="more than one observation"):
        validate_rows([origin("A", [observation(1)]), origin("B", [observation(1)])])


def test_cli_defaults_to_official_dry_run():
    args = parse_args([])
    assert (args.apply, args.mode) == (False, "OFFICIAL")
    assert parse_args(["--apply", "--mode", "PREVIEW"]).apply is True
