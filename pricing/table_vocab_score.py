#!/usr/bin/env python3
"""Lane 08 — table-vocabulary scoring module, pass 1 (record:
pricing/table-pass1.md).

Prices candidate table shapes per era x class against the register:
for each shape, over the register heads whose bodies are held, the
fire rate on ACTIVE_YE heads (the shape's recall as a position
detector), the fire rate on INACTIVE heads (its false-fire rate),
and its behaviour on EXITED_YE heads (a position shape firing on an
exited class is a distinct error: the shape cannot separate ACTIVE
from EXITED without the anchor rule). Eras are priced separately,
never pooled (SPEC S3): FAS 161 (FY2009-FY2012), offsetting
(FY2013-FY2018), ASU 2017-12 (FY2019+).

Shapes (each class-targeted per SPEC S7 — a shape that cannot name
its class has not done its job):

  loc_table       a fair-value/location table (the FAS 161 location
                  form) carrying a row that names the class with a
                  nonzero amount cell.
  notional_table  a table-form span headed by notional vocabulary
                  carrying a class row with a nonzero cell.
  effects_table   the FAS 161 effects table (either header form, via
                  the AOCI module's locators) carrying a row naming
                  the class.
  offsetting_table a table-form span headed by offsetting vocabulary
                  (gross amounts / amounts offset / net amounts
                  presented / collateral) carrying a class row with
                  a nonzero cell — the offsetting era's seed shape.
  basis_adj       a cumulative-basis-adjustment sentence (the ASU
                  2017-12 fair-value-hedge form) naming the class
                  with a nonzero amount in its window.
  fv_hierarchy    a fair-value-hierarchy span (Level 1/2/3) carrying
                  a class row with a nonzero cell.

Seed vocabulary inherited loose from the scoped acct-cik set:
prefilter_evidence.py (NOTIONAL_TERMS, FAIR_VALUE_TERMS,
STRICT_FV_HIERARCHY_TERMS, BALANCE_SHEET_LOCATIONS) and
table_processor.py's GROSS_HEADERS (gross amount / gross
recognized). defs/table_definitions.py carries no vocabulary — it
is table layout machinery; the scoping correction is recorded in
pricing/table-pass1.md.

Truth: register/knowns.csv current heads (latest resolution per
cik x fiscal_year x risk_class); UNRESOLVED heads are excluded
from pricing and counted. Bodies resolve store-first, then staged
bodies/<accession>.txt, as in the AOCI module; a head whose body
is not held is reported not_held, never skipped silently.

Venue form: staged copies beside the script win over repo paths.
Run venue-side only (caller derivative-user:lane-08).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import aoci_table_score as A  # noqa: E402

REG = HERE.parent / "register" / "knowns.csv"
OUT = HERE / "table-pass1-data.json"

ERAS = {"fas161": range(2009, 2013), "offsetting": range(2013, 2019),
        "asu2017-12": range(2019, 2030)}
CLASSES = A.CLASSES

NOTIONAL_HEAD = re.compile(r"notional", re.I)
OFFSET_HEAD = re.compile(
    r"gross amounts?|amounts offset|net amounts presented|"
    r"offsetting|gross recognized|collateral (received|pledged)", re.I)
HIERARCHY_HEAD = re.compile(r"level [123]\b|fair value hierarchy", re.I)
BASIS_ADJ = re.compile(
    r"cumulative[^.]{0,60}basis adjustment|basis adjustment[^.]{0,60}"
    r"(included|remaining|recognized)", re.I)


def _span_index(lines):
    """Prefix sums over cell lines and label lines, so the AOCI
    module's table-form test over any window is O(1): a span reads
    as a table with >= 8 cell lines and >= 2 label lines."""
    cell, lab = [0], [0]
    for ln in lines:
        c = 1 if A.is_cell_line(ln) else 0
        cell.append(cell[-1] + c)
        lab.append(lab[-1] + (1 if ln.strip() and not c else 0))
    return cell, lab


def _is_span(idx, i, span=160):
    cell, lab = idx
    j = min(i + span, len(cell) - 1)
    return (cell[j] - cell[i]) >= 8 and (lab[j] - lab[i]) >= 2


def _row_hit(rows, cls: str, need_deriv_noun: bool = True):
    """First row naming the class with a nonzero amount cell."""
    for r in rows:
        if len(r["label"]) > 90:
            continue
        cells = [c for c in r["cells"] if not A.BARE_YEAR.match(c)]
        if cls not in A.fv_row_classes(r["label"]):
            continue
        if need_deriv_noun and not re.search(
                r"deriv|swap|forward|future|option|hedge|contract", r["label"], re.I):
            continue
        if any(A.is_nonzero(c) for c in cells):
            return f"{r['label'][:80]} = {cells}"
    return None


class Body:
    """One filing body, processed once for all its classes: the
    span index, the effects-table location, and every span
    segmentation are computed once and shared across shapes and
    classes (the locators and segmentations rescan the body, so
    per-class repetition is pure cost)."""

    def __init__(self, text: str, fy: int):
        self.lines = text.split("\n")
        self.text = text
        self.idx = _span_index(self.lines)
        self.eff = (A.find_effects_table(self.lines, fy)
                    or A.find_effects_table_joined(self.lines, fy))
        self._segs: dict[int, list] = {}
        self._cands: dict[str, list[int]] = {}

    def seg(self, i: int):
        if i not in self._segs:
            self._segs[i] = A.segment_rows(self.lines[i:i + 160])
        return self._segs[i]

    def candidates(self, head_re) -> list[int]:
        """Span starts whose head line matches the shape's
        vocabulary and whose window passes the table-form test.
        Class-independent — computed once per body per shape; the
        per-class work is only the row check over cached
        segmentations."""
        key = head_re.pattern
        if key not in self._cands:
            self._cands[key] = [
                i for i, ln in enumerate(self.lines)
                if head_re.search(ln) and _is_span(self.idx, i)]
        return self._cands[key]


def _span_shape(body: Body, cls: str, head_re):
    for i in body.candidates(head_re):
        hit = _row_hit(body.seg(i), cls)
        if hit:
            return True, f"line {i} :: {hit}"
    return False, ""


def shape_loc_table(body, cls):
    return _span_shape(body, cls, A.FV_CAPTION)


def shape_notional_table(body, cls):
    return _span_shape(body, cls, NOTIONAL_HEAD)


def shape_effects_table(body, cls):
    if body.eff is None:
        return False, ""
    for r in body.eff["rows"]:
        if len(r["label"]) <= 90 and cls in A.row_classes(r["label"]):
            return True, f"line {body.eff['start']} :: {r['label'][:80]}"
    return False, ""


def shape_offsetting_table(body, cls):
    return _span_shape(body, cls, OFFSET_HEAD)


def shape_fv_hierarchy(body, cls):
    return _span_shape(body, cls, HIERARCHY_HEAD)


def shape_basis_adj(body, cls):
    for m in BASIS_ADJ.finditer(body.text):
        window = body.text[max(0, m.start() - 200):m.start() + 400]
        if cls in A.row_classes(window) and any(
                A.is_nonzero(c) for c in A.amounts(window)):
            return True, f"basis-adj :: {window.strip()[:140]}"
    return False, ""


SHAPES = {
    "loc_table": shape_loc_table,
    "notional_table": shape_notional_table,
    "effects_table": shape_effects_table,
    "offsetting_table": shape_offsetting_table,
    "basis_adj": shape_basis_adj,
    "fv_hierarchy": shape_fv_hierarchy,
}


def register_heads() -> list[dict]:
    """Current register heads in the three eras: the latest
    resolution per (cik, fiscal_year, risk_class)."""
    best: dict[tuple, dict] = {}
    for r in csv.DictReader(open(REG)):
        fy = int(r["fiscal_year"])
        if not any(fy in yrs for yrs in ERAS.values()):
            continue
        key = (r["cik"], fy, r["risk_class"])
        cur = best.get(key)
        if cur is None or (r["resolution_date"],) >= (cur["resolution_date"],):
            best[key] = r
    return list(best.values())


def era_of(fy: int) -> str:
    return next(e for e, yrs in ERAS.items() if fy in yrs)


def main() -> int:
    store = A.load_store()
    heads = register_heads()
    texts: dict[str, str | None] = {}
    bodies: dict[str, Body | None] = {}
    tally: dict[tuple, dict[str, int]] = {}
    records, not_held, unresolved = [], 0, 0
    for h in heads:
        state = h["state"]
        if state.startswith("UNRESOLVED"):
            unresolved += 1
            continue
        acc = h["accession"]
        if acc not in texts:
            texts[acc] = A.body_for(acc, store)
        text = texts[acc]
        if text is None:
            not_held += 1
            continue
        fy, cls = int(h["fiscal_year"]), h["risk_class"]
        if acc not in bodies:
            bodies[acc] = Body(text, fy)
        body = bodies[acc]
        era = era_of(fy)
        rec = {"cik": h["cik"], "fiscal_year": fy, "class": cls,
               "era": era, "state": state, "fires": {}}
        for name, fn in SHAPES.items():
            fires, loc = fn(body, cls)
            rec["fires"][name] = fires
            if fires:
                rec.setdefault("locators", {})[name] = loc
            t = tally.setdefault((era, cls, name), {
                "ACTIVE_YE": [0, 0], "INACTIVE": [0, 0], "EXITED_YE": [0, 0]})
            if state in t:
                t[state][1] += 1
                if fires:
                    t[state][0] += 1
        records.append(rec)
    out = {"tally": {f"{e}|{c}|{s}": v for (e, c, s), v in sorted(tally.items())},
           "population": {"heads_in_eras": len(heads), "scored": len(records),
                          "not_held": not_held, "unresolved_excluded": unresolved},
           "records": records}
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps(out["population"], indent=1))
    for (era, cls, name), t in sorted(tally.items()):
        a, i, x = t["ACTIVE_YE"], t["INACTIVE"], t["EXITED_YE"]
        print(f"{era:11s} {cls} {name:17s} ACTIVE {a[0]}/{a[1]}  "
              f"INACTIVE-fire {i[0]}/{i[1]}  EXITED-fire {x[0]}/{x[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
