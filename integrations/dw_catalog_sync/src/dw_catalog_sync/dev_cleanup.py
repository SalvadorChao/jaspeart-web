"""Explicit, one-off cleanup of the pre-contract DEV import."""

from __future__ import annotations

import argparse
import hashlib
import json

import psycopg
from psycopg.rows import dict_row

from . import CatalogError
from .config import load_settings
from .extract import extract_current_dw_catalog
from .load import lock_catalog_writer
from .main import report_error, sha256_argument
from .transform import transform_catalog_data


DEV_DATABASES = {"jaspeart_ecommerce", "jaspeart_ecommerce_test"}


def residual_sha256(codes: list[str]) -> str:
    payload = json.dumps(sorted(codes), ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def clean_dev_residues(
    ecommerce_url: str,
    approved_codes: list[str],
    *,
    apply: bool = False,
    confirm_database: str | None = None,
    expected_count: int | None = None,
    expected_sha256: str | None = None,
) -> dict:
    if apply and (confirm_database is None or expected_count is None or expected_sha256 is None):
        raise CatalogError("Cleanup apply requires a confirmed database, count and reviewed residual digest")
    if not approved_codes:
        raise CatalogError("The approved catalog must be nonempty for this DEV cleanup")
    with psycopg.connect(ecommerce_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            if not apply:
                cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            cur.execute("SELECT current_database() AS name, host(inet_server_addr()) AS address")
            target = cur.fetchone()
            if target["name"] not in DEV_DATABASES or target["address"] not in {"127.0.0.1", "::1"}:
                raise CatalogError("This cleanup requires the local Ecommerce DEV or test database")
            if confirm_database is not None and target["name"] != confirm_database:
                raise CatalogError("Cleanup database differs from the confirmed name")
            if apply:
                lock_catalog_writer(cur)
                cur.execute("LOCK TABLE public.product, public.product_image IN SHARE ROW EXCLUSIVE MODE")
            cur.execute("""
                SELECT conname FROM pg_constraint
                WHERE contype = 'f' AND confrelid = 'public.product'::regclass
                  AND (conrelid, conname) <> ('public.product_image'::regclass, 'product_image_product_id_fkey')
                UNION ALL
                SELECT trigger_name FROM information_schema.triggers
                WHERE event_object_schema = 'public' AND event_object_table = 'product'
                  AND event_manipulation = 'DELETE'
            """)
            dependencies = [row["conname"] for row in cur.fetchall()]
            if dependencies:
                raise CatalogError(f"Unreviewed product dependencies: {dependencies!r}")

            cur.execute("""
                SELECT p.erp_code,
                       p.imported_from_dw_at IS NOT NULL AND NOT p.is_published
                       AND p.catalog_status IS NULL AND p.quality_reason IS NULL
                       AND p.price IS NULL AND p.price_synced_at IS NULL AND p.vat_rate IS NULL
                       AND p.stock_quantity IS NULL AND p.stock_status IS NULL AND p.stock_synced_at IS NULL
                       AND p.commerce_name IS NULL AND p.slug IS NULL
                       AND p.short_description IS NULL AND p.long_description IS NULL
                       AND p.size_code IS NULL AND p.format IS NULL
                       AND NOT EXISTS (
                           SELECT 1 FROM public.product_image i WHERE i.product_id = p.id
                       ) AS safe
                FROM public.product p
                WHERE NOT (p.erp_code = ANY(%s))
            """, (approved_codes,))
            rows = cur.fetchall()
            codes = sorted(row["erp_code"] for row in rows)
            protected = sorted(row["erp_code"] for row in rows if not row["safe"])
            if protected:
                raise CatalogError(f"Protected products outside the catalog ({len(protected)}): {protected[:20]!r}")
            digest = residual_sha256(codes)
            if expected_count is not None and len(codes) != expected_count:
                raise CatalogError(f"Expected {expected_count} DEV residuals. Actual: {len(codes)}")
            if expected_sha256 is not None and digest != expected_sha256:
                raise CatalogError(f"DEV residual digest differs from the reviewed set. Actual: {digest}")
            if apply:
                cur.execute("DELETE FROM public.product WHERE erp_code = ANY(%s)", (codes,))
                if cur.rowcount != len(codes):
                    raise CatalogError("Cleanup row count changed. Transaction rolled back")
    return {
        "mode": "apply" if apply else "dry-run",
        "database": target["name"],
        "products": len(codes),
        "deleted": len(codes) if apply else 0,
        "residual_sha256": digest,
        "erp_codes": codes,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Delete the reviewed set in DEV after taking a backup")
    parser.add_argument("--confirm-database", choices=sorted(DEV_DATABASES))
    parser.add_argument("--expected-count", type=int)
    parser.add_argument("--expected-sha256", type=sha256_argument)
    parser.add_argument("--catalog-sha256", type=sha256_argument)
    args = parser.parse_args(argv)
    if args.apply and (
        args.confirm_database is None or args.expected_count is None
        or args.expected_sha256 is None or args.catalog_sha256 is None
    ):
        parser.error("--apply requires database confirmation, expected count and both reviewed digests")
    if args.expected_count is not None and args.expected_count < 1:
        parser.error("--expected-count must be positive")

    try:
        settings = load_settings()
        source = extract_current_dw_catalog(settings.dw_database_url)
        if args.catalog_sha256 is not None and source.sha256 != args.catalog_sha256:
            raise CatalogError(f"Source SHA-256 differs from reviewed snapshot. Actual: {source.sha256}")
        transform_catalog_data(source)
        summary = clean_dev_residues(
            settings.ecommerce_database_url, [row.prod_cod for row in source.rows], apply=args.apply,
            confirm_database=args.confirm_database, expected_count=args.expected_count,
            expected_sha256=args.expected_sha256,
        )
        summary["catalog_sha256"] = source.sha256
    except (CatalogError, psycopg.Error) as error:
        report_error(error)
        return 1
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
