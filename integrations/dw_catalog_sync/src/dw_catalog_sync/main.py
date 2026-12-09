from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import asdict

import psycopg

from . import CatalogError
from .config import Settings, load_settings, preview_environment
from .extract import extract_current_dw_catalog
from .load import ecommerce_transaction, load_catalog_to_ecommerce
from .transform import transform_catalog_data


def sha256_argument(value: str) -> str:
    if not re.fullmatch(r"[a-fA-F0-9]{64}", value):
        raise argparse.ArgumentTypeError("expected a SHA-256 digest")
    return value.lower()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Synchronize the governed Analytics catalog into Ecommerce")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", dest="apply", action="store_false", help="Preview changes (default)")
    mode.add_argument("--apply", action="store_true", help="Write the complete catalog in one transaction")
    parser.set_defaults(apply=False)
    parser.add_argument("--mode", choices=("OFFICIAL", "PREVIEW"), default="OFFICIAL",
                        help="Official catalog (default) or governed local preview")
    parser.add_argument("--limit", type=int, help="Preview at most this many products after validating the full source")
    parser.add_argument("--expect-exclusive-wave", help="Optional release guard for a single approved Wave")
    parser.add_argument("--expect-count", type=int, help="Expected cardinality of the guarded Wave")
    parser.add_argument("--expect-sha256", type=sha256_argument, help="Verify the reviewed source snapshot")
    args = parser.parse_args(argv)
    if args.limit is not None and (args.apply or args.limit < 1):
        parser.error("--limit requires a positive value and dry-run mode")
    if (args.expect_exclusive_wave is None) != (args.expect_count is None):
        parser.error("--expect-exclusive-wave and --expect-count must be supplied together")
    if args.expect_count is not None and args.expect_count < 1:
        parser.error("--expect-count must be positive")
    return args


def run(settings: Settings, args: argparse.Namespace) -> dict:
    preview_env = preview_environment(settings) if args.mode == "PREVIEW" else None
    with ecommerce_transaction(
        settings.ecommerce_database_url, dry_run=not args.apply, preview_env=preview_env
    ) as conn:
        extracted = extract_current_dw_catalog(
            settings.dw_database_url, exclusive_wave=args.expect_exclusive_wave,
            expected_count=args.expect_count, mode=args.mode
        )
        if args.expect_sha256 is not None and extracted.sha256 != args.expect_sha256:
            raise CatalogError(f"Source SHA-256 differs from reviewed snapshot. Actual: {extracted.sha256}")
        transformed = transform_catalog_data(extracted)
        loaded = load_catalog_to_ecommerce(
            conn, transformed, dry_run=not args.apply, limit=args.limit
        )
    summary = asdict(loaded)
    diagnostics = summary.pop("diagnostics")
    return {
        "mode": "apply" if args.apply else "dry-run",
        "catalog_mode": args.mode,
        "limit": args.limit,
        "source": {
            "products": len(extracted.rows),
            "approved_by_wave": extracted.approved_by_wave,
            "sha256": extracted.sha256,
            "by_status": dict(Counter(row.catalog_status for row in extracted.rows)),
            "by_commercial_status": dict(Counter(product.commercial_status for product in transformed.products)),
            "size_format_informed": sum(
                product.size_code is not None and product.format is not None for product in transformed.products
            ),
        },
        "sync": summary,
        "diagnostics": diagnostics,
    }


def report_error(error: CatalogError | psycopg.Error) -> None:
    if isinstance(error, CatalogError):
        payload = {"error": str(error)}
    else:
        payload = {"error": type(error).__name__, "sqlstate": error.sqlstate}
        if error.diag.constraint_name:
            payload["constraint"] = error.diag.constraint_name
    print(json.dumps(payload, ensure_ascii=True), file=sys.stderr)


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
