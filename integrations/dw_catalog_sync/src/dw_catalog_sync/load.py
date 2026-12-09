from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

from . import CatalogError
from .config import PREVIEW_DATABASES
from .transform import ProductInput, TransformResult, brand_comparison_key


@dataclass
class EntityMetrics:
    read: int = 0
    inserted: int = 0
    updated: int = 0
    unchanged: int = 0
    unresolved: int = 0


@dataclass
class SyncResult:
    brand: EntityMetrics
    family: EntityMetrics
    subfamily: EntityMetrics
    product: EntityMetrics = field(default_factory=EntityMetrics)
    product_by_status: dict[str, EntityMetrics] = field(default_factory=dict)
    product_by_commercial_status: dict[str, EntityMetrics] = field(default_factory=dict)
    diagnostics: dict[str, int] = field(default_factory=dict)


@dataclass
class MasterPlan:
    ids: dict[str, UUID]
    changes: list[tuple[UUID, str, str]]
    metrics: EntityMetrics


PRODUCT_FIELDS = (
    "erp_name", "brand_id", "family_id", "subfamily_id", "size_code", "format",
    "price", "catalog_status", "quality_reason", "commercial_status", "is_published",
)
PRODUCT_UPSERT = """
    INSERT INTO public.product AS p (
        erp_code, erp_name, brand_id, family_id, subfamily_id, size_code, format,
        price, catalog_status, quality_reason, commercial_status, is_published, price_synced_at, imported_from_dw_at
    )
    VALUES (
        %(erp_code)s, %(erp_name)s, %(brand_id)s, %(family_id)s, %(subfamily_id)s, %(size_code)s, %(format)s,
        %(price)s, %(catalog_status)s, %(quality_reason)s, %(commercial_status)s, %(is_published)s,
        %(synced_at)s, %(synced_at)s
    )
    ON CONFLICT (erp_code) DO UPDATE SET
        erp_name = EXCLUDED.erp_name,
        brand_id = EXCLUDED.brand_id,
        family_id = EXCLUDED.family_id,
        subfamily_id = EXCLUDED.subfamily_id,
        size_code = EXCLUDED.size_code,
        format = EXCLUDED.format,
        price = EXCLUDED.price,
        catalog_status = EXCLUDED.catalog_status,
        quality_reason = EXCLUDED.quality_reason,
        commercial_status = EXCLUDED.commercial_status,
        is_published = EXCLUDED.is_published,
        price_synced_at = CASE
            WHEN (p.price, p.catalog_status) IS DISTINCT FROM (EXCLUDED.price, EXCLUDED.catalog_status)
                THEN EXCLUDED.price_synced_at
            ELSE p.price_synced_at
        END,
        imported_from_dw_at = EXCLUDED.imported_from_dw_at
    WHERE (p.erp_name, p.brand_id, p.family_id, p.subfamily_id, p.size_code, p.format,
           p.price, p.catalog_status, p.quality_reason, p.commercial_status, p.is_published)
          IS DISTINCT FROM
          (EXCLUDED.erp_name, EXCLUDED.brand_id, EXCLUDED.family_id, EXCLUDED.subfamily_id,
           EXCLUDED.size_code, EXCLUDED.format, EXCLUDED.price, EXCLUDED.catalog_status,
           EXCLUDED.quality_reason, EXCLUDED.commercial_status, EXCLUDED.is_published)
"""


def compute_change(existing: dict, incoming: dict, columns: Sequence[str]) -> bool:
    return any(existing.get(column) != incoming.get(column) for column in columns)


def _check_brand_ambiguity(incoming: dict[str, str], rows: list[dict], existing: dict[str, dict]) -> None:
    matching_ids: dict[str, set[UUID]] = defaultdict(set)
    for row in rows:
        for value in (row["key"], row["name"]):
            if value:
                matching_ids[brand_comparison_key(value)].add(row["id"])
    for key in incoming:
        exact = existing.get(key)
        expected_ids = {exact["id"]} if exact else set()
        if matching_ids[brand_comparison_key(key)] - expected_ids:
            raise CatalogError(f"Ambiguous destination brand for source name {key!r}")


