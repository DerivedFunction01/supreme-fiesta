#!/usr/bin/env python3
"""Lane 08 — table-side scoring module for the AOCI mechanical signature
(joint pass, lanes 08 / 09 / 10; record: pricing/aoci-signature.md).

Sibling fire to lane 10's term-pass-2 on the identical substrate and job
form: same bodies store (regbodies.sqlite, SHA-verified in run.sh by
the firing seat), same staged-copies form, same era bands, no 10-Q leg.
This module is the SECOND module of the joint fire: it scores the
table side (A1-A4) per (filing, class) over the linearized body
(SPEC SS2, captions kept per R-S2) and writes one leg record per
(filing, class); lane 10's termination-side statement consumes the
records for the signature verdict per specimen x class.

Extraction form (of record in pricing/aoci-signature.md): blocks are
located by caption/header vocabulary in the linearized text; within a
block a row is a label line plus its amount cells in linearized order,
ending at the next label; the current-period column is the first
amount cell, verified against the block header run's year tokens
(R-A1: the first amount column must carry the anchor fiscal year).

  A1  a reclassification-out-of-AOCI row naming the class's
      instrument/hedge with a nonzero amount in the current-period
      column
  A2  zero current-period OCI recognition for that class's hedges:
      the recognition row's first amount cell is zero/dashed, or no
      recognition row stands where A1's row stands
  A3  no position for that instrument in the filing's current-period
      fair-value/location table (row absent, or zero/dashed across
      all its amount cells), or no such table at all
  A4  (tail marker, optional) a stated runoff/amortisation end in the
      AOCI block or its surrounding note text; the matched string, or
      null

Leg record: {cik, fiscal_year, accession, class, A1, A2, A3, A4,
evidence_locators} — A1/A2/A3 booleans (null where the carrying block
is absent and the leg is unreadable rather than satisfied),
evidence_locators naming the block caption and row labels read.

Population: the named specimen set (SPECIMENS) plus the enlarged
panel rows (PANEL) as lane 13's assembly lands them — each row is an
accession + class pair named in pricing/aoci-signature.md. Bodies
resolve from the store by accession first, then from a staged
bodies/<accession>.txt beside the script (the enlarged panel's form
until its bodies join the store); a row whose body is not held is
reported not_held, never skipped silently.

Venue form: staged copies beside the script win over repo paths.
Run venue-side only (caller derivative-user:lane-08).
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

from nonuse_zero_probe import to_text

HERE = Path(__file__).resolve().parent
DB = HERE / "regbodies.sqlite" if (HERE / "regbodies.sqlite").exists() else HERE.parent / "scratch" / "regbodies.sqlite"
BODIES = HERE / "bodies"
OUT = HERE / "aoci-table-legs.json"

CLASSES = ["ir", "fx", "cp", "cr", "eq"]

# The named specimen set of record (pricing/aoci-signature.md).
SPECIMENS = [
    # residue positive and live-AOCI negative in one body
    {"cik": "916540", "fiscal_year": 2012, "accession": "0000916540-13-000006", "class": "ir", "role": "residue_positive"},
    {"cik": "916540", "fiscal_year": 2012, "accession": "0000916540-13-000006", "class": "cp", "role": "live_negative"},
]

# Enlarged-panel AOCI rows (accession + class), added as lane 13's
# assembly lands them and named in pricing/aoci-signature.md.
# First rows: lane 08's first-fill tranche deposits, 2026-11-29.
PANEL = [
    # SPX FY2011: hedging-effects table, all-zero 2011 swap row —
    # prior-year closure leaving zero recognition AND zero
    # reclassification (negative instance, distinct form)
    {"cik": "88205", "fiscal_year": 2011, "accession": "0001047469-12-007217", "class": "ir", "role": "panel_negative"},
    {"cik": "88205", "fiscal_year": 2011, "accession": "0001047469-12-007217", "class": "fx", "role": "panel_live"},
    {"cik": "88205", "fiscal_year": 2011, "accession": "0001047469-12-007217", "class": "cp", "role": "panel_live"},
    # EXLService FY2012: live cash-flow-hedge AOCI, FAS 161 tables
    {"cik": "1297989", "fiscal_year": 2012, "accession": "0001193125-13-096263", "class": "fx", "role": "panel_live"},
    # Home Depot FY2013: live CCIRS cash-flow-hedge AOCI only
    {"cik": "354950", "fiscal_year": 2013, "accession": "0000354950-14-000008", "class": "fx", "role": "panel_live"},
    # Arbor Realty FY2011 (restock round 1 deposit, lane 13 entry
    # accepted as a joint-pass specimen candidate): MIXED AOCI in one
    # class balance — live swap book ($(45.9)M FV, ~$15.8M expected
    # reclassification) carrying a terminated-swap residue component
    # (deferred losses $(3.7)M, gains $0.8M, ~$0.7M/yr runoff); the
    # A1/A2 extraction's hardest case — live recognition and residue
    # reclassification in the same class rows.
    {"cik": "1253986", "fiscal_year": 2011, "accession": "0001047469-12-002036", "class": "ir", "role": "panel_mixed"},
    # Santander Holdings USA FY2010 (re-issued-shell re-read, lane 13
    # entry recorded as the mixed form's fourth specimen and the
    # strongest stated): live designated book ($289.2M OCI recognition
    # in 2010, $246.7M reclassified) carrying a terminated-hedge tail
    # ($19.3M deferred net after-tax losses on terminated cash-flow
    # instruments in AOCI; $34.3M on terminated fair-value instruments
    # in other liabilities).
    {"cik": "811830", "fiscal_year": 2010, "accession": "0000950123-11-024133", "class": "ir", "role": "panel_mixed"},
]

# Class vocabulary for row labels in AOCI / effects blocks.
LABEL = {
    "ir": re.compile(r"interest[- ]rate|swap", re.I),
    "fx": re.compile(r"foreign (currency|exchange)|currency| cross[- ]currency", re.I),
    "cp": re.compile(r"commodit|natural gas|energy|fuel|power|electric", re.I),
    "cr": re.compile(r"credit", re.I),
    "eq": re.compile(r"equity|own share|stock", re.I),
}
# Class vocabulary for rows in fair-value / location blocks.
FV_LABEL = {
    "ir": re.compile(r"interest[- ]rate|swap", re.I),
    "fx": re.compile(r"foreign (currency|exchange)|currency|forward|swap", re.I),
    "cp": re.compile(r"commodit|natural gas|energy|forward|future|option", re.I),
    "cr": re.compile(r"credit", re.I),
    "eq": re.compile(r"equity|warrant|option|forward", re.I),
}

AOCI_CAPTION = re.compile(
    r"accumulated other comprehensive|other comprehensive (income|loss)|"
    r"reclassification|amounts reclassified|changes in accumulated", re.I)
RECLASS_ROW = re.compile(r"reclassif", re.I)
RECOG_ROW = re.compile(
    r"recogniz|recogni[sz]ed in (other comprehensive|oci)|unrealized|"
    r"effective portion|gain \(loss\) recognized", re.I)
FV_CAPTION = re.compile(
    r"fair value.*(derivative|asset|liabilit)|derivative.*(fair value|location)|"
    r"location.*fair value|offsetting|gross amounts", re.I)
AMOUNT = re.compile(r"\(?-?\$?\s?\d[\d,]*\.?\d*\)?-?|—|–(?=\s|$)")
YEAR = re.compile(r"\b(19|20)\d{2}\b")
RUNOFF = re.compile(
    r"(reclassif\w*|amorti[sz]\w*|recogniz\w*)[^.]{0,120}?"
    r"(through|until|ending|over the|by)\s+"
    r"((january|february|march|april|may|june|july|august|september|"
    r"october|november|december)\s+\d{4}|\d{4}|the (original|remaining) [^.]{0,40}term)",
    re.I)


def amounts(line: str) -> list[str]:
    """Amount cells of a linearized row line, in reading order."""
    return [m.group(0).strip() for m in AMOUNT.finditer(line)]


def is_zero(cell: str) -> bool:
    if cell in ("—", "–", "-", ""):
        return True
    v = cell.replace("$", "").replace(",", "").replace("(", "").replace(")", "").strip()
    try:
        return float(v) == 0.0
    except ValueError:
        return True


def is_nonzero(cell: str) -> bool:
    return bool(cell) and not is_zero(cell)


def blocks(lines: list[str], caption: re.Pattern, span: int = 60) -> list[dict]:
    """Caption-located blocks: header years + row lines."""
    out = []
    for i, ln in enumerate(lines):
        if caption.search(ln):
            chunk = lines[i:i + span]
            header_years = []
            for m in YEAR.finditer(" ".join(chunk[:8])):
                header_years.append(int(m.group(0)))
            out.append({"start": i, "caption": ln.strip()[:120],
                        "header_years": header_years, "lines": chunk})
    return out


def rows(block: dict) -> list[dict]:
    """Rows of a block: a label line plus amount cells in linearized
    order, ending at the next label line. Amounts trailing a label on
    following amount-only lines join that label's row."""
    out, cur = [], None
    for ln in block["lines"]:
        cells = amounts(ln)
        text_part = AMOUNT.sub("", ln).strip(" .\t")
        if text_part:
            if cur:
                out.append(cur)
            cur = {"label": text_part[:120], "cells": cells}
        elif cells and cur is not None:
            cur["cells"].extend(cells)
    if cur:
        out.append(cur)
    return out


