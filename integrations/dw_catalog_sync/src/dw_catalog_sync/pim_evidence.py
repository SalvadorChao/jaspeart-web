"""Ingest ERP evidence from the DW -> PIM contract into immutable `pim_evidence` rows."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime

import psycopg
from psycopg.types.json import Jsonb

from . import CatalogError
from .pim_origin import (
    CONTRACT, FIELDS, PROVENANCE_FIELDS, TEXT_FIELDS, OriginExtraction, OriginRow, has_provenance, sha256_hex,
)

SOURCE_REF = f"dw:{CONTRACT}"
UNKNOWN_SAMPLE = 20
INSERT_EVIDENCE = """
    INSERT INTO public.pim_evidence
        (source_kind, source_ref, locator, source_version, source_hash, extracted_at, method, literal, fingerprint)
    VALUES (%(source_kind)s::pim_evidence_source, %(source_ref)s, %(locator)s, %(source_version)s,
            %(source_hash)s, %(extracted_at)s, %(method)s::pim_evidence_method, %(literal)s, %(fingerprint)s)
    ON CONFLICT (fingerprint) DO NOTHING
"""


@dataclass(frozen=True)
class EvidenceRecord:
    prod_cod: str
    kind: str
    source_kind: str
    locator: str
    source_version: str | None
    source_hash: str | None
    literal: dict
    fingerprint: str

    def parameters(self, extracted_at: datetime) -> dict:
        return {
            "source_kind": self.source_kind, "source_ref": SOURCE_REF, "locator": self.locator,
            "source_version": self.source_version, "source_hash": self.source_hash,
            "extracted_at": extracted_at, "method": "IMPORT", "literal": Jsonb(self.literal),
            "fingerprint": self.fingerprint,
        }


@dataclass
class EvidenceMetrics:
    planned: int = 0
    new: int = 0
    existing: int = 0


@dataclass
class IngestResult:
    skus: int
    known: int
    unknown: list[str]
    evidence: EvidenceMetrics = field(default_factory=EvidenceMetrics)
    by_kind: dict[str, EvidenceMetrics] = field(default_factory=dict)


def _record(row: OriginRow, kind: str, source_kind: str, locator: str, source_hash: str | None, literal: dict) -> EvidenceRecord:
    version = row.source_extract_month.isoformat() if row.source_extract_month else None
    # extracted_at and the operational catalog state are deliberately outside the fingerprint.
    identity = {
        "source_kind": source_kind, "source_ref": SOURCE_REF, "locator": locator,
        "source_version": version, "source_hash": source_hash, "method": "IMPORT", "literal": literal,
    }
    return EvidenceRecord(row.prod_cod, kind, source_kind, locator, version, source_hash, literal, sha256_hex(identity))


def build_evidence(row: OriginRow) -> list[EvidenceRecord]:
    version = row.source_extract_month.isoformat() if row.source_extract_month else None
    records = []
    for index, observation in enumerate(row.source_rows, start=1):
        complete = has_provenance(observation)
        locator = (
            f"articulo_maestro:{observation['source_file']}:{observation['source_row']}"
            if complete else f"articulo_maestro:{row.prod_cod}:observation-{index}"
        )
        records.append(_record(row, "erp_observation", "ERP", locator, observation["source_row_hash"], {
            "contract": CONTRACT, "kind": "erp_observation", "prod_cod": row.prod_cod,
            "source_extract_month": version, "provenance_complete": complete,
            "provenance": {name: observation[name] for name in PROVENANCE_FIELDS},
            "values": {name: observation[name] for name in TEXT_FIELDS},
        }))
    observations = [{name: o[name] for name in PROVENANCE_FIELDS} for o in row.source_rows]
    records.append(_record(
        row, "sku_state", "DW", f"sku:{row.prod_cod}",
        sha256_hex(observations) if observations else None,
        {
            "contract": CONTRACT, "kind": "sku_state", "prod_cod": row.prod_cod,
            "source_extract_month": version, "master_state": row.master_state,
            "source_row_count": row.source_row_count, "field_states": row.field_states,
            "values": {name: getattr(row, name) for name in FIELDS}, "observations": observations,
        },
    ))
    return records


def source_summary(extraction: OriginExtraction) -> dict:
    rows = extraction.rows
    observations = [o for row in rows for o in row.source_rows]
    months = {row.source_extract_month.isoformat() for row in rows if row.source_extract_month}
    return {
        "view": extraction.view,
        "skus": len(rows),
        "sha256": extraction.sha256,
        "source_extract_month": sorted(months)[0] if months else None,
        "by_catalog_status": dict(sorted(Counter(row.catalog_status for row in rows).items())),
        "by_master_state": dict(sorted(Counter(row.master_state for row in rows).items())),
        "field_states": {
            name: dict(sorted(Counter(row.field_states.get(name, "NO_OBSERVATION") for row in rows).items()))
            for name in FIELDS
        },
        "observations": len(observations),
        "incomplete_provenance": sum(not has_provenance(o) for o in observations),
    }


def _require_pim_schema(cur: psycopg.Cursor) -> None:
    cur.execute("SELECT to_regclass('public.pim_evidence') AS evidence, to_regclass('public.product') AS product")
    found = cur.fetchone()
    if found["evidence"] is None or found["product"] is None:
        raise CatalogError("Ecommerce database does not contain the PIM evidence schema")


def ingest_pim_evidence(
    conn: psycopg.Connection, extraction: OriginExtraction, *, dry_run: bool, extracted_at: datetime
) -> IngestResult:
    with conn.cursor() as cur:
        _require_pim_schema(cur)
        codes = [row.prod_cod for row in extraction.rows]
        cur.execute("SELECT erp_code FROM public.product WHERE erp_code = ANY(%s)", (codes,))
        known_codes = {found["erp_code"] for found in cur.fetchall()}
        result = IngestResult(
            len(codes), len(known_codes), sorted(set(codes) - known_codes)
        )
        planned = [
            record for row in extraction.rows if row.prod_cod in known_codes for record in build_evidence(row)
        ]
        fingerprints = [record.fingerprint for record in planned]
        if len(set(fingerprints)) != len(fingerprints):
            raise CatalogError("Evidence fingerprint collision within the same snapshot")
        cur.execute("SELECT fingerprint FROM public.pim_evidence WHERE fingerprint = ANY(%s)", (fingerprints,))
        present = {found["fingerprint"] for found in cur.fetchall()}
        for record in planned:
            metrics = result.by_kind.setdefault(record.kind, EvidenceMetrics())
            for target in (result.evidence, metrics):
                target.planned += 1
            is_new = record.fingerprint not in present
            if not dry_run:
                cur.execute(INSERT_EVIDENCE, record.parameters(extracted_at))
                is_new = cur.rowcount == 1
            for target in (result.evidence, metrics):
                if is_new:
                    target.new += 1
                else:
                    target.existing += 1
    return result