def _plan_master(cur: psycopg.Cursor, table: str, column: str, incoming: dict[str, str | None]) -> MasterPlan:
    cur.execute(
        sql.SQL("SELECT id, {} AS key, name FROM public.{}").format(sql.Identifier(column), sql.Identifier(table))
    )
    rows = cur.fetchall()
    existing = {row["key"]: row for row in rows if row["key"] is not None}
    if table == "brand":
        _check_brand_ambiguity(incoming, rows, existing)

    plan = MasterPlan({}, [], EntityMetrics(read=len(incoming)))
    for key, name in sorted(incoming.items()):
        found = existing.get(key)
        if found is None:
            if name is None:
                plan.metrics.unresolved += 1
                continue
            plan.ids[key] = uuid4()
            plan.changes.append((plan.ids[key], key, name))
            plan.metrics.inserted += 1
        else:
            plan.ids[key] = found["id"]
            if name is not None and name != found["name"]:
                plan.changes.append((found["id"], key, name))
                plan.metrics.updated += 1
            else:
                plan.metrics.unchanged += 1
    return plan


def _write_masters(cur: psycopg.Cursor, table: str, key: str, plan: MasterPlan) -> None:
    statement = sql.SQL("""
        INSERT INTO public.{} AS master (id, {}, name) VALUES (%s, %s, %s)
        ON CONFLICT ({}) DO UPDATE SET name = EXCLUDED.name
        WHERE master.name IS DISTINCT FROM EXCLUDED.name
    """).format(sql.Identifier(table), sql.Identifier(key), sql.Identifier(key))
    cur.executemany(statement, plan.changes)


def _plan_products(
    cur: psycopg.Cursor,
    products: list[ProductInput],
    plans: dict[str, MasterPlan],
    result: SyncResult,
) -> list[dict]:
    cur.execute("""
        SELECT erp_code, erp_name, brand_id, family_id, subfamily_id, size_code, format,
               price, catalog_status, quality_reason, commercial_status, is_published
        FROM public.product
        WHERE erp_code = ANY(%s)
    """, ([product.erp_code for product in products],))
    existing = {row["erp_code"]: row for row in cur.fetchall()}
    changes = []
    synced_at = datetime.now(timezone.utc).replace(tzinfo=None)

    for product in products:
        found = existing.get(product.erp_code)
        previous = found or {}
        name = product.erp_name if product.erp_name is not None else previous.get("erp_name")
        if name is None or not name.strip():
            raise CatalogError(f"Missing required description for product {product.erp_code!r}")
        incoming = {
            "erp_code": product.erp_code,
            "erp_name": name,
            "size_code": product.size_code if product.size_code is not None else previous.get("size_code"),
            "format": product.format if product.size_code is not None else previous.get("format"),
            "price": product.price,
            "catalog_status": product.catalog_status,
            "quality_reason": product.quality_reason,
            "commercial_status": product.commercial_status,
            "is_published": (
                product.commercial_status == "APPROVED"
                and product.catalog_status == "READY"
                and previous.get("is_published", False)
            ),
            "synced_at": synced_at,
        }
        for relation, key in (
            ("brand", product.brand_key), ("family", product.family_key), ("subfamily", product.subfamily_key)
        ):
            identifier = plans[relation].ids.get(key) if key is not None else None
            if key is not None and identifier is None:
                diagnostic = f"unresolved_{relation}_relationships"
                result.diagnostics[diagnostic] = result.diagnostics.get(diagnostic, 0) + 1
            incoming[f"{relation}_id"] = identifier if identifier is not None else previous.get(f"{relation}_id")

        status_metrics = result.product_by_status.setdefault(product.catalog_status, EntityMetrics())
        commercial_metrics = result.product_by_commercial_status.setdefault(product.commercial_status, EntityMetrics())
        operation = "unchanged"
        if found is None:
            operation = "inserted"
        elif compute_change(previous, incoming, PRODUCT_FIELDS):
            operation = "updated"
        if operation != "unchanged":
            changes.append(incoming)
        for metrics in (result.product, status_metrics, commercial_metrics):
            metrics.read += 1
            setattr(metrics, operation, getattr(metrics, operation) + 1)
    return changes


