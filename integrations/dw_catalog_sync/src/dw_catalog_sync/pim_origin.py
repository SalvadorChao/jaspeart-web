"""Read and validate the DW -> PIM contract `pim-articulo-origen-v1` (ERP evidence of the article master)."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from datetime import date

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

from . import CatalogError
from .extract import TEXT_TYPES

CONTRACT = "pim-articulo-origen-v1"
PIM_VIEWS = {
    "OFFICIAL": "v_pim_articulo_origen_official_v1",
    "PREVIEW": "v_pim_articulo_origen_preview_v1",
}
DATE_TYPE, INT4_TYPE, JSONB_TYPE = 1082, 23, 3802
COLUMNS = (
    ("prod_cod", TEXT_TYPES), ("catalog_status", TEXT_TYPES), ("quality_reason", TEXT_TYPES),
    ("source_extract_month", {DATE_TYPE}), ("source_row_count", {INT4_TYPE}),
    ("master_state", TEXT_TYPES), ("referencia_fabricante", TEXT_TYPES), ("clacol", TEXT_TYPES),
    ("field_states", {JSONB_TYPE}), ("source_rows", {JSONB_TYPE}),
)
MASTER_STATES = {"NO_SNAPSHOT", "ABSENT", "SINGLE", "MULTIPLE"}
FIELD_STATES = {"PRESENT", "ABSENT", "PARTIAL", "CONFLICT"}
FIELDS = ("referencia_fabricante", "clacol")
TEXT_FIELDS = ("descripcion", "marca_cod", "familia_cod", "subfamilia_cod", "tamano_cod", *FIELDS)
PROVENANCE_FIELDS = ("source_file", "source_row", "source_row_hash")
OBSERVATION_KEYS = frozenset((*PROVENANCE_FIELDS, *TEXT_FIELDS))
MIN_ROWS = {"NO_SNAPSHOT": 0, "ABSENT": 0, "SINGLE": 1, "MULTIPLE": 2}


@dataclass(frozen=True)
class OriginRow:
    prod_cod: str
    catalog_status: str
    quality_reason: str
    source_extract_month: date | None
    source_row_count: int
    master_state: str
    referencia_fabricante: str | None
    clacol: str | None
    field_states: dict
    source_rows: tuple[dict, ...]


@dataclass(frozen=True)
class OriginExtraction:
    mode: str
    view: str
    rows: list[OriginRow]
    sha256: str


def canonical_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def sha256_hex(value) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def has_provenance(observation: dict) -> bool:
    return all(
        observation[name] is not None and observation[name] != ""
        for name in PROVENANCE_FIELDS
    )


def derived_field_state(values: list[str | None]) -> str:
    # Same precedence as the DW contract: absence, then conflict, then partial coverage.
    present = [value for value in values if value is not None]
    if not present:
        return "ABSENT"
    if len(set(present)) > 1:
        return "CONFLICT"
    return "PARTIAL" if len(present) < len(values) else "PRESENT"


def _is_text(value) -> bool:
    return value is None or isinstance(value, str)


def _validate_observation(code: str, observation) -> None:
    if not isinstance(observation, dict) or set(observation) != OBSERVATION_KEYS:
        raise CatalogError(f"Malformed source observation for prod_cod {code!r}")
    row = observation["source_row"]
    if row is not None and (not isinstance(row, int) or isinstance(row, bool)):
        raise CatalogError(f"Invalid source_row type for prod_cod {code!r}")
    for name in (*TEXT_FIELDS, "source_file", "source_row_hash"):
        if not _is_text(observation[name]):
            raise CatalogError(f"Invalid {name} type for prod_cod {code!r}")


def validate_row(raw: dict) -> OriginRow:
    code = raw["prod_cod"]
    if not isinstance(code, str) or not code.strip():
        raise CatalogError("Invalid prod_cod in PIM origin view")
    for name in ("catalog_status", "quality_reason", "master_state"):
        if not isinstance(raw[name], str) or not raw[name]:
            raise CatalogError(f"Invalid {name} for prod_cod {code!r}")
    state, rows, field_states = raw["master_state"], raw["source_rows"], raw["field_states"]
    month, count = raw["source_extract_month"], raw["source_row_count"]
    if state not in MASTER_STATES:
        raise CatalogError(f"Unknown master_state {state!r} for prod_cod {code!r}")
    if not isinstance(rows, list) or not isinstance(field_states, dict):
        raise CatalogError(f"Malformed JSON columns for prod_cod {code!r}")
    if count != len(rows):
        raise CatalogError(f"source_row_count does not match source_rows for prod_cod {code!r}")
    if (month is None) != (state == "NO_SNAPSHOT"):
        raise CatalogError(f"source_extract_month does not match master_state for prod_cod {code!r}")
    if len(rows) < MIN_ROWS[state] or (state != "MULTIPLE" and len(rows) != MIN_ROWS[state]):
        raise CatalogError(f"Row count does not match master_state {state} for prod_cod {code!r}")
    for observation in rows:
        _validate_observation(code, observation)

    expected_states = {
        field: derived_field_state([observation[field] for observation in rows]) for field in FIELDS
    } if rows else {}
    if field_states != expected_states or not all(
        value in FIELD_STATES for value in field_states.values()
    ):
        raise CatalogError(f"field_states are inconsistent with the observations for prod_cod {code!r}")
    for field in FIELDS:
        if not _is_text(raw[field]):
            raise CatalogError(f"Invalid {field} type for prod_cod {code!r}")
        present = {observation[field] for observation in rows} - {None}
        expected = next(iter(present)) if expected_states.get(field) == "PRESENT" else None
        if raw[field] != expected:
            raise CatalogError(f"First-level {field} is inconsistent with the observations for prod_cod {code!r}")
    return OriginRow(
        code, raw["catalog_status"], raw["quality_reason"], month, count, state,
        raw["referencia_fabricante"], raw["clacol"], field_states, tuple(rows),
    )


def validate_rows(raw_rows: list[dict]) -> list[OriginRow]:
    rows = [validate_row(raw) for raw in raw_rows]
    duplicates = sorted(code for code, n in Counter(row.prod_cod for row in rows).items() if n > 1)
    if duplicates:
        raise CatalogError(f"Duplicate prod_cod ({len(duplicates)}): {duplicates[:10]!r}")
    months = {row.source_extract_month for row in rows if row.source_extract_month is not None}
    if len(months) > 1:
        raise CatalogError("PIM origin view mixes source extract months")
    provenance = Counter(
        tuple(observation[name] for name in PROVENANCE_FIELDS)
        for row in rows for observation in row.source_rows if has_provenance(observation)
    )
    if any(n > 1 for n in provenance.values()):
        raise CatalogError("The same source row is attributed to more than one observation")
    return sorted(rows, key=lambda row: row.prod_cod)


def _read_view(cur: psycopg.Cursor, view: str) -> list[dict]:
    cur.execute(sql.SQL("SELECT {} FROM {}").format(
        sql.SQL(", ").join(sql.Identifier(name) for name, _ in COLUMNS), sql.Identifier("dw", view)
    ))
    if tuple(column.name for column in cur.description) != tuple(name for name, _ in COLUMNS):
        raise CatalogError("Unexpected columns in PIM origin projection")
    for column, (name, allowed) in zip(cur.description, COLUMNS):
        if column.type_code not in allowed:
            raise CatalogError(f"Invalid database type for PIM origin column {name}")
    return cur.fetchall()


def extract_pim_origin(dw_database_url: str, *, mode: str = "OFFICIAL") -> OriginExtraction:
    if mode not in PIM_VIEWS:
        raise CatalogError(f"Unknown catalog mode: {mode!r}")
    view = PIM_VIEWS[mode]
    with psycopg.connect(dw_database_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            raw_rows = _read_view(cur, view)
    return build_origin_extraction(raw_rows, mode=mode)


def build_origin_extraction(raw_rows: list[dict], *, mode: str) -> OriginExtraction:
    view = PIM_VIEWS[mode]
    rows = validate_rows(raw_rows)
    snapshot = [
        {**{name: getattr(row, name) for name, _ in COLUMNS[:-1]}, "source_rows": list(row.source_rows)}
        for row in rows
    ]
    return OriginExtraction(mode, view, rows, sha256_hex({"contract": CONTRACT, "view": view, "rows": snapshot}))
