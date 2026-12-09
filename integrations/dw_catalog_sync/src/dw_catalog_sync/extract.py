from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import astuple, dataclass
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row

from . import CatalogError


@dataclass(frozen=True)
class CatalogRow:
    prod_cod: str
    descripcion: str | None
    marca_nombre: str | None
    familia_cod: str | None
    familia_nombre: str | None
    subfamilia_cod: str | None
    subfamilia_nombre: str | None
    tamano_cod: str | None
    formato: str | None
    precio_web: Decimal | None
    catalog_status: str
    quality_reason: str


# PostgreSQL built-in OIDs exposed by psycopg's cursor description.
TEXT_TYPES = {25, 1043}  # text, varchar
NUMERIC_TYPE = 1700
CATALOG_QUERY = """
    SELECT prod_cod, descripcion, marca_nombre, familia_cod, familia_nombre,
           subfamilia_cod, subfamilia_nombre, tamano_cod, formato, precio_web,
           catalog_status, quality_reason
    FROM dw.v_ecommerce_producto_v1
"""


@dataclass(frozen=True)
class ExtractionResult:
    rows: list[CatalogRow]
    approved_by_wave: dict[str, int]
    sha256: str


def validate_scope(
    rows: list[CatalogRow],
    memberships: list[dict],
    exclusive_wave: str | None = None,
    expected_count: int | None = None,
) -> dict[str, int]:
    if any(not isinstance(row.prod_cod, str) or not row.prod_cod.strip() for row in rows):
        raise CatalogError("Invalid prod_cod in catalog view")
    counts = Counter(row.prod_cod for row in rows)
    duplicates = sorted(key for key, count in counts.items() if count > 1)
    if duplicates:
        raise CatalogError(f"Duplicate prod_cod ({len(duplicates)}): {duplicates[:10]!r}")

    approved_by_wave: dict[str, set[str]] = {}
    for member in memberships:
        code = member["prod_cod"]
        if not isinstance(code, str) or not code.strip():
            raise CatalogError("Invalid approved prod_cod in Wave membership")
        approved_by_wave.setdefault(member["wave_code"], set()).add(code)
    approved = set().union(*approved_by_wave.values())
    missing, extra = sorted(approved - counts.keys()), sorted(counts.keys() - approved)
    if missing or extra:
        raise CatalogError(
            f"Approved catalog mismatch. Missing ({len(missing)}): {missing[:10]!r}. "
            f"Unexpected ({len(extra)}): {extra[:10]!r}"
        )
    wave_counts = {wave: len(codes) for wave, codes in sorted(approved_by_wave.items())}
    if exclusive_wave is not None and wave_counts != {exclusive_wave: expected_count}:
        raise CatalogError(
            f"Expected exclusively {exclusive_wave} with {expected_count} approvals. "
            f"Actual approved membership: {wave_counts!r}"
        )
    return wave_counts


def extract_current_dw_catalog(
    dw_database_url: str,
    *,
    exclusive_wave: str | None = None,
    expected_count: int | None = None,
) -> ExtractionResult:
    with psycopg.connect(dw_database_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            cur.execute(CATALOG_QUERY)
            columns = cur.description
            if tuple(column.name for column in columns) != tuple(CatalogRow.__dataclass_fields__):
                raise CatalogError("Unexpected columns in catalog projection")
            for column in columns:
                allowed = {NUMERIC_TYPE} if column.name == "precio_web" else TEXT_TYPES
                if column.type_code not in allowed:
                    raise CatalogError(f"Invalid database type for catalog column {column.name}")
            rows = [CatalogRow(**row) for row in cur.fetchall()]

            cur.execute("""
                SELECT wave_code, prod_cod
                FROM dw.ecommerce_wave_producto
                WHERE decision_status = 'APPROVED'
            """)
            memberships = cur.fetchall()
            waves = validate_scope(rows, memberships, exclusive_wave, expected_count)

    rows.sort(key=lambda row: row.prod_cod)
    snapshot = {
        "rows": [astuple(row) for row in rows],
        "approvals": sorted({(member["wave_code"], member["prod_cod"]) for member in memberships}),
    }
    contents = json.dumps(snapshot, default=str, ensure_ascii=False, separators=(",", ":"))
    return ExtractionResult(rows, waves, hashlib.sha256(contents.encode("utf-8")).hexdigest())
