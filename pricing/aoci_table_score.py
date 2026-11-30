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

Iteration 2 (the first fire's routed defects, priced in the joint
report): a located block must pass a table-form test — a span of
amount-cell lines and label lines at table density — before any leg
reads from it, so policy prose carrying a caption's vocabulary no
longer reads as a table. A1/A2 read from the FAS 161 effects table:
its header run gives the measure groups in order (recognized in OCI /
reclassified / recognized in income) and the years per group; a row
names its class by its own label (a bare "swaps" row defaults to ir
only when no other class's marker stands on the label), and a class
row standing with zero/dashed cells reads false, not null — null is
reserved for no carrying block located at all. Where no effects table
stands, comprehensive-income component rows (Layout C) carry the legs
for a single-class hedge programme. A3 reads fair-value/location
blocks under the same form test, with a prose-position override where
no such table stands but the note prose states an outstanding
position at the anchor with a fair value. A4 searches the whole body
for a runoff sentence stating an end (an ended/ending/through/until
date), not the next-twelve-months estimate.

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
    # Intuit FY2009 (restock round 3 deposit; recorded at lane 13's
    # entry as the joint pass's boundary specimen): the pure residue
    # signature on a case closed two years before the anchor — swaps
    # settled March 2007, the AOCI derivative column's only FY2009
    # movement $42K of amortisation, zero recognition, no current
    # table row; the register read is INACTIVE. The signature fires
    # here by its letters; the specimen prices the anchor window as
    # the discriminator the signature itself does not carry.
    {"cik": "896878", "fiscal_year": 2009, "accession": "0000950123-09-043307", "class": "ir", "role": "panel_boundary"},
]

# Class vocabulary for row labels in AOCI / effects blocks.
LABEL = {
    "ir": re.compile(r"interest[- ]rate|swap", re.I),
    "fx": re.compile(r"foreign (currency|exchange)|currency| cross[- ]currency|\bfx\b", re.I),
    "cp": re.compile(r"commodit|natural gas|energy|fuel|power|electric", re.I),
    "cr": re.compile(r"credit", re.I),
    "eq": re.compile(r"equity|own share|stock", re.I),
}
# Class vocabulary for rows in fair-value / location blocks.
FV_LABEL = {
    "ir": re.compile(r"interest[- ]rate|swap", re.I),
    "fx": re.compile(r"foreign (currency|exchange)|currency|forward|swap|\bfx\b", re.I),
    "cp": re.compile(r"commodit|natural gas|energy|forward|future|option", re.I),
    "cr": re.compile(r"credit", re.I),
    "eq": re.compile(r"equity|warrant|option|forward", re.I),
}

AMOUNT = re.compile(r"\(?-?\$?\s?\d[\d,]*\.?\d*\)?-?|—|–(?=\s|$)")
YEAR = re.compile(r"\b(19|20)\d{2}\b")
BARE_YEAR = re.compile(r"^\(?\$?\s?(19|20)\d{2}\)?\.?$")
CELL_LINE = re.compile(r"^[\s$\d,.\(\)—–-]*$")
FV_CAPTION = re.compile(
    r"fair value.*(derivative|asset|liabilit)|derivative.*(fair value|location)|"
    r"location.*fair value|offsetting|gross amounts", re.I)
EFFECTS_LEAD = re.compile(
    r"effect of derivative|summariz\w* the effect|gain \(loss\) on derivative|"
    r"derivatives designated as|effect of .* hedging", re.I)
HEADER_RECOG = re.compile(r"recogniz\w* in (oci|aoci|other comprehensive)", re.I)
HEADER_RECLASS = re.compile(r"reclassif", re.I)
HEADER_INCOME = re.compile(
    r"recogniz\w* in income|ineffective portion|excluded from effectiveness", re.I)
MONTHS = (r"january|february|march|april|may|june|july|august|september|"
          r"october|november|december")
RUNOFF = re.compile(
    r"(reclassif\w*|amorti[sz]\w*).{0,200}?"
    r"(ended|ending|through|until|expir\w+).{0,60}?"
    r"((?:" + MONTHS + r")\s+\d{1,2},?\s+\d{4}|(?:" + MONTHS + r")\s+\d{4})",
    re.I)
CP_NOUNS = re.compile(
    r"corn|soybean|wheat|copper|aluminum|crude|gasoline|heating oil", re.I)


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


def is_cell_line(line: str) -> bool:
    """A linearized table-cell line: only amount characters, carrying
    at least one digit or dash. Prose lines fail by their letters."""
    s = line.strip()
    return bool(s) and bool(CELL_LINE.match(s)) and bool(re.search(r"[\d—–-]", s))


