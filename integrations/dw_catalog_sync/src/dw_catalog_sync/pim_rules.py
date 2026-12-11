"""Versioned, ERP-only extraction. Candidates are not accepted facts."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal

from .pim_origin import OriginRow, has_provenance

RULESET = "erp-domain-v1"


@dataclass(frozen=True)
class Candidate:
    operation: str
    value: str | int | list[str] | dict
    rule: str
    field: str | None = None
    review: str | None = None


def normalize(text: str | None) -> str:
    return " ".join(
        "".join(c for c in unicodedata.normalize("NFD", (text or "").upper()) if not unicodedata.combining(c)).split()
    )


PAINT = {
    "ACRYLIC_PAINT": ("ACRYLIC", r"\bACRILIC[OA]\b"),
    "OIL_PAINT": ("OIL", r"\bOLEO\b"),
    "WATERCOLOR_PAINT": ("WATERCOLOR", r"\bACUARELA\b"),
}
SERIES = (
    ("ACRYLIC_PAINT", r"\bAMSTERDAM\b", "AMSTERDAM", "Amsterdam"),
    ("OIL_PAINT", r"\bWINTON\b", "WINTON", "Winton"),
    ("OIL_PAINT", r"\bVAN\s*GOGH\b", "VAN_GOGH_OIL", "Van Gogh Oleo"),
    ("WATERCOLOR_PAINT", r"\bVAN\s*GOGH\b", "VAN_GOGH_WATERCOLOR", "Van Gogh Acuarela"),
    ("ART_PAPER", r"\bFAB\s*(?:RIANO\s*)?1264\b", "FABRIANO_1264", "Fabriano 1264"),
)
COLOR = {
    "BLANCO": "WHITE", "AMARILLO": "YELLOW", "NARANJA": "ORANGE",
    "ROJO": "RED", "ROSA": "PINK", "VIOLETA": "PURPLE",
    "AZUL": "BLUE", "VERDE": "GREEN", "MARRON": "BROWN", "GRIS": "GRAY", "NEGRO": "BLACK",
}
VOLUME = r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s*(ML|LITROS?|L)\b"
SET = r"\b(?:SET|ESTUCHE|SURTIDO)\b|\b\d+\s*[X×]\s*\d+(?:[.,]\d+)?\s*ML\b"


def _type(description: str, obs: dict) -> str | None:
    family = (obs["familia_cod"] or "").lstrip("0")
    if family == "10" and re.match(r"(?:BLOC|PAPEL)\b", description):
        return "ART_PAPER"
    if family == "6":
        for kind, pattern in (
            ("BRUSH_CLEANER", r"\b(?:LIMPIADOR|JABON)\b"),
            ("SOLVENT", r"\b(?:DISOLVENTE|TREMENTINA|AGUARRAS|WHITE SPIRIT|ESENCIA DE PETROLEO)\b"),
            ("VARNISH", r"\b(?:BARNIZ|PROTECTOR)\b"),
            ("MEDIUM", r"\b(?:MEDIO|MEDIUM|RETARDADOR|DILUYENTE|ACEITE (?:DE )?LINAZA|ACEITE UNIVERSAL)\b"),
        ):
            if re.search(pattern, description):
                return kind
        return None
    kind = {"1": "OIL_PAINT", "2": "ACRYLIC_PAINT", "3": "WATERCOLOR_PAINT"}.get(family)
    if kind and (re.search(PAINT[kind][1], description)
                 or (kind == "WATERCOLOR_PAINT" and re.search(r"\bGODET\b", description))):
        return kind
    return None


def extract_candidates(row: OriginRow) -> list[Candidate]:
    if row.master_state != "SINGLE" or not has_provenance(row.source_rows[0]):
        return [Candidate("REVIEW", {"master_state": row.master_state}, "master",
                          review="ERP observation absent, multiple or not traceable")]
    obs = row.source_rows[0]
    text = normalize(obs["descripcion"])
    result: list[Candidate] = []

    def attr(code: str, values: set[str | int], review: str | None = None) -> None:
        if len(values) == 1:
            result.append(Candidate("ATTRIBUTE", next(iter(values)), code, code, review))
        elif values:
            result.append(Candidate("REVIEW", {"alternatives": sorted(values)}, code, code,
                                    "Contradictory matches"))

    kind = _type(text, obs)
    if kind is None:
        return [Candidate("REVIEW", {"description": obs["descripcion"]}, "product_type",
                          review="No unambiguous ERP typology")]
    result.append(Candidate("TYPE", kind, "family-and-description"))
    is_set = bool(re.search(SET, text))
    result.append(Candidate("SALE_FORM", "SET" if is_set else "INDIVIDUAL", "sale-form-context"))
    series = next(((code, label) for owner, pattern, code, label in SERIES
                   if owner == kind and re.search(pattern, text)), None)
    axes: dict = {}

    if kind in PAINT:
        result.append(Candidate("TECHNIQUES", [PAINT[kind][0]], "paint-type"))
    else:
        use_text = "" if kind == "ART_PAPER" and not re.search(r"\b(?:DRAWING|ESBOZO|ACUARELA|MIX MEDIA)\b", text) else text
        techniques = {tech for tech, expression in (
            ("ACRYLIC", r"\bACRILIC[OA]S?\b"), ("OIL", r"\bOLEOS?\b"),
            ("WATERCOLOR", r"\bACUARELAS?\b"), ("GOUACHE", r"\bGOUACHE\b"),
            ("DRAWING", r"\b(?:DRAWING|ESBOZO)\b"), ("MIXED_MEDIA", r"\bMIX(?:ED)? MEDIA\b"),
        ) if re.search(expression, use_text)}
        if techniques:
            result.append(Candidate("TECHNIQUES", sorted(techniques), "explicit-techniques"))

    volumes = {format((Decimal(number.replace(",", ".")) * (1 if unit == "ML" else 1000)).normalize(), "f")
               for number, unit in re.findall(VOLUME, text) if Decimal(number.replace(",", ".")) > 0}
    if is_set:
        counts = {int(n) for n in re.findall(r"\b(\d+)\s*[X×]\s*\d+(?:[.,]\d+)?\s*ML\b", text)}
        attr("unit_count", counts)
        if counts:
            attr("unit_volume", volumes)
    elif kind != "ART_PAPER":
        attr("volume", volumes)
        if len(volumes) == 1:
            axes["presentation"] = {"code": f"ML_{next(iter(volumes))}", "label": f"{next(iter(volumes))} ml"}
        containers = {code for code, expression in (
            ("HALF_PAN", r"\b(?:1/2|MEDIO)\s*GODET\b"), ("TUBE", r"\bTUBO\b"),
            ("JAR", r"\bBOTE\b"), ("BOTTLE", r"\bFRASCO\b"),
        ) if re.search(expression, text)}
        if "HALF_PAN" in containers and not volumes:
            axes["presentation"] = {"code": "HALF_PAN", "label": "Medio godet"}
        attr("container_type", containers)

    if kind == "ART_PAPER":
        paper_sizes = set(re.findall(r"\bA[2-5]\b", text))
        attr("paper_size", paper_sizes)
        attr("paper_weight", {int(n) for n in re.findall(r"\b([1-9]\d{1,3})\s*G\b", text)})
        attr("sheet_count", {int(n) for n in re.findall(r"\b([1-9]\d*)\s*(?:H|HOJAS)\b", text)})
        attr("orientation", {code for code, expression in (
            ("PORTRAIT", r"\bVERT(?:ICAL)?\b"), ("LANDSCAPE", r"\bHOR(?:Z|IZONTAL)\b"),
        ) if re.search(expression, text)})
        if re.search(r"\bENC\b|\b\d+\s*%", text):
            result.append(Candidate("REVIEW", {"description": obs["descripcion"]}, "paper-material-binding",
                                    review="Binding abbreviation or percentage needs corroboration"))
    elif kind in {"MEDIUM", "VARNISH", "SOLVENT", "BRUSH_CLEANER"}:
        attr("finish", {code for code, expression in (
            ("MATTE", r"\bMATE\b"), ("SATIN", r"\bSATINAD[OA]\b"), ("GLOSS", r"\bBRILLANTE\b"),
        ) if re.search(expression, text)})
        match = re.match(r"(?:(?:AMSTERDAM|TALENS)\s+)?((?:MEDIO|MEDIUM|BARNIZ|LIMPIADOR|PROTECTOR|DISOLVENTE|RETARDADOR|ACEITE|ESENCIA)\b.*)", text)
        if match:
            function = re.split(r"\b\d+|$", match[1], maxsplit=1)[0].strip()
            if function:
                attr("function", {function})

    if kind in PAINT and not is_set:
        color_text = normalize(row.clacol)
        color_code = re.search(r"\b(\d{3})$", color_text)
        description_code = re.search(r"\b(\d{3})$", text)
        color_name = re.sub(r"\s*\b\d{3}$", "", color_text).strip()
        if not color_name:
            m = re.search(rf"{VOLUME}\s+(.+)$|\bVAN\s*GOGH\s+(.+)$", text)
            if m:
                color_name = re.sub(r"\s*\b\d{3}$", "", m[3] or m[4]).strip()
        conflict = color_code and description_code and color_code[1] != description_code[1]
        if conflict:
            result.append(Candidate("REVIEW", {"clacol": row.clacol, "description": obs["descripcion"]},
                                    "color-code-conflict", review="ERP color codes disagree"))
        else:
            token = color_code or description_code
            families = {COLOR[w] for w in re.findall(r"\b[A-Z]+\b", color_name) if w in COLOR}
            if len(families) == 1:
                result.append(Candidate("COLOR", next(iter(families)), "explicit-color-family"))
            elif len(families) > 1:
                result.append(Candidate("REVIEW", {"families": sorted(families)}, "color-family",
                                        review="Several competing families in ERP name"))
            if token and color_name:
                axes["color"] = {"manufacturer_code": token[1], "label": color_name}

    if series:
        result.append(Candidate("MEMBERSHIP", {
            "range_code": series[0], "range_label": series[1], **axes,
        }, "erp-series-and-axes", review="Shared identity and axes require impact review"))
    return result
