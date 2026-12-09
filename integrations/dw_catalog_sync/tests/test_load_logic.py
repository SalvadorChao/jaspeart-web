from dataclasses import replace
from decimal import Decimal

import pytest

from dw_catalog_sync import CatalogError
from dw_catalog_sync.extract import CatalogRow, ExtractionResult, validate_scope
from dw_catalog_sync.main import parse_args
from dw_catalog_sync.transform import transform_catalog_data


ROW = CatalogRow(
    "000A", "Escoda", "Marca", "01", "Familia", "0002", "Subfamilia",
    "0039", "37 ML", Decimal("9.1234"), "READY", "READY",
)


def test_product_code_remains_exact_and_opaque():
    rows = [ROW, replace(ROW, prod_cod=" A ")]
    memberships = [{"wave_code": "WAVE1", "prod_cod": row.prod_cod} for row in rows]
    validate_scope(rows, memberships)
    result = transform_catalog_data(ExtractionResult(rows, {"WAVE1": 2}, ""))
    assert [product.erp_code for product in result.products] == ["000A", " A "]


def test_membership_is_union_and_release_guard_is_optional():
    rows = [ROW, replace(ROW, prod_cod="00B")]
    memberships = [
        {"wave_code": "WAVE1", "prod_cod": "000A"},
        {"wave_code": "WAVE2", "prod_cod": "000A"},
        {"wave_code": "WAVE2", "prod_cod": "00B"},
    ]
    assert validate_scope(rows, memberships) == {"WAVE1": 1, "WAVE2": 2}
    with pytest.raises(CatalogError, match="Expected exclusively WAVE1"):
        validate_scope(rows, memberships, exclusive_wave="WAVE1", expected_count=2)


def test_same_number_of_rows_cannot_hide_scope_mismatch():
    with pytest.raises(CatalogError, match=r"Missing .1.: .*ZZ.*Unexpected .1.: .*000A"):
        validate_scope([ROW], [{"wave_code": "WAVE1", "prod_cod": "ZZ"}])


@pytest.mark.parametrize("code", [None, "", " \t", 123])
def test_invalid_product_identity(code):
    with pytest.raises(CatalogError, match="Invalid prod_cod"):
        validate_scope([replace(ROW, prod_cod=code)], [])


def test_duplicate_product_identity_fails():
    with pytest.raises(CatalogError, match="Duplicate prod_cod"):
        validate_scope([ROW, ROW], [{"wave_code": "WAVE1", "prod_cod": ROW.prod_cod}])


@pytest.mark.parametrize("price", [
    None, Decimal("NaN"), Decimal("Infinity"), Decimal("0"), Decimal("-1"),
    Decimal("1.23456"), Decimal("99999999999999.99996"), Decimal("100000000000000"),
])
def test_ready_requires_positive_finite_and_exact_price(price):
    row = replace(ROW, precio_web=price)
    with pytest.raises(CatalogError, match="price|Price"):
        transform_catalog_data(ExtractionResult([row], {}, ""))


@pytest.mark.parametrize(("status", "reason", "price"), [
    ("UNKNOWN", "READY", Decimal(1)),
    ("READY", "BLOCKED", Decimal(1)),
    ("BLOCKED", "PRICE_WEB_MISSING", Decimal(1)),
    ("BLOCKED", "READY", None),
    ("BLOCKED", " ", None),
    ("BLOCKED", None, None),
])
def test_quality_status_price_and_reason_must_agree(status, reason, price):
    row = replace(ROW, catalog_status=status, quality_reason=reason, precio_web=price)
    with pytest.raises(CatalogError):
        transform_catalog_data(ExtractionResult([row], {}, ""))


def test_subfamily_may_be_shared_by_independent_families():
    other = replace(ROW, prod_cod="2", familia_cod="02", familia_nombre="Otra")
    result = transform_catalog_data(ExtractionResult([ROW, other], {}, ""))
    assert result.subfamilies == {"0002": "Subfamilia"}
    assert [p.family_key for p in result.products] == ["01", "02"]
    assert [p.subfamily_key for p in result.products] == ["0002", "0002"]


@pytest.mark.parametrize(("attribute", "value", "message"), [
    ("familia_nombre", "Other", "Conflicting family"),
    ("subfamilia_nombre", "Other", "Conflicting subfamily"),
    ("marca_nombre", " MARCA", "Ambiguous source brand"),
    ("formato", "1 L", "Conflicting formats"),
])
def test_contract_rejects_conflicting_masters(attribute, value, message):
    other = replace(ROW, prod_cod="other", **{attribute: value})
    with pytest.raises(CatalogError, match=message):
        transform_catalog_data(ExtractionResult([ROW, other], {}, ""))


def test_incomplete_pairs_are_diagnosed_without_inventing_values():
    incomplete = replace(ROW, familia_nombre=None, subfamilia_cod=None, formato=None)
    result = transform_catalog_data(ExtractionResult([incomplete], {}, ""))
    assert result.families == {"01": None}
    assert result.subfamilies == {}
    assert result.products[0].size_code == ROW.tamano_cod
    assert result.products[0].format is None
    assert result.diagnostics["incomplete_family"] == 1
    assert result.diagnostics["incomplete_subfamily"] == 1
    assert result.diagnostics["size_without_governed_format"] == 1


def test_cli_defaults_to_dry_run_and_rejects_sample_writes():
    assert not parse_args([]).apply
    assert parse_args(["--limit", "3"]).limit == 3
    with pytest.raises(SystemExit) as failure:
        parse_args(["--apply", "--limit", "3"])
    assert failure.value.code == 2
