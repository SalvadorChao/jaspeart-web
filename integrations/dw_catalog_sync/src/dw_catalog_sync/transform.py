from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, localcontext

from . import CatalogError
from .extract import ExtractionResult


@dataclass(frozen=True)
class ProductInput:
    erp_code: str
    erp_name: str | None
    brand_key: str | None
    family_key: str | None
    subfamily_key: str | None
    size_code: str | None
    format: str | None
    price: Decimal | None
    catalog_status: str
    quality_reason: str
    commercial_status: str


@dataclass(frozen=True)
class TransformResult:
    brands: dict[str, str]
    families: dict[str, str | None]
    subfamilies: dict[str, str | None]
    products: list[ProductInput]
    diagnostics: dict[str, int]


def _informed(value: str | None) -> str | None:
    return value if value is not None and value.strip() else None


def brand_comparison_key(name: str) -> str:
    return name.strip().casefold()


def _add_classification(
    masters: dict[str, str | None],
    code: str | None,
    name: str | None,
    dimension: str,
    diagnostics: Counter,
) -> str | None:
    code, name = _informed(code), _informed(name)
    if (code is None) != (name is None):
        diagnostics[f"incomplete_{dimension}"] += 1
    if code is None:
        return None
    previous_name = masters.get(code)
    if name is not None and previous_name is not None and name != previous_name:
        raise CatalogError(f"Conflicting {dimension} names for code {code!r}")
    masters[code] = name if name is not None else previous_name
    return code


def _validate_price(code: str, status: str, reason: str | None, price: Decimal | None) -> None:
    if status == "BLOCKED":
        if price is not None or not _informed(reason) or reason == "READY":
            raise CatalogError(f"Invalid BLOCKED price or reason for {code!r}")
        return
    if status != "READY":
        raise CatalogError(f"Unknown catalog status for {code!r}: {status!r}")
    if reason != "READY" or not isinstance(price, Decimal) or not price.is_finite() or not 0 < price < 10**14:
        raise CatalogError(f"Invalid READY price or reason for {code!r}")
    with localcontext() as context:
        context.prec = 19
        if price != price.quantize(Decimal("0.0001")):
            raise CatalogError(f"Price cannot be stored exactly as numeric(18,4) for {code!r}")


def transform_catalog_data(source: ExtractionResult) -> TransformResult:
    brands: dict[str, str] = {}
    brand_keys: dict[str, str] = {}
    families: dict[str, str | None] = {}
    subfamilies: dict[str, str | None] = {}
    diagnostics: Counter = Counter()
    formats: dict[str, str] = {}
    products = []

    for row in source.rows:
        _validate_price(row.prod_cod, row.catalog_status, row.quality_reason, row.precio_web)
        brand = _informed(row.marca_nombre)
        if brand is not None:
            comparison = brand_comparison_key(brand)
            previous = brand_keys.setdefault(comparison, brand)
            if previous != brand:
                raise CatalogError(f"Ambiguous source brand names: {previous!r}, {brand!r}")
            brands[brand] = brand

        family = _add_classification(families, row.familia_cod, row.familia_nombre, "family", diagnostics)
        subfamily = _add_classification(
            subfamilies, row.subfamilia_cod, row.subfamilia_nombre, "subfamily", diagnostics
        )
        size, format_name = _informed(row.tamano_cod), _informed(row.formato)
        if size is None and format_name is not None:
            diagnostics["incomplete_size_format"] += 1
            format_name = None
        if size is not None and format_name is None:
            diagnostics["size_without_governed_format"] += 1
        if size is not None and format_name is not None:
            if formats.setdefault(size, format_name) != format_name:
                raise CatalogError(f"Conflicting formats for source size code {size!r}")
        name = _informed(row.descripcion)
        for attribute, value in (("description", name), ("brand", brand), ("family", family), ("subfamily", subfamily)):
            if value is None:
                diagnostics[f"missing_{attribute}"] += 1

        products.append(ProductInput(
            row.prod_cod, name, brand, family, subfamily, size, format_name,
            row.precio_web, row.catalog_status, row.quality_reason,
            "PROVISIONAL" if row.prod_cod in source.provisional_codes else "APPROVED",
        ))
    return TransformResult(brands, families, subfamilies, products, dict(diagnostics))
