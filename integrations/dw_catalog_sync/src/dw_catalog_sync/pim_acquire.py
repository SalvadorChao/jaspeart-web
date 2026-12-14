"""Persist and replay the acquisition layer for a reviewed OFFICIAL DW cut."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from uuid import UUID

import psycopg
from psycopg.types.json import Jsonb

from . import CatalogError, pim_origin, pim_rules
from .config import Settings, load_settings, preview_environment
from .load import ecommerce_transaction
from .pim_evidence import build_evidence, ingest_pim_evidence, source_summary
from .pim_external import VERSION, assertion, persist_captures, read_captures
from .pim_origin import COLUMNS, canonical_json, sha256_hex

CUT_VERSION = "erp-acquisition-v1"
BATCH_SOURCE = "pim:acquisition:wave1"


def rule_identity() -> dict:
    return {"name": pim_rules.RULESET, "files": {
        Path(path).name: hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for path in (pim_origin.__file__, pim_rules.__file__, __file__)
    }}


def knowledge(extraction: pim_origin.OriginExtraction) -> list[dict]:
    result = []
    for row in extraction.rows:
        evidence = build_evidence(row)
        metadata = {name: getattr(row, name) for name, _ in COLUMNS[:-1] if name not in {"referencia_fabricante", "clacol", "field_states"}}
        raw = row.source_rows[0] if row.master_state == "SINGLE" else None
        claims = []
        for candidate in pim_rules.extract_candidates(row):
            claims.append(assertion(candidate.field or candidate.operation.lower(), raw, locator=evidence[0].locator,
                                    state="DIAGNOSTIC" if candidate.operation == "REVIEW" else "VALUE",
                                    normalized=candidate.value, operation=candidate.operation, rule=candidate.rule,
                                    review=candidate.review, evidence=[item.fingerprint for item in evidence]))
        result.append({"row": metadata, "evidence": [item.fingerprint for item in evidence], "assertions": claims})
    return result


def cut_manifest(extraction: pim_origin.OriginExtraction) -> dict:
    rows = knowledge(extraction)
    return json.loads(canonical_json({
        "version": CUT_VERSION, "contract": pim_origin.CONTRACT, "mode": extraction.mode, "origin": source_summary(extraction),
        "rules": rule_identity(), "rows": [{"row": row["row"], "evidence": row["evidence"]} for row in rows],
        "assertion_count": sum(len(row["assertions"]) for row in rows),
        "assertion_hash": sha256_hex(rows),
    }))


def replay_cut(conn, manifest: dict) -> list[dict]:
    if manifest["version"] != CUT_VERSION or manifest["rules"] != rule_identity():
        raise CatalogError("Replay requires the exact recorded ERP rule and adapter versions")
    keys = sorted({key for entry in manifest["rows"] for key in entry["evidence"]})
    literals = {row["fingerprint"]: row["literal"] for row in conn.execute(
        "SELECT fingerprint, literal FROM public.pim_evidence WHERE fingerprint = ANY(%s)", (keys,)
    )}
    if len(keys) != len(literals):
        raise CatalogError("Missing ERP evidence referenced by the cut")
    recovered = []
    for entry in manifest["rows"]:
        row = dict(entry["row"])
        *observations, state = (literals[key] for key in entry["evidence"])
        if row["source_extract_month"]:
            row["source_extract_month"] = datetime.fromisoformat(row["source_extract_month"]).date()
        row.update(state["values"], field_states=state["field_states"],
                   source_rows=[{**obs["provenance"], **obs["values"]} for obs in observations])
        recovered.append(row)
    extraction = pim_origin.build_origin_extraction(recovered, mode=manifest["mode"])
    rows = knowledge(extraction)
    if extraction.sha256 != manifest["origin"]["sha256"] or sha256_hex(rows) != manifest["assertion_hash"]:
        raise CatalogError("The replay does not reproduce the source and assertion fingerprints")
    return rows


def dictionary(conn) -> dict[str, set[str]]:
    result = defaultdict(set)
    for row in conn.execute("""
        SELECT t.code AS type, a.code AS attribute FROM public.product_type_attribute ta
        JOIN public.product_type t ON t.id = ta.product_type_id
        JOIN public.attribute_definition a ON a.id = ta.definition_id
    """):
        result[row["type"]].add(row["attribute"])
    return result


def capture_applies(meta: dict, observation: dict) -> bool:
    scope = meta.get("scope", {})
    return all(not scope.get(key) or observation.get(field) in scope[key] for key, field in
               (("brand_codes", "marca_cod"), ("family_codes", "familia_cod"), ("subfamily_codes", "subfamilia_cod")))


def identifier_hints(row, record: dict) -> bool:
    if record["kind"] != "REFERENCIA_COMERCIAL":
        return False
    for claim in record.get("assertions", []):
        if claim["state"] != "VALUE" or not isinstance(claim["literal"], str):
            continue
        value = claim["literal"]
        if claim["predicate"] == "manufacturer_reference" and value == row.referencia_fabricante:
            return True
        if claim["predicate"] == "gtin" and len(row.prod_cod) in (8, 12, 13, 14) and len(value) in (8, 12, 13, 14):
            if row.prod_cod.isascii() and row.prod_cod.isdigit() and value.isascii() and value.isdigit():
                if row.prod_cod.zfill(14) == value.zfill(14):
                    return True
    return False


def coverage(extraction, captures: list[dict], expected: dict[str, set[str]]) -> dict:
    attempts = []
    matrix = defaultdict(Counter)
    extra = Counter()
    for row in extraction.rows:
        obs = row.source_rows[0] if row.master_state == "SINGLE" else {}
        sources = [capture for capture in captures if capture_applies(capture["meta"], obs)]
        candidates = [(capture, record) for capture in sources for record in capture["records"] if identifier_hints(row, record)]
        product_type = next((claim.value for claim in pim_rules.extract_candidates(row) if claim.operation == "TYPE"), "SIN_TIPO")
        if candidates:
            status = "INDICIO" if len(candidates) == 1 else "VARIOS_INDICIOS"
        elif any(source["meta"]["access"] == "AUTHORIZED" and source["meta"].get("coverage") == "FULL_CATALOG"
                 for source in sources):
            status = "SIN_INDICIO_EN_CAPTURA"
        elif any(source["meta"]["access"] == "REFERENCE_ONLY" for source in sources):
            status = "REFERENCIA_CON_ACCESO_LIMITADO"
        elif any(source["meta"]["access"] == "AUTHORIZED" for source in sources):
            status = "SIN_INDICIO_EN_CAPTURA_PARCIAL"
        elif sources:
            status = "FUENTE_INACCESIBLE"
        else:
            status = "SIN_FUENTE"
        found = {claim["predicate"] for _, record in candidates for claim in record.get("assertions", []) if claim["state"] == "VALUE"}
        for field in sorted(expected.get(product_type, set()) | found):
            matrix[product_type][field] += field in found
        for field in found - expected.get(product_type, set()):
            extra[field] += 1
        attempts.append({
            "sku": row.prod_cod, "brand": obs.get("marca_cod"), "description": obs.get("descripcion"),
            "type": product_type, "catalog_status": row.catalog_status, "status": status,
            "scope": sorted({label for source in sources for label in source["meta"].get("lines", [])}),
            "sources": [source["fingerprint"] for source in sources],
            "candidates": [{"snapshot": capture["fingerprint"], "kind": record["kind"], "key": record["key"]}
                           for capture, record in candidates],
        })
    all_records = [record for capture in captures for record in capture["records"]]
    all_media = [item for record in all_records for item in record.get("media", [])]
    all_media.extend(item for capture in captures for item in capture["meta"].get("media_references", []))
    return {"attempts": attempts, "matrix": dict(matrix), "extra": extra,
            "external_predicates": Counter(claim["predicate"] for record in all_records for claim in record.get("assertions", [])),
            "records": Counter(record["kind"] for record in all_records),
            "media": all_media,
            "originals": len({item["content_hash"] for item in all_media if "content_hash" in item})}


def html_table(headings, rows) -> str:
    def cells(tag, items):
        return "".join(f"<{tag}>{escape(str(item if item is not None else ''))}</{tag}>" for item in items)
    return ("<table><thead><tr>" + cells("th", headings) + "</tr></thead><tbody>" +
            "".join("<tr>" + cells("td", row) + "</tr>" for row in rows) + "</tbody></table>")


def write_report(destination: Path, manifest: dict, results: dict, captures: list[dict], batch_id: str | None) -> None:
    attempts = results["attempts"]
    by_type = Counter(row["type"] for row in attempts)
    by_scope = Counter((row["brand"], ", ".join(row["scope"]), row["status"]) for row in attempts)
    def permission(value):
        return {True: "Sí", False: "Restringido", None: "Pendiente"}[value]

    sections = [
        ("Cobertura por marca ERP y ámbito de fuente", html_table(("Marca ERP", "Gamas consultadas", "Resultado", "SKU"),
          ((*key, count) for key, count in sorted(by_scope.items(), key=lambda entry: str(entry[0]))))),
        ("Fuentes y mecanismos de extracción", html_table(("Editor", "Recurso", "Acceso", "Método", "Derechos", "Registros", "Alcance y limitaciones"),
          ((m["source"]["editor"], m["url"], m["access"], m.get("adapter", "revisión de acceso"), m["rights_ref"], len(c["records"]), m.get("note"))
           for c in captures for m in [c["meta"]]))),
        ("Entidades externas", html_table(("Tipo", "Recuperadas"), ((kind, results["records"][kind]) for kind in
          ("GAMA", "COLOR", "PRESENTACION", "REFERENCIA_COMERCIAL")))),
        ("Matriz de atributos por tipología (con indicios)", html_table(("Tipología ERP", "Atributo", "Con indicio", "SKU del tipo"),
          ((kind, field, count, by_type[kind]) for kind, fields in sorted(results["matrix"].items())
           for field, count in sorted(fields.items())))),
        ("Atributos observados en capturas y adicionales por SKU", html_table(("Atributo", "Afirmaciones externas", "SKU adicionales con indicio"),
          ((key, count, results["extra"][key]) for key, count in sorted(results["external_predicates"].items())))),
        ("Imágenes por alcance, perspectiva y permiso", html_table(
          ("Ámbito", "Vista", "Finalidad", "Fuente", "Localizador", "Original conservado", "Conservación", "Transformación", "Publicación"),
          ((m["scope"], m["view"], m["purpose"], m["url"], m.get("locator"), "Sí" if "content_hash" in m else "No",
            permission(m["retention_allowed"]), permission(m["transformation_allowed"]), permission(m["publication_allowed"]))
           for m in results["media"]))),
        ("Detalle por SKU OFFICIAL", html_table(("SKU", "Marca ERP", "Descripción ERP", "Tipología", "Calidad", "Resultado", "Indicios"),
          ((a["sku"], a["brand"], a["description"], a["type"], a["catalog_status"], a["status"], len(a["candidates"])) for a in attempts))),
    ]
    content = "".join(f"<h2>{escape(title)}</h2>{table}" for title, table in sections)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wave 1 · Adquisición PIM</title><style>
body{{font:16px/1.5 system-ui;margin:2rem auto;max-width:76rem;padding:0 1rem;color:#172131}}
table{{border-collapse:collapse;font-size:.9rem;width:100%}}td,th{{text-align:left;padding:.45rem;border-bottom:1px solid #dfe4ea}}
th{{background:#eef1f6}}h2{{margin:2rem 0 .4rem}}code{{overflow-wrap:anywhere}}
</style></head><body><h1>Wave 1 · Adquisición PIM</h1>
<p>{len(attempts)} SKU OFFICIAL evaluados contra el alcance de las fuentes disponibles. Indicios preliminares, sin matching confirmado.</p>
<p>Corte DW <code>{escape(manifest["origin"]["sha256"])}</code>. Lote <code>{escape(batch_id or "previsualización")}</code>.
{manifest["assertion_count"]} afirmaciones y diagnósticos ERP. {results["originals"]} originales distintos.</p>
<p>El adquirente local opera sin servicios de pago. La preservación del PIM se verifica por separado antes y después de la carga.</p>
{content}</body></html>""", encoding="utf-8")


