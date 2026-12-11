"""Transactional internal enrichment and decisions over ERP evidence."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

from . import CatalogError
from .config import Settings, load_settings
from .load import ecommerce_transaction
from .main import report_error, sha256_argument
from .pim_evidence import build_evidence, ingest_pim_evidence
from .pim_origin import extract_pim_origin, sha256_hex
from .pim_rules import RULESET, Candidate, extract_candidates, normalize

SOURCE_REF = f"dw:pim-articulo-origen-v1/{RULESET}"


def _revision(conn) -> int:
    return conn.execute("SELECT revision FROM public.pim_catalog_revision WHERE id=1").fetchone()["revision"]


def _lock_facts(conn) -> None:
    conn.execute("""
        LOCK TABLE public.brand, public.product, public.product_type, public.product_type_attribute,
                   public.product_range, public.range_color, public.range_presentation,
                   public.color_classification, public.color_classification_secondary, public.color_family,
                   public.technique_assignment, public.technique_assignment_member, public.technique,
                   public.attribute_value, public.attribute_value_option, public.attribute_definition,
                   public.attribute_option IN SHARE ROW EXCLUSIVE MODE
    """)


def _snapshot(conn, ids: list[UUID]) -> dict[UUID, dict]:
    return {r["product_id"]: r["resolved"] for r in conn.execute(
        "SELECT * FROM public.pim_resolve(%s::uuid[])", (ids,)
    )}


def _products(conn, *, lock: bool = False) -> dict[str, dict]:
    query = """
        SELECT p.id, p.erp_code, p.erp_name, p.commercial_status::text AS commercial_status, p.is_published,
               p.brand_id, b.source_brand_id, p.format, p.range_id, p.range_color_id,
               p.sale_form::text AS sale_form, t.code AS type
        FROM public.product p
        LEFT JOIN public.product_type t ON t.id=p.product_type_id
        LEFT JOIN public.brand b ON b.id=p.brand_id
        WHERE p.commercial_status='APPROVED' ORDER BY p.id
    """
    return {r["erp_code"]: r for r in conn.execute(query + (" FOR UPDATE OF p" if lock else ""))}


def _value(candidate: Candidate, current: dict) -> object:
    match candidate.operation:
        case "TYPE":
            return current["type"]
        case "SALE_FORM":
            return current["sale_form"]
        case "ATTRIBUTE":
            return current["attributes"].get(candidate.field)
        case "COLOR":
            return current["color_classification"]
        case "TECHNIQUES":
            return current["techniques"]
        case "MEMBERSHIP":
            return {key: current[key] for key in ("range_id", "presentation_id", "color_id")}
    return None


def _same(candidate: Candidate, before: object) -> bool:
    if candidate.operation == "ATTRIBUTE" and isinstance(before, dict) and before["state"] == "VALUE":
        value = before["value"]
        return (Decimal(str(value)) == Decimal(str(candidate.value))
                if before["kind"] in {"DECIMAL", "INTEGER"} else value == candidate.value)
    if candidate.operation == "COLOR" and isinstance(before, dict):
        return before["primary"] == candidate.value and not before["secondary"]
    if candidate.operation == "TECHNIQUES" and isinstance(before, dict):
        return [r["code"] for r in before["members"]] == candidate.value
    return candidate.operation in {"TYPE", "SALE_FORM"} and before == candidate.value


def _dictionary(conn) -> dict:
    attrs = {r["code"]: r for r in conn.execute(
        "SELECT id, code, kind::text, erp_basis::text FROM public.attribute_definition"
    )}
    applicable = {(r["type"], r["attribute"]) for r in conn.execute("""
        SELECT t.code AS type, a.code AS attribute FROM public.product_type_attribute ta
        JOIN public.product_type t ON t.id=ta.product_type_id
        JOIN public.attribute_definition a ON a.id=ta.definition_id
    """)}
    return {"attributes": attrs, "applicable": applicable}


def _attribute(conn, product: dict, candidate: Candidate, evidence_id: UUID, definition: dict) -> None:
    value = candidate.value
    kind = definition["kind"]
    fields = {
        "TEXT": ("text_value", str), "INTEGER": ("int_value", int), "DECIMAL": ("decimal_value", Decimal),
    }
    if kind == "ENUM_ONE":
        col = "option_id"
        row = conn.execute("SELECT id FROM public.attribute_option WHERE definition_id=%s AND code=%s",
                           (definition["id"], value)).fetchone()
        if row is None:
            raise CatalogError(f"Unknown option for {candidate.field}")
        val = row["id"]
    elif kind in fields:
        col, convert = fields[kind]
        val = convert(value)
    else:
        raise CatalogError(f"Unsupported ERP rule attribute kind: {kind}")
    conn.execute(sql.SQL("""
        INSERT INTO public.attribute_value
            (definition_id, kind, state, product_id, evidence_id, sale_scope, {})
        VALUES (%s, %s, 'VALUE', %s, %s, %s, %s)
        ON CONFLICT (product_id, definition_id) WHERE product_id IS NOT NULL DO UPDATE
        SET {}=excluded.{}, state='VALUE', evidence_id=excluded.evidence_id,
            sale_scope=excluded.sale_scope, context_hash=NULL
    """).format(*(sql.Identifier(col) for _ in range(3))),
        (definition["id"], kind, product["id"], evidence_id, product["sale_form"], val))


def _axis(conn, table: str, range_id: UUID, data: dict | None, evidence_id: UUID) -> UUID | None:
    if data is None:
        return None
    table_name = sql.Identifier("public", table)
    color = table == "range_color"
    code = sha256_hex([data["manufacturer_code"], data["label"]]) if color else data["code"]
    row = conn.execute(sql.SQL("SELECT id FROM {} WHERE range_id=%s AND code=%s").format(table_name),
                       (range_id, code)).fetchone()
    if row:
        return row["id"]
    columns = sql.SQL(", manufacturer_code") if color else sql.SQL("")
    placeholder = sql.SQL(", %s") if color else sql.SQL("")
    args = (range_id, code, data["label"], evidence_id)
    if color:
        args += (data["manufacturer_code"],)
    return conn.execute(sql.SQL("""
        INSERT INTO {} (range_id, code, name, evidence_id{}) VALUES (%s,%s,%s,%s{}) RETURNING id
    """).format(table_name, columns, placeholder), args).fetchone()["id"]


def _apply(conn, product: dict, c: Candidate, evidence_id: UUID, dictionary: dict) -> None:
    pid, v = product["id"], c.value
    match c.operation:
        case "TYPE":
            count = conn.execute("""
                UPDATE public.product p SET product_type_id=t.id, product_type_evidence_id=%s
                FROM public.product_type t WHERE p.id=%s AND t.code=%s
            """, (evidence_id, pid, v)).rowcount
            if count != 1:
                raise CatalogError("Unknown ERP typology code")
        case "SALE_FORM":
            conn.execute("UPDATE public.product SET sale_form=%s, sale_form_evidence_id=%s WHERE id=%s",
                         (v, evidence_id, pid))
        case "ATTRIBUTE":
            if (product["type"], c.field) not in dictionary["applicable"] or not product["sale_form"]:
                raise CatalogError("Attribute is not applicable in the current product context")
            _attribute(conn, product, c, evidence_id, dictionary["attributes"][c.field])
        case "COLOR":
            if product["range_color_id"]:
                raise CatalogError("Direct classification cannot override a range color")
            conn.execute("""
                DELETE FROM public.color_classification_secondary s USING public.color_classification c
                WHERE s.classification_id=c.id AND c.product_id=%s
            """, (pid,))
            count = conn.execute("""
                INSERT INTO public.color_classification (product_id, primary_family_id, evidence_id)
                SELECT %s,id,%s FROM public.color_family WHERE code=%s
                ON CONFLICT (product_id) DO UPDATE SET primary_family_id=excluded.primary_family_id,
                    evidence_id=excluded.evidence_id
            """, (pid, evidence_id, v)).rowcount
            if count != 1:
                raise CatalogError("Unknown ERP color family")
        case "TECHNIQUES":
            if not product["sale_form"]:
                raise CatalogError("Technique has no accredited sale scope")
            aid = conn.execute("""
                INSERT INTO public.technique_assignment (product_id, sale_scope, evidence_id) VALUES (%s,%s,%s)
                ON CONFLICT (product_id) DO UPDATE SET sale_scope=excluded.sale_scope,
                    evidence_id=excluded.evidence_id RETURNING id
            """, (pid, product["sale_form"], evidence_id)).fetchone()["id"]
            conn.execute("DELETE FROM public.technique_assignment_member WHERE assignment_id=%s", (aid,))
            count = conn.execute("""
                INSERT INTO public.technique_assignment_member (assignment_id, technique_id, evidence_id)
                SELECT %s,id,%s FROM public.technique WHERE code=ANY(%s)
            """, (aid, evidence_id, v)).rowcount
            if count != len(v):
                raise CatalogError("Unknown ERP technique")
        case "MEMBERSHIP":
            if not product["brand_id"]:
                raise CatalogError("ERP brand required for shared membership")
            rid = conn.execute("SELECT id FROM public.product_range WHERE brand_id=%s AND code=%s",
                               (product["brand_id"], v["range_code"])).fetchone()
            if rid is None:
                rid = conn.execute("""
                    INSERT INTO public.product_range (brand_id,code,name,evidence_id)
                    VALUES (%s,%s,%s,%s) RETURNING id
                """, (product["brand_id"], v["range_code"], v["range_label"], evidence_id)).fetchone()
            range_id = rid["id"]
            presentation_id = _axis(conn, "range_presentation", range_id, v.get("presentation"), evidence_id)
            color_id = _axis(conn, "range_color", range_id, v.get("color"), evidence_id)
            if color_id:
                direct = conn.execute("SELECT * FROM public.color_classification WHERE product_id=%s",
                                      (pid,)).fetchone()
                shared = conn.execute("SELECT * FROM public.color_classification WHERE range_color_id=%s",
                                      (color_id,)).fetchone()
                if direct:
                    def family_set(classification):
                        return {row["family_id"] for row in conn.execute("""
                            SELECT family_id FROM public.color_classification_secondary WHERE classification_id=%s
                        """, (classification["id"],))}

                    if shared is None or direct["primary_family_id"] != shared["primary_family_id"] or family_set(direct) != family_set(shared):
                        raise CatalogError("Membership requires an independently accredited color classification at range scope")
                    conn.execute("DELETE FROM public.color_classification WHERE id=%s", (direct["id"],))
            conn.execute("""
                UPDATE public.product SET range_id=%s, range_presentation_id=%s,
                    range_color_id=%s, membership_evidence_id=%s WHERE id=%s
            """, (range_id, presentation_id, color_id, evidence_id, pid))
        case _:
            raise CatalogError("A diagnostic cannot be accepted as a fact")


def _protected(c: Candidate, p: dict, current: dict, before: object) -> str | None:
    if c.review:
        return c.review
    if p["is_published"]:
        return "Published SKU"
    if c.operation in {"TYPE", "SALE_FORM"} and p["range_id"]:
        return "Change may alter inherited knowledge"
    if c.operation == "COLOR" and p["range_color_id"]:
        return "Shared color classification"
    if before is not None and not (
        c.operation == "ATTRIBUTE" and isinstance(before, dict) and before["state"] == "UNINFORMED"
    ):
        return "Changes accepted or inherited knowledge"
    if c.operation in {"ATTRIBUTE", "TECHNIQUES"} and current["invalid_membership"]:
        return "Invalid inherited context"
    return None


def _erp_contradiction(c: Candidate, product: dict) -> str | None:
    text = normalize(product["format"])
    if c.field == "volume" and text:
        match = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(ML|LITROS?|L)", text)
        if match and Decimal(match[1].replace(",", ".")) * (1 if match[2] == "ML" else 1000) != Decimal(c.value):
            return "ERP description and format disagree"
    if c.field == "paper_size" and text in {"A2", "A3", "A4", "A5"} and text != c.value:
        return "ERP description and format disagree"
    return None


def _stored_local_facts(conn) -> tuple[set, set]:
    attributes = {(r["product_id"], r["definition_id"]) for r in conn.execute(
        "SELECT product_id, definition_id FROM public.attribute_value WHERE product_id IS NOT NULL"
    )}
    techniques = {r["product_id"] for r in conn.execute(
        "SELECT product_id FROM public.technique_assignment WHERE product_id IS NOT NULL"
    )}
    return attributes, techniques


def review(settings: Settings, proposal_ids: list[UUID], *, actor: str = "", decision: str | None = None,
           expected_revision: int | None = None, expected_impact: str | None = None) -> dict:
    if not proposal_ids or len(set(proposal_ids)) != len(proposal_ids):
        raise CatalogError("Review requires distinct proposal IDs")
    if decision not in {None, "ACCEPTED", "REJECTED"} or (decision and not actor.strip()):
        raise CatalogError("A valid decision and actor are required")
    current_source = {
        row.prod_cod: {e.fingerprint for e in build_evidence(row)}
        for row in extract_pim_origin(settings.dw_database_url, mode="OFFICIAL").rows
    }
    with ecommerce_transaction(settings.ecommerce_database_url, dry_run=False) as conn:
        _lock_facts(conn)
        proposals = conn.execute("""
            SELECT * FROM public.pim_proposal WHERE id=ANY(%s) ORDER BY product_id,
                CASE operation WHEN 'TYPE' THEN 0 WHEN 'SALE_FORM' THEN 1 ELSE 2 END, id
            FOR UPDATE
        """, (proposal_ids,)).fetchall()
        if len(proposals) != len(proposal_ids) or any(row["status"] != "PENDING" for row in proposals):
            raise CatalogError("A proposal is missing or already decided")
        targets = {p["id"]: p for p in _products(conn, lock=True).values()}
        if any(row["product_id"] not in targets for row in proposals):
            raise CatalogError("A proposal target is no longer APPROVED")
        ids = [r["id"] for r in conn.execute("SELECT id FROM public.product ORDER BY id FOR UPDATE")]
        revision = _revision(conn)
        if decision and revision != expected_revision:
            raise CatalogError("Catalog revision changed; recalculate and review the current impact")
        dictionary = _dictionary(conn)
        before = _snapshot(conn, ids)
        seen = set()
        changes = []
        diagnostics = []
        conn.execute("SAVEPOINT impact_preview")
        for row in proposals:
            c = Candidate(**{k: v for k, v in row["candidate"].items() if k != "ruleset"})
            p = targets[row["product_id"]]
            key = p["id"], c.operation, c.field
            if key in seen and c.operation != "REVIEW":
                raise CatalogError("The selection contains competing proposals for the same fact")
            seen.add(key)
            if row["payload_version"] != 1 or row["candidate"]["ruleset"] != RULESET:
                raise CatalogError("Proposal ruleset or payload version is obsolete")
            evidence = conn.execute("""
                SELECT e.* FROM public.pim_proposal_evidence pe JOIN public.pim_evidence e ON e.id=pe.evidence_id
                WHERE pe.proposal_id=%s AND e.literal->>'prod_cod'=%s AND e.literal->>'kind'='erp_observation'
                ORDER BY e.id
            """, (row["id"], p["erp_code"])).fetchall()
            if c.operation == "REVIEW" or len(evidence) != 1 or not evidence[0]["literal"]["provenance_complete"]:
                diagnostics.append(str(row["id"]))
                continue
            ev = evidence[0]
            if (ev["fingerprint"] not in current_source.get(p["erp_code"], set())
                    or normalize(ev["literal"]["values"]["descripcion"]) != normalize(p["erp_name"])):
                diagnostics.append(str(row["id"]))
                continue
            if _erp_contradiction(c, p):
                diagnostics.append(str(row["id"]))
                continue
            try:
                with conn.transaction():
                    _apply(conn, p, c, ev["id"], dictionary)
            except CatalogError as error:
                diagnostics.append({"proposal": str(row["id"]), "reason": str(error)})
                continue
            if c.operation == "TYPE":
                p["type"] = c.value
            elif c.operation == "SALE_FORM":
                p["sale_form"] = c.value
        after = _snapshot(conn, ids)
        for pid in ids:
            difference = {key: {"before": value, "after": after[pid][key]}
                          for key, value in before[pid].items() if value != after[pid][key]}
            if difference:
                changes.append({"sku": before[pid]["erp_code"], "changes": difference})
        impact = {"revision": revision, "proposals": sorted(map(str, proposal_ids)), "changes": changes,
                  "diagnostics": diagnostics}
        # New entity UUIDs are allocated in the preview savepoint; hash stable inputs and the prior revision.
        digest = sha256_hex([revision, sorted((str(row["id"]), row["dedupe_key"]) for row in proposals)])
        if decision != "ACCEPTED":
            conn.execute("ROLLBACK TO SAVEPOINT impact_preview")
        if decision:
            if expected_impact != digest:
                raise CatalogError("The reviewed impact does not match the requested decision")
            if decision == "ACCEPTED" and diagnostics:
                raise CatalogError("A diagnostic or contradictory/stale ERP proposal cannot be accepted")
            conn.execute("""
                UPDATE public.pim_proposal SET status=%s, decided_at=now(), decided_by=%s, decision_mode='HUMAN'
                WHERE id=ANY(%s)
            """, (decision, actor.strip(), proposal_ids))
    return {"decision": decision, "impact": impact, "impact_sha256": digest}


def enrich(settings: Settings, *, apply: bool, expect_count: int, expect_sha256: str) -> dict:
    extracted = extract_pim_origin(settings.dw_database_url, mode="OFFICIAL")
    if len(extracted.rows) != expect_count or extracted.sha256 != expect_sha256:
        raise CatalogError("OFFICIAL differs from the reviewed count or source SHA-256")
    candidates = [(row, extract_candidates(row), build_evidence(row)) for row in extracted.rows]
    with ecommerce_transaction(settings.ecommerce_database_url, dry_run=not apply) as conn:
        if apply:
            _lock_facts(conn)
        targets = _products(conn, lock=apply)
        if set(targets) != {row.prod_cod for row in extracted.rows}:
            raise CatalogError("OFFICIAL and the exact local APPROVED code set differ")
        dictionary = _dictionary(conn)
        stored_attrs, stored_techniques = _stored_local_facts(conn)
        attr_owners = {pid for pid, _ in stored_attrs}
        before_all = _snapshot(conn, [p["id"] for p in targets.values()])
        evidence = ingest_pim_evidence(conn, extracted, dry_run=not apply, extracted_at=datetime.now(timezone.utc))
        evidence_keys = [ev.fingerprint for _, _, evs in candidates for ev in evs]
        evidences = {r["fingerprint"]: r["id"] for r in conn.execute(
            "SELECT id,fingerprint FROM public.pim_evidence WHERE fingerprint=ANY(%s)", (evidence_keys,)
        )}
        planned = []
        for row, facts, evs in candidates:
            p = targets[row.prod_cod]
            live = before_all[p["id"]]
            primary = evs[0]
            expected_type = next((c.value for c in facts if c.operation == "TYPE"), None)
            expected_form = next((c.value for c in facts if c.operation == "SALE_FORM"), None)
            for c in facts:
                key = sha256_hex([str(p["id"]), RULESET, c.operation, c.field, c.value,
                                  [ev.fingerprint for ev in evs]])
                matches_erp = row.master_state != "SINGLE" or normalize(
                    row.source_rows[0]["descripcion"]
                ) == normalize(p["erp_name"])
                planned.append((key, p, live, c, primary, evs, expected_type, expected_form, matches_erp))
        known = {r["dedupe_key"] for r in conn.execute(
            "SELECT dedupe_key FROM public.pim_proposal WHERE dedupe_key=ANY(%s)", ([r[0] for r in planned],)
        )}
        revision = _revision(conn)
        by_operation: Counter = Counter()
        by_field: Counter = Counter()
        by_reason: Counter = Counter()
        batch_id = None
        pending = []
        for key, p, live, c, primary, evs, expected_type, expected_form, matches_erp in planned:
            before = _value(c, live)
            attr = dictionary["attributes"][c.field] if c.operation == "ATTRIBUTE" else None
            reason = _protected(c, p, live, before) or _erp_contradiction(c, p)
            if not matches_erp:
                reason = reason or "Local ERP description does not match the reviewed DW cut"
            if c.operation in {"TYPE", "SALE_FORM"} and (p["id"] in stored_techniques or p["id"] in attr_owners):
                reason = reason or "Change may expose stored SKU knowledge"
            if attr and (p["id"], attr["id"]) in stored_attrs:
                reason = reason or "Changes stored SKU knowledge"
            if c.operation == "TECHNIQUES" and p["id"] in stored_techniques:
                reason = reason or "Changes stored SKU knowledge"
            if c.operation not in {"TYPE", "SALE_FORM", "REVIEW"} and (
                expected_type != p["type"] or expected_form != p["sale_form"]
            ):
                reason = reason or "ERP candidate differs from the accepted product context"
            if c.operation in {"ATTRIBUTE", "TECHNIQUES"} and not p["sale_form"]:
                reason = reason or "No accepted sale form"
            if attr and (p["type"], c.field) not in dictionary["applicable"]:
                reason = reason or "No applicable accepted typology"
            if key in known:
                state = "existing"
            elif _same(c, before):
                state = "unchanged"
            else:
                state = "pending" if reason else "auto"
                if reason:
                    by_reason[reason] += 1
                if apply and not reason:
                    _apply(conn, p, c, evidences[primary.fingerprint], dictionary)
                if not reason and c.operation == "TYPE":
                    p["type"] = c.value
                if not reason and c.operation == "SALE_FORM":
                    p["sale_form"] = c.value
                if apply:
                    pending.append((key, p, c, attr, before, reason, evs))
            by_operation[f"{c.operation}:{state}"] += 1
            if c.operation == "ATTRIBUTE":
                by_field[f"{c.field}:{state}"] += 1
            if c.operation == "TYPE":
                by_field[f"type/{c.value}:{state}"] += 1
        if apply and pending:
            batch_id = conn.execute("INSERT INTO public.pim_batch(source_ref) VALUES (%s) RETURNING id",
                                    (SOURCE_REF,)).fetchone()["id"]
            current_revision = _revision(conn)
            for key, p, c, attr, before, reason, evs in pending:
                payload = asdict(c)
                payload["ruleset"] = RULESET
                status = "PENDING" if reason else "ACCEPTED"
                proposal_id = conn.execute("""
                    INSERT INTO public.pim_proposal
                        (batch_id,operation,product_id,definition_id,payload_version,before,candidate,impact,
                         expected_revision,dedupe_key,status,decided_at,decided_by,decision_mode)
                    VALUES (%s,%s,%s,%s,1,%s,%s,%s,%s,%s,%s,
                            CASE WHEN %s THEN now() END, %s, %s) RETURNING id
                """, (batch_id, c.operation, p["id"], attr["id"] if attr else None, Jsonb(before),
                      Jsonb(payload), Jsonb({"sku": p["erp_code"], "review": reason, "published": p["is_published"]}),
                      current_revision if reason else revision, key, status, not bool(reason),
                      None if reason else RULESET, None if reason else "AUTO")).fetchone()["id"]
                conn.cursor().executemany("INSERT INTO public.pim_proposal_evidence VALUES (%s,%s)",
                                         [(proposal_id, evidences[ev.fingerprint]) for ev in evs])
    return {"mode": "apply" if apply else "dry-run", "skus": len(extracted.rows), "sha256": extracted.sha256,
            "blocked": sum(row.catalog_status == "BLOCKED" for row in extracted.rows),
            "batch_id": str(batch_id) if batch_id else None, "evidence": asdict(evidence.evidence),
            "operations": dict(sorted(by_operation.items())), "fields": dict(sorted(by_field.items())),
            "review_reasons": dict(sorted(by_reason.items()))}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Internal ERP-only PIM enrichment (OFFICIAL)")
    parser.add_argument("--apply", action="store_true", help="Persist the reviewed OFFICIAL batch")
    parser.add_argument("--expect-count", required=True, type=int)
    parser.add_argument("--expect-sha256", required=True, type=sha256_argument)
    args = parser.parse_args(argv)
    try:
        result = enrich(load_settings(), apply=args.apply, expect_count=args.expect_count,
                        expect_sha256=args.expect_sha256)
    except (CatalogError, psycopg.Error) as error:
        report_error(error)
        return 1
    print(json.dumps(result, indent=2))
    return 0


def review_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Review effective impact or decide an internal PIM proposal batch")
    parser.add_argument("proposal_ids", nargs="+", type=UUID)
    parser.add_argument("--decision", choices=("ACCEPTED", "REJECTED"))
    parser.add_argument("--actor", default="")
    parser.add_argument("--expect-revision", type=int)
    parser.add_argument("--expect-impact", type=sha256_argument)
    args = parser.parse_args(argv)
    try:
        result = review(load_settings(), args.proposal_ids, actor=args.actor, decision=args.decision,
                        expected_revision=args.expect_revision, expected_impact=args.expect_impact)
    except (CatalogError, psycopg.Error) as error:
        report_error(error)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