def lock_catalog_writer(cur: psycopg.Cursor) -> None:
    cur.execute("SELECT pg_try_advisory_xact_lock(hashtextextended('jaspeart dw catalog sync', 0)) AS locked")
    if not cur.fetchone()["locked"]:
        raise CatalogError("Another catalog writer is already running")


def _check_preview_database(cur: psycopg.Cursor, environment: str) -> None:
    cur.execute("""
        SELECT current_database() AS name, host(inet_server_addr()) AS server,
               host(inet_client_addr()) AS client, inet_server_port() AS port
    """)
    target = cur.fetchone()
    loopback = {"127.0.0.1", "::1"}
    if (
        target["name"] != PREVIEW_DATABASES.get(environment)
        or target["server"] not in loopback
        or target["client"] not in loopback
        or (environment == "development") != (target["port"] == 5432)
    ):
        raise CatalogError("Connected database does not match the permitted local PREVIEW destination")


@contextmanager
def ecommerce_transaction(ecommerce_url: str, *, dry_run: bool, preview_env: str | None = None):
    with psycopg.connect(ecommerce_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            if dry_run:
                cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            if preview_env is not None:
                _check_preview_database(cur, preview_env)
            cur.execute("SELECT to_regclass('dw.v_ecommerce_producto_v1') AS dw_contract")
            if cur.fetchone()["dw_contract"] is not None:
                raise CatalogError("Ecommerce connection points to the Analytics database")
            if not dry_run:
                lock_catalog_writer(cur)
        yield conn


def load_catalog_to_ecommerce(
    conn: psycopg.Connection,
    transformed: TransformResult,
    *,
    dry_run: bool,
    limit: int | None = None,
) -> SyncResult:
    if limit is not None and (not dry_run or limit < 1):
        raise CatalogError("A positive limit is only supported in dry-run mode")
    products = transformed.products if limit is None else transformed.products[:limit]
    dimensions = (
        ("brand", "source_brand_id", {p.brand_key for p in products}, transformed.brands),
        ("family", "source_family_id", {p.family_key for p in products}, transformed.families),
        ("subfamily", "source_subfamily_id", {p.subfamily_key for p in products}, transformed.subfamilies),
    )

    with conn.cursor() as cur:
        if not dry_run:
            # The destination plan stays valid until commit, including editorial publication state.
            cur.execute("LOCK TABLE public.brand, public.family, public.subfamily, public.product IN SHARE ROW EXCLUSIVE MODE")

        plans = {
            table: _plan_master(cur, table, column, {k: values[k] for k in keys if k is not None})
            for table, column, keys, values in dimensions
        }
        result = SyncResult(
            plans["brand"].metrics, plans["family"].metrics, plans["subfamily"].metrics,
            diagnostics=dict(transformed.diagnostics),
        )
        active_codes = [product.erp_code for product in transformed.products]
        cur.execute("""
            SELECT count(*) AS total,
                   count(*) FILTER (WHERE commercial_status <> 'OUT_OF_SCOPE') AS to_reconcile
            FROM public.product WHERE NOT (erp_code = ANY(%s))
        """, (active_codes,))
        absent = cur.fetchone()
        result.diagnostics["destination_outside_contract"] = absent["total"]
        result.diagnostics["reconciled_out_of_scope"] = absent["to_reconcile"]
        changes = _plan_products(cur, products, plans, result)
        if not dry_run:
            for table, column, _, _ in dimensions:
                _write_masters(cur, table, column, plans[table])
            cur.executemany(PRODUCT_UPSERT, changes)
            if absent["to_reconcile"]:
                cur.execute("""
                    UPDATE public.product
                    SET commercial_status = 'OUT_OF_SCOPE', is_published = false,
                        imported_from_dw_at = CURRENT_TIMESTAMP AT TIME ZONE 'UTC'
                    WHERE NOT (erp_code = ANY(%s)) AND commercial_status <> 'OUT_OF_SCOPE'
                """, (active_codes,))
    return result