def acquire(settings, *, expected_count: int, expected_hash: str, plan: Path, storage: Path,
            report: Path, apply: bool) -> dict:
    environment = preview_environment(settings)
    extraction = pim_origin.extract_pim_origin(settings.dw_database_url, mode="OFFICIAL")
    if len(extraction.rows) != expected_count or extraction.sha256 != expected_hash:
        raise CatalogError("OFFICIAL differs from the reviewed count or source SHA-256")
    manifest = cut_manifest(extraction)
    captures = read_captures(plan, storage, apply=apply)
    batch_id = None
    with ecommerce_transaction(settings.ecommerce_database_url, dry_run=not apply, preview_env=environment) as conn:
        results = coverage(extraction, captures, dictionary(conn))
        if apply:
            evidence = ingest_pim_evidence(conn, extraction, dry_run=False, extracted_at=datetime.now(timezone.utc))
            if evidence.unknown:
                raise CatalogError("An OFFICIAL DW SKU is absent from the local Ecommerce catalog")
            snapshot_ids = persist_captures(conn, captures)
            batch = {**manifest, "snapshot_ids": snapshot_ids, "attempts": results["attempts"]}
            digest = sha256_hex(batch)
            conn.execute("""
                INSERT INTO public.pim_batch(source_ref,input_hash,manifest) VALUES (%s,%s,%s)
                ON CONFLICT (input_hash) DO NOTHING
            """, (BATCH_SOURCE, digest, Jsonb(batch)))
            batch_id = str(conn.execute("SELECT id FROM public.pim_batch WHERE input_hash=%s", (digest,)).fetchone()["id"])
            replay_cut(conn, batch)
    write_report(report, manifest, results, captures, batch_id)
    return {"batch_id": batch_id, "cut": manifest["origin"]["sha256"], "assertions": manifest["assertion_count"],
            "assertion_hash": manifest["assertion_hash"], "sources": len(captures), "records": results["records"],
            "statuses": Counter(row["status"] for row in results["attempts"]), "originals": results["originals"],
            "media_references": len(results["media"])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect-count", type=int)
    parser.add_argument("--expect-sha256")
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--storage", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--replay-batch", type=UUID)
    parser.add_argument("--export-assertions", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.replay_batch:
            if args.apply:
                parser.error("--apply cannot be used with --replay-batch")
            settings = Settings("", os.getenv("ECOMMERCE_DATABASE_URL", ""), os.getenv("ECOMMERCE_ENV"))
            with ecommerce_transaction(settings.ecommerce_database_url, dry_run=True, preview_env=preview_environment(settings)) as conn:
                batch = conn.execute("SELECT manifest FROM public.pim_batch WHERE id=%s AND source_ref=%s",
                                     (args.replay_batch, BATCH_SOURCE)).fetchone()
                if batch is None:
                    raise CatalogError("Acquisition batch not found")
                rows = replay_cut(conn, batch["manifest"])
            if args.export_assertions:
                args.export_assertions.parent.mkdir(parents=True, exist_ok=True)
                args.export_assertions.write_text(canonical_json(rows), encoding="utf-8")
            result = {"batch_id": str(args.replay_batch), "assertion_hash": sha256_hex(rows), "sku_count": len(rows)}
        else:
            if not all((args.expect_count, args.expect_sha256, args.manifest, args.storage, args.report)) or args.export_assertions:
                parser.error("acquisition requires --expect-count, --expect-sha256, --manifest, --storage and --report")
            result = acquire(load_settings(), expected_count=args.expect_count, expected_hash=args.expect_sha256,
                             plan=args.manifest, storage=args.storage, report=args.report, apply=args.apply)
    except (CatalogError, OSError, ValueError, TypeError, KeyError) as error:
        print(str(error), file=sys.stderr)
        return 2
    except psycopg.Error as error:
        print(f"PostgreSQL acquisition failed ({type(error).__name__})", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
