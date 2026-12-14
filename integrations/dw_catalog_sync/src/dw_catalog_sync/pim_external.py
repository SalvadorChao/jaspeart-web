"""Import reviewed external captures without sending ERP data to external services."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, UnidentifiedImageError
from psycopg.types.json import Jsonb

from . import CatalogError
from .pim_origin import sha256_hex

VERSION = "external-capture-v1"
KINDS = {"GAMA", "COLOR", "PRESENTACION", "REFERENCIA_COMERCIAL"}
STATES = {"VALUE", "ABSENT", "NOT_APPLICABLE", "UNKNOWN_EXCEPTION", "CONFLICT"}
SCOPES = {"INDIVIDUAL", "SET", "BOTH"}


def required_text(value, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise CatalogError(f"Expected nonempty text for {field}")
    return value


def public_url(value, field: str) -> str:
    value = required_text(value, field)
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise CatalogError(f"Expected HTTPS URL without credentials for {field}")
    return value


def timestamp(value, field: str) -> datetime:
    result = datetime.fromisoformat(required_text(value, field))
    if result.utcoffset() is None:
        raise CatalogError(f"Timezone is required for {field}")
    return result


def assertion(predicate: str, literal, *, locator: str, state: str = "VALUE", **qualifiers) -> dict:
    return {"predicate": predicate, "literal": literal, "locator": locator, "state": state, **qualifiers}


def feed_records(data: bytes, adapter: str, mapping: dict) -> list[dict]:
    if adapter == "json":
        records = json.loads(data)
        if not isinstance(records, list):
            raise CatalogError("An external JSON feed must contain a list of records")
        return records
    if adapter != "csv":
        raise CatalogError(f"Unsupported external adapter: {adapter}")

    result = []
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    fields = [mapping["key"], *mapping["fields"].values()]
    if set(fields) - set(reader.fieldnames or []) or len(set(reader.fieldnames or [])) != len(reader.fieldnames or []):
        raise CatalogError("Missing or duplicate CSV headers in mapped feed")
    for row in reader:
        locator = f"line:{reader.line_num}"
        if None in row or any(value is None for value in row.values()):
            raise CatalogError(f"Malformed CSV record at {locator}")
        result.append({
            "key": row[mapping["key"]], "kind": mapping["kind"], "locator": locator,
            "assertions": [assertion(predicate, row[column], locator=f"{locator}:{column}")
                           for predicate, column in mapping["fields"].items() if row[column].strip()],
        })
    return result


def read_input(root: Path, filename: str) -> bytes:
    local = Path(filename)
    path = (root / local).resolve()
    if local.is_absolute() or not path.is_relative_to(root):
        raise CatalogError("Capture files must be beneath their input directory")
    return path.read_bytes()


def store_blob(root: Path, data: bytes, *, apply: bool) -> dict[str, str]:
    digest = hashlib.sha256(data).hexdigest()
    key = f"sha256/{digest[:2]}/{digest}"
    target = root / key
    if apply and not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
            pending = Path(handle.name)
        try:
            pending.write_bytes(data)
            os.replace(pending, target)
        finally:
            pending.unlink(missing_ok=True)
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != digest:
        raise CatalogError(f"Stored blob failed its integrity check: {key}")
    return {"content_hash": digest, "storage_key": key}


def media_entry(item: dict, directory: Path, storage: Path, *, apply: bool) -> dict:
    entry = dict(item)
    asset_file = entry.pop("file", None)
    public_url(entry.get("url"), "image.url")
    for field in ("view", "purpose", "scope"):
        required_text(entry.get(field), f"image.{field}")
    if entry["scope"] not in KINDS:
        raise CatalogError("Image scope must be a documented external record kind")
    for action in ("retention_allowed", "transformation_allowed", "publication_allowed"):
        value = entry.setdefault(action, None)
        if value is not None and type(value) is not bool:
            raise CatalogError(f"Image permission must be true, false or unknown: {action}")
    state = entry.get("rights_state", "PENDING")
    if state not in {"PENDING", "ALLOWED", "REVOKED"} or (state != "PENDING" and not entry.get("rights_ref")):
        raise CatalogError("An affirmative image rights decision requires a traceable source")
    entry["rights_state"] = state
    valid_until = timestamp(entry["rights_valid_until"], "image.rights_valid_until") if entry.get("rights_valid_until") else None
    width, height = entry.get("width"), entry.get("height")
    if (width is None) != (height is None) or any(type(n) is not int or n <= 0 for n in (width, height) if n is not None):
        raise CatalogError("Image resolution must be a pair of positive integers")
    if {"content_hash", "storage_key"} & entry.keys():
        raise CatalogError("Image storage references must come from verified file bytes")
    if asset_file:
        if entry.get("retention_allowed") is not True or not entry.get("rights_ref"):
            raise CatalogError("Retaining an original requires documented retention rights")
        if valid_until and valid_until <= datetime.now(valid_until.tzinfo):
            raise CatalogError("Image retention permission has expired")
        data = read_input(directory, asset_file)
        try:
            with Image.open(io.BytesIO(data)) as original:
                verified_mime = original.get_format_mimetype()
                verified_size = original.size
                original.verify()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError) as error:
            raise CatalogError("Unrecognized or corrupt original image") from error
        if not verified_mime or not verified_mime.startswith("image/") or entry.get("mime_type", verified_mime) != verified_mime:
            raise CatalogError("The retained original does not match the declared image format")
        if width is not None and (width, height) != verified_size:
            raise CatalogError("The retained original does not match the declared resolution")
        entry.update(store_blob(storage, data, apply=apply), mime_type=verified_mime,
                     width=verified_size[0], height=verified_size[1])
    return entry


def validate_records(records: list[dict], directory: Path, storage: Path, *, apply: bool) -> list[dict]:
    for record in records:
        required_text(record.get("key"), "record.key")
        required_text(record.get("locator"), "record.locator")
        if record.get("kind") not in KINDS:
            raise CatalogError("Unknown external record kind")
        for claim in record.get("assertions", []):
            required_text(claim.get("predicate"), "assertion.predicate")
            required_text(claim.get("locator"), "assertion.locator")
            if claim.get("state") not in STATES or "literal" not in claim or (
                claim["state"] == "VALUE" and claim["literal"] is None
            ):
                raise CatalogError("An assertion requires a valid state and its original literal")
            if "sale_scope" in claim and claim["sale_scope"] not in SCOPES:
                raise CatalogError("Unknown assertion sale scope")
        for relation in record.get("relations", []):
            for field in ("predicate", "target_key", "locator"):
                required_text(relation.get(field), f"relation.{field}")
            if relation.get("target_kind") not in KINDS:
                raise CatalogError("Unknown external relation target kind")
        record["media"] = [media_entry(item, directory, storage, apply=apply) for item in record.get("media", [])]
    keys = {(record["kind"], record["key"]) for record in records}
    if len(keys) != len(records):
        raise CatalogError("Duplicate external record key in a capture")
    return sorted(records, key=lambda record: (record["kind"], record["key"]))


def read_captures(manifest: Path, storage: Path, *, apply: bool) -> list[dict]:
    plan = json.loads(manifest.read_text(encoding="utf-8-sig"))
    directory = manifest.resolve().parent
    captures = []
    for item in plan["captures"]:
        source = item["source"]
        required_text(source.get("code"), "source.code")
        required_text(source.get("editor"), "source.editor")
        public_url(source.get("home_url"), "source.home_url")
        if source.get("kind") not in {"MANUFACTURER", "SUPPLIER", "EDITORIAL"}:
            raise CatalogError("Unknown external source kind")
        public_url(item.get("url"), "capture.url")
        timestamp(item.get("captured_at"), "capture.captured_at")
        access = item.get("access")
        if access not in {"AUTHORIZED", "REFERENCE_ONLY", "INACCESSIBLE"}:
            raise CatalogError("Unknown capture access status")
        required_text(item.get("rights_ref"), "capture.rights_ref")
        filename = item.get("file")
        document_file = item.get("document_file")
        if (access == "AUTHORIZED") != bool(filename):
            raise CatalogError("Only an authorized capture can include a source file")
        if document_file and access != "AUTHORIZED":
            raise CatalogError("Only an authorized capture can retain the original document")
        metadata = {k: v for k, v in item.items() if k not in {"file", "document_file", "document"}}
        references = item.get("media_references", [])
        if any(reference.get("file") for reference in references):
            raise CatalogError("A source-level image candidate is a reference, without a retained file")
        if references:
            metadata["media_references"] = [media_entry(reference, directory, storage, apply=False)
                                             for reference in references]
        records = []
        blob = {}
        if filename:
            data = read_input(directory, filename)
            raw = feed_records(data, required_text(item.get("adapter"), "capture.adapter"), item.get("mapping", {}))
            records = validate_records(raw, directory, storage, apply=apply)
            blob = store_blob(storage, data, apply=apply)
            if document_file:
                metadata["document"] = store_blob(storage, read_input(directory, document_file), apply=apply)
        fingerprint = sha256_hex([VERSION, {k: v for k, v in metadata.items() if k != "captured_at"}, blob, records])
        captures.append({"meta": metadata, "records": records, "fingerprint": fingerprint, **blob})
    return sorted(captures, key=lambda capture: capture["fingerprint"])


def persist_captures(conn, captures: list[dict]) -> list[str]:
    ids = []
    for capture in captures:
        meta = capture["meta"]
        source = meta["source"]
        conn.execute("""
            INSERT INTO public.external_source(code, editor, kind, home_url)
            VALUES (%s, %s, %s::pim_evidence_source, %s) ON CONFLICT (code) DO NOTHING
        """, (source["code"], source["editor"], source["kind"], source["home_url"]))
        stored = conn.execute("SELECT id, editor, kind, home_url FROM public.external_source WHERE code=%s",
                              (source["code"],)).fetchone()
        if any(stored[key] != source[key] for key in ("editor", "kind", "home_url")):
            raise CatalogError(f"Source identity differs for {source['code']}")
        conn.execute("""
            INSERT INTO public.external_snapshot(source_id, url, captured_at, fingerprint, storage_key, content_hash, manifest)
            VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (fingerprint) DO NOTHING
        """, (stored["id"], meta["url"], meta["captured_at"], capture["fingerprint"], capture.get("storage_key"),
              capture.get("content_hash"), Jsonb(meta)))
        snapshot_id = conn.execute("SELECT id FROM public.external_snapshot WHERE fingerprint=%s",
                                   (capture["fingerprint"],)).fetchone()["id"]
        ids.append(str(snapshot_id))
        for record in capture["records"]:
            store_record(conn, record, snapshot_id, capture)
    return ids


def store_record(conn, record: dict, snapshot_id, capture: dict) -> None:
    meta = capture["meta"]
    key = (snapshot_id, VERSION, record["kind"], record["key"])
    row_id = conn.execute("""
        INSERT INTO public.external_record(snapshot_id, extractor, kind, local_key, locator, payload)
        VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (snapshot_id, extractor, kind, local_key) DO NOTHING
        RETURNING id
    """, (*key, record["locator"], Jsonb(record))).fetchone()
    if row_id is None:
        return
    media = record.get("media", [])
    identity = sha256_hex([capture["fingerprint"], VERSION, record["kind"], record["key"]])
    evidence_id = conn.execute("""
        INSERT INTO public.pim_evidence(source_kind, source_ref, locator, source_version, source_hash, extracted_at,
                                       method, literal, fingerprint, external_record_id)
        VALUES (%s::pim_evidence_source,%s,%s,%s,%s,%s,'IMPORT',%s,%s,%s) RETURNING id
    """, (meta["source"]["kind"], meta["url"], record["locator"], meta.get("edition"), capture.get("content_hash"),
          meta["captured_at"], Jsonb({"kind": "external_record", "key": record["key"]}),
          identity, row_id["id"])).fetchone()["id"]
    for item in media:
        if item.get("storage_key"):
            conn.execute("""
                INSERT INTO public.media_asset(storage_key, content_hash, mime_type, width, height, source_evidence_id,
                                               rights_evidence_id, rights_state, rights_valid_until)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (content_hash) DO NOTHING
            """, (item["storage_key"], item["content_hash"], item["mime_type"], item.get("width"), item.get("height"),
                  evidence_id, evidence_id, item["rights_state"], item.get("rights_valid_until")))