def score_class(lines: list[str], cls: str, fy: int) -> dict:
    loc = {}
    aoci_blocks = blocks(lines, AOCI_CAPTION)
    fv_blocks = blocks(lines, FV_CAPTION)
    a1 = a2 = a3 = None
    a4 = None

    # A1 / A2 over AOCI and hedging-effects blocks.
    for b in aoci_blocks:
        header_ok = (not b["header_years"]) or (b["header_years"][0] == fy)
        for r in rows(b):
            if not LABEL[cls].search(r["label"]) and not re.search(
                    r"cash flow hedge|derivative", r["label"], re.I):
                continue
            first = r["cells"][0] if r["cells"] else None
            if RECLASS_ROW.search(r["label"]) or (
                    RECLASS_ROW.search(b["caption"]) and first is not None):
                if first is not None and header_ok:
                    a1 = is_nonzero(first)
                    if a1:
                        loc["A1"] = f"{b['caption']} :: {r['label']} = {first}"
            if RECOG_ROW.search(r["label"]):
                if first is not None and header_ok:
                    a2 = is_zero(first)
                    if a2 is False:
                        loc["A2_fail"] = f"{b['caption']} :: {r['label']} = {first}"
                    else:
                        loc["A2"] = f"{b['caption']} :: {r['label']} = {first}"
    if a1 and a2 is None:
        a2 = True  # no recognition row stands where A1's row stands
        loc["A2"] = "no recognition row in the carrying block"

    # A3 over fair-value / location blocks.
    if not fv_blocks:
        a3 = True
        loc["A3"] = "no fair-value/location block in the filing"
    else:
        seen = False
        for b in fv_blocks:
            for r in rows(b):
                if FV_LABEL[cls].search(r["label"]) and re.search(
                        r"deriv|swap|forward|future|option|hedge", r["label"], re.I):
                    seen = True
                    if any(is_nonzero(c) for c in r["cells"]):
                        a3 = False
                        loc["A3_fail"] = f"{b['caption']} :: {r['label']} = {r['cells']}"
                    elif a3 is None:
                        a3 = True
                        loc["A3"] = f"{b['caption']} :: {r['label']} all zero/dashed"
        if not seen:
            a3 = True
            loc["A3"] = "no row naming the class in any fair-value/location block"

    # A4 over the AOCI blocks' text plus a window around them.
    for b in aoci_blocks:
        m = RUNOFF.search(" ".join(b["lines"]))
        if m:
            a4 = m.group(0)[:160]
            loc["A4"] = f"{b['caption']} :: {a4}"
            break

    return {"A1": a1, "A2": a2, "A3": a3, "A4": a4, "evidence_locators": loc}