def is_table_span(lines: list[str]) -> bool:
    """Table-form test: a span reads as a table when it carries at
    least eight cell lines and at least two label lines. Policy prose
    fails — its amounts ride inside sentences, not on cell lines."""
    cells = sum(1 for ln in lines if is_cell_line(ln))
    labels = sum(1 for ln in lines if ln.strip() and not is_cell_line(ln))
    return cells >= 8 and labels >= 2


def row_cells(raw_lines: list[str]) -> list[str]:
    """Cells from a row's raw cell lines: a bare '$' or '(' prefixes
    the next cell, a bare ')' closes the previous one."""
    out: list[str] = []
    pending = ""
    for ln in raw_lines:
        s = ln.strip()
        if s in ("$", "("):
            pending += s
        elif s == ")":
            if out:
                out[-1] += ")"
        elif s:
            out.append(pending + s)
            pending = ""
    return out


def segment_rows(lines: list[str], has_classification: bool = False) -> list[dict]:
    """Segment a table span into rows: a label line plus the cell
    lines that follow it, ending at the next label line. Bare '$' /
    '(' / ')' lines are cell fragments, not labels. In a table whose
    header names a classification column, the one short text line met
    after a row's first cell group is that row's classification
    entry; any other text line starts the next row."""
    out, cur = [], None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if is_cell_line(ln) or s in ("$", "(", ")"):
            if cur is not None:
                cur["raw"].append(s)
        else:
            if (has_classification and cur is not None and cur["raw"]
                    and not cur["texts"]):
                cur["texts"].append(s)
            else:
                if cur:
                    out.append(cur)
                cur = {"label": s[:120], "raw": [], "texts": []}
    if cur:
        out.append(cur)
    for r in out:
        r["cells"] = row_cells(r.pop("raw"))
    return out


def row_classes(label: str) -> set[str]:
    """Classes a row label names. A commodity noun or another class's
    marker defeats ir's bare 'swap'; a bare 'swaps' label with no
    other class's marker defaults to ir."""
    hits = {c for c in CLASSES if LABEL[c].search(label)}
    if CP_NOUNS.search(label):
        hits.add("cp")
    if "ir" in hits and len(hits) > 1 and not re.search(r"interest[- ]rate", label, re.I):
        hits.discard("ir")
    return hits


def fv_row_classes(label: str) -> set[str]:
    """Classes a fair-value/location row names. The FV vocabulary's
    generic nouns (forward / future / option) yield to any specific
    class marker standing on the same label — an 'FX forward
    contracts' row is fx, not cp or eq."""
    specific = row_classes(label)
    if specific:
        return specific
    return {c for c in CLASSES if FV_LABEL[c].search(label)}


