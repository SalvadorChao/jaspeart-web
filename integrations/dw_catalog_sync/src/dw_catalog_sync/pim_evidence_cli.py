from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from datetime import datetime, timezone

import psycopg

from . import CatalogError
from .config import Settings, load_settings, preview_environment
from .load import ecommerce_transaction
from .main import report_error, sha256_argument
from .pim_evidence import UNKNOWN_SAMPLE, ingest_pim_evidence, source_summary
from .pim_origin import extract_pim_origin


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest ERP evidence from the DW -> PIM contract into PimEvidence")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", dest="apply", action="store_false", help="Plan the ingestion without writing (default)")
    mode.add_argument("--apply", action="store_true", help="Write the missing evidence in one transaction")
    parser.set_defaults(apply=False)
    parser.add_argument("--mode", choices=("OFFICIAL", "PREVIEW"), default="OFFICIAL",
                        help="Official projection (default) or local development and test PREVIEW")
    parser.add_argument("--expect-count", type=int, help="Expected number of SKU in the projection")
    parser.add_argument("--expect-sha256", type=sha256_argument, help="Verify the reviewed source snapshot")
    args = parser.parse_args(argv)
    if args.expect_count is not None and args.expect_count < 1:
        parser.error("--expect-count must be positive")
    return args


def run(settings: Settings, args: argparse.Namespace) -> dict:
    preview_env = preview_environment(settings) if args.mode == "PREVIEW" else None
    extracted_at = datetime.now(timezone.utc)
    with ecommerce_transaction(
        settings.ecommerce_database_url, dry_run=not args.apply, preview_env=preview_env
    ) as conn:
        extraction = extract_pim_origin(settings.dw_database_url, mode=args.mode)
        if args.expect_count is not None and len(extraction.rows) != args.expect_count:
            raise CatalogError(f"Expected {args.expect_count} SKU in {extraction.view}, found {len(extraction.rows)}")
        if args.expect_sha256 is not None and extraction.sha256 != args.expect_sha256:
            raise CatalogError(f"Source SHA-256 differs from reviewed snapshot. Actual: {extraction.sha256}")
        result = ingest_pim_evidence(conn, extraction, dry_run=not args.apply, extracted_at=extracted_at)
    return {
        "mode": "apply" if args.apply else "dry-run",
        "catalog_mode": args.mode,
        "source": source_summary(extraction),
        "reconciliation": {
            "known": result.known,
            "unknown": len(result.unknown),
            "unknown_sample": result.unknown[:UNKNOWN_SAMPLE],
        },
        "evidence": {
            **asdict(result.evidence),
            "by_kind": {kind: asdict(metrics) for kind, metrics in sorted(result.by_kind.items())},
        },
    }


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        summary = run(load_settings(), args)
    except (CatalogError, psycopg.Error) as error:
        report_error(error)
        return 1
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