def load_store() -> dict[str, bytes]:
    """Accession -> raw body bytes, in term_pass2.py's store form:
    cases(accession, cik, fiscal_year, report_date, body_sha256) over
    body_blobs(body_sha256, compressed_body), zstd per row."""
    if not DB.exists():
        return {}
    import zstandard
    db = sqlite3.connect(DB)
    blobs = {sha: zstandard.ZstdDecompressor().decompress(
        c, max_output_size=64 * 1024 * 1024)
        for sha, c in db.execute("select body_sha256, compressed_body from body_blobs")}
    return {acc: blobs[sha] for acc, _c, _f, _rd, sha in
            db.execute("select accession, cik, fiscal_year, report_date, body_sha256 from cases")
            if sha in blobs}


def body_for(accession: str, store: dict[str, bytes]) -> str | None:
    if accession in store:
        return to_text(store[accession])
    staged = BODIES / f"{accession}.txt"
    if staged.exists():
        return staged.read_text(errors="replace")
    return None


def main() -> int:
    store = load_store()
    targets = SPECIMENS + PANEL
    records, not_held = [], []
    by_key: dict[tuple, str | None] = {}
    for t in targets:
        key = (t["accession"],)
        if key not in by_key:
            by_key[key] = body_for(t["accession"], store)
        text = by_key[key]
        if text is None:
            not_held.append(t)
            continue
        lines = text.split("\n")
        rec = {"cik": t["cik"], "fiscal_year": t["fiscal_year"],
               "accession": t["accession"], "class": t["class"],
               "role": t["role"]}
        rec.update(score_class(lines, t["class"], t["fiscal_year"]))
        rec["signature"] = (
            bool(rec["A1"]) and bool(rec["A2"]) and bool(rec["A3"]))
        records.append(rec)
    out = {"records": records,
           "not_held": not_held,
           "population": {"targets": len(targets), "scored": len(records)}}
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps(out["population"], indent=1))
    for r in records:
        print(r["cik"], r["fiscal_year"], r["class"], r["role"],
              "A1", r["A1"], "A2", r["A2"], "A3", r["A3"],
              "A4", bool(r["A4"]), "sig", r["signature"])
    for t in not_held:
        print("NOT_HELD", t["cik"], t["fiscal_year"], t["class"], t["accession"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