def find_effects_table(lines: list[str], fy: int) -> dict | None:
    """Locate the FAS 161 effects table: an effects lead-in line, or a
    header run carrying both a recognized-in-OCI phrase and a
    reclassification phrase within forty lines. The span must pass
    the table-form test. Returns the header's measure groups in
    order, the years per group, and the segmented rows."""
    anchors = []
    for i, ln in enumerate(lines):
        if EFFECTS_LEAD.search(ln):
            anchors.append(i)
    for i in range(len(lines)):
        if HEADER_RECOG.search(lines[i]):
            for j in range(i, min(i + 40, len(lines))):
                if HEADER_RECLASS.search(lines[j]):
                    anchors.append(i)
                    break
    candidates = []
    for start in anchors:
        span = lines[start:start + 400]
        if not is_table_span(span):
            continue
        # Header run: lines up to the first label line that follows
        # the year-token lines and is not itself a header phrase.
        groups: list[str] = []
        years: list[int] = []
        h = 0
        seen_year = False
        while h < len(span):
            ln = span[h]
            s = ln.strip()
            if HEADER_RECOG.search(ln) and "recognized" not in groups:
                groups.append("recognized")
            elif HEADER_RECLASS.search(ln) and "reclassified" not in groups:
                groups.append("reclassified")
            elif HEADER_INCOME.search(ln) and "income" not in groups:
                groups.append("income")
            ys = [int(m.group(0)) for m in YEAR.finditer(ln)]
            if ys and not re.search(r"[A-Za-z]", ln):
                # A pure year-token line of the header run (the
                # linearized form puts each column year on its own
                # line, where it also reads as a cell line).
                years.extend(ys)
                seen_year = True
            elif (seen_year and s and s not in ("$", "(", ")")
                    and not is_cell_line(ln) and not (
                        HEADER_RECOG.search(ln) or HEADER_RECLASS.search(ln)
                        or HEADER_INCOME.search(ln))):
                break
            h += 1
        if "recognized" not in groups or "reclassified" not in groups:
            continue
        # Years per group: the year sequence's first repetition cycle.
        n = len(years)
        for k in range(1, len(years)):
            if years[k] == years[0]:
                n = k
                break
        if n == len(years) and years:
            n = max(1, len(years) // max(1, len(groups)))
        # The table ends at its first long prose line after the
        # header — a following table (the income-effects table rides
        # after prose) is not this table's rows.
        body = span[h:]
        for k, ln in enumerate(body):
            if len(ln) > 220:
                body = body[:k]
                break
        candidates.append({"start": start, "groups": groups, "n_years": n,
                           "years": years[:n],
                           "rows": segment_effects_rows(body)})
    if not candidates:
        return None
    # R-A1 preference: the carrying table's first header year is the
    # anchor fiscal year. A pension/AOCI-changes table can carry the
    # same group vocabulary; the year run discriminates.
    for c in candidates:
        if c["years"] and c["years"][0] == fy:
            return c
    for c in candidates:
        if c["years"]:
            return c
    return candidates[0]


def segment_effects_rows(lines: list[str]) -> list[dict]:
    """Segment an effects table: a row begins at a label naming a
    class (or a Total line); any other text line met inside a row is
    a classification entry marking a segment boundary — an
    instrument's reclassification can ride in several classified
    segments (interest expense; loss on extinguishment) under one
    instrument row."""
    out, cur = [], None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if is_cell_line(ln) or s in ("$", "(", ")"):
            if cur is not None:
                cur["raw_segments"][-1].append(s)
        elif row_classes(s) or re.match(r"total\b", s, re.I):
            if cur:
                out.append(cur)
            cur = {"label": s[:120], "raw_segments": [[]], "texts": []}
        elif cur is not None:
            cur["texts"].append(s)
            cur["raw_segments"].append([])
    if cur:
        out.append(cur)
    for r in out:
        segs = [row_cells(seg) for seg in r.pop("raw_segments")]
        r["segments"] = [s for s in segs if s]
        r["cells"] = [c for seg in r["segments"] for c in seg]
    return out


def split_groups(row: dict, n: int) -> list[list[str]]:
    """Split a row's cells into measure segments: the segmentation's
    own segments when classification boundaries were recorded,
    otherwise chunk by the years per group."""
    if row.get("segments") and len(row["segments"]) > 1:
        return row["segments"]
    cells = row["cells"]
    if n and len(cells) > n:
        return [cells[i:i + n] for i in range(0, len(cells), n)]
    return [cells]


CI_RECOG = re.compile(
    r"(unrealized|gain \(loss\) recognized)[^.]{0,60}cash flow hedge", re.I)
CI_RECLASS = re.compile(
    r"\b(realized|reclassif\w*)[^.]{0,60}cash flow hedge", re.I)
HEDGE_CLASS = {
    "ir": re.compile(r"interest[- ]rate[^.]{0,80}cash flow hedge|cash flow hedge[^.]{0,80}interest[- ]rate", re.I),
    "fx": re.compile(r"foreign (currency|exchange)[^.]{0,80}cash flow hedge|cash flow hedge[^.]{0,80}foreign (currency|exchange)", re.I),
    "cp": re.compile(r"commodit[^.]{0,80}cash flow hedge|cash flow hedge[^.]{0,80}commodit", re.I),
    "cr": re.compile(r"credit[^.]{0,80}cash flow hedge|cash flow hedge[^.]{0,80}credit", re.I),
    "eq": re.compile(r"equity[^.]{0,80}cash flow hedge|cash flow hedge[^.]{0,80}equity", re.I),
}


def score_class(lines: list[str], cls: str, fy: int) -> dict:
    loc = {}
    a1 = a2 = a3 = None
    a4 = None
    text = "\n".join(lines)

    # A1 / A2 — the effects table first (Layout E).
    eff = find_effects_table(lines, fy)
    if eff is not None:
        loc["table"] = f"effects table at line {eff['start']}; groups {eff['groups']}; years {eff['years']}"
        if eff["years"] and eff["years"][0] != fy:
            loc["R-A1"] = f"header first year {eff['years'][0]} != anchor {fy}"
        # Class-level aggregation over the table's rows naming the
        # class: A1 holds when any of the class's rows reclassifies a
        # nonzero current-period amount; A2 holds when every one of
        # the class's rows recognizes zero in the current period.
        found = False
        reclass_cells, recog_cells = [], []
        for r in eff["rows"]:
            if len(r["label"]) > 90:
                continue
            if cls not in row_classes(r["label"]):
                continue
            found = True
            parts = split_groups(r, eff["n_years"])
            # Segment-to-group mapping: one-to-one when the counts
            # agree; extra segments past the first are further
            # classified segments of the second group (the
            # reclassification riding in several income-statement
            # lines under one instrument row).
            for si, seg in enumerate(parts):
                if not seg:
                    continue
                if len(parts) <= len(eff["groups"]):
                    gname = eff["groups"][si]
                else:
                    gname = eff["groups"][0] if si == 0 else eff["groups"][1]
                if gname == "reclassified":
                    reclass_cells.append((r["label"], seg[0]))
                elif gname == "recognized":
                    recog_cells.append((r["label"], seg[0]))
        yr = eff["years"][0] if eff["years"] else fy
        if reclass_cells:
            nz = [x for x in reclass_cells if is_nonzero(x[1])]
            a1 = bool(nz)
            lab, cell = (nz[0] if nz else reclass_cells[0])
            loc["A1" if a1 else "A1_zero"] = f"{lab} :: reclassified[{yr}] = {cell}"
        if recog_cells:
            nz = [x for x in recog_cells if is_nonzero(x[1])]
            a2 = not nz
            lab, cell = (nz[0] if nz else recog_cells[0])
            loc["A2" if a2 else "A2_fail"] = f"{lab} :: recognized[{yr}] = {cell}"
        if not found:
            # The table stands; no row names the class. A1's truth
            # condition fails (false, not unreadable); no recognition
            # row stands for the class (A2's absence clause).
            a1 = False
            loc["A1_zero"] = "no row naming the class in the effects table"
            a2 = True
            loc["A2"] = "no recognition row stands for the class in the effects table"

    # A1 / A2 — comprehensive-income rows (Layout C), only where no
    # effects table stands and the filing's cash-flow-hedge programme
    # is single-class for this class.
    if a1 is None and eff is None:
        hedge_classes = {c for c in CLASSES if HEDGE_CLASS[c].search(text)}
        if hedge_classes == {cls}:
            for ln in lines:
                cells = [c for c in amounts(ln) if not BARE_YEAR.match(c)]
                if not cells:
                    continue
                if a1 is None and CI_RECLASS.search(ln):
                    a1 = is_nonzero(cells[0])
                    loc["A1" if a1 else "A1_zero"] = f"CI row :: {ln.strip()[:100]} = {cells[0]}"
                if a2 is None and CI_RECOG.search(ln):
                    a2 = is_zero(cells[0])
                    loc["A2" if a2 else "A2_fail"] = f"CI row :: {ln.strip()[:100]} = {cells[0]}"
    if a1 and a2 is None:
        a2 = True  # no recognition row stands where A1's row stands
        loc["A2"] = "no recognition row in the carrying block"

    # A3 — fair-value / location blocks under the table-form test.
    # Row labels are short; a long label is a prose sentence the
    # segmentation swept in, never a table row.
    fv_spans = []
    for i, ln in enumerate(lines):
        if FV_CAPTION.search(ln) and is_table_span(lines[i:i + 160]):
            fv_spans.append((i, segment_rows(lines[i:i + 160])))
    if fv_spans:
        seen = False
        for start, rws in fv_spans:
            for r in rws:
                if len(r["label"]) > 90:
                    continue
                cells = [c for c in r["cells"] if not BARE_YEAR.match(c)]
                if cls in fv_row_classes(r["label"]) and re.search(
                        r"deriv|swap|forward|future|option|hedge", r["label"], re.I):
                    seen = True
                    if any(is_nonzero(c) for c in cells):
                        a3 = False
                        loc["A3_fail"] = f"line {start} :: {r['label']} = {cells}"
                    elif a3 is None:
                        a3 = True
                        loc["A3"] = f"line {start} :: {r['label']} all zero/dashed"
        if not seen:
            a3 = True
            loc["A3"] = "no row naming the class in any fair-value/location block"
    else:
        a3 = True
        loc["A3"] = "no fair-value/location table in the filing"
    if a3:
        # Prose-position override: the table read says no position,
        # but the note prose states an outstanding position for the
        # class at the anchor with a fair value nearby — the
        # signature's intent is the position, not the table. The
        # class must be named by the outstanding sentence itself
        # (row_classes on that sentence); a class named only later
        # in the window does not attribute the position.
        for m in re.finditer(r"outstanding", text, re.I):
            window = text[m.start():m.start() + 700]
            sentence = window.split(".")[0]
            if (cls in row_classes(sentence)
                    and re.search(r"swap|forward|future|option|derivative|contract", sentence, re.I)
                    and "fair value" in window.lower()):
                a3 = False
                loc["A3_fail"] = f"prose position :: {window[:140].strip()}"
                break

    # A4 — a runoff sentence stating an end: one prose line carrying
    # a reclassification/amortisation verb, a hedge or AOCI context,
    # an end form, and a date. The next-twelve-months estimate states
    # no end and does not match; a "year ended <date>" period
    # reference is not an end date.
    for ln in lines:
        m = RUNOFF.search(ln)
        if (m and re.search(r"hedge|other comprehensive|aoci", ln, re.I)
                and not re.search(r"years?\s*$", ln[:m.start(2)], re.I)):
            a4 = ln.strip()[:200]
            loc["A4"] = a4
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
