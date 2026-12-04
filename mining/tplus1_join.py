#!/usr/bin/env python3
"""Longitudinal t+1 collapse join — v3 (lane 03's half of the
joint price with lane 10, via lane 13). V3 is the cured table
lane 10 fired (2026-11-29): t+1 resolution from the FILING
POPULATION (SEC submissions per cik: a t+1 10-K-family report
resolving to an accession), not from the register's gold sample;
availability is the filing-population fact (filed_and_in_matrix
/ filed_not_in_matrix — a coverage cell, not a collapse /
not_filed), with the register-resolved fields of v2 carried
alongside. The pre133 held-body sub-table stands separate on the
output's face: body-side class support from leaf firings over
held bodies, never mixed with the shard matrix inside one price.

Population: the flag list as an input — the 76 (cik, fiscal_year,
class) cells of pricing/term-pass2-s1closure-cells.json (S1 AND
closure at year t, body-text reads inside the year-t 10-K by
pricing/term_pass2.py; the flag is not computable from register
fields and is not the t row's register state). The join keys on
that enumerated list.

Per cell the join emits the raw pair lane 10's pricing consumes:
support (distinct leaves of the class firing) and mass (raw
shard lines for the class's leaves) at t and t+1, the cosine
between the two years' per-leaf count vectors within the class,
both years' register states, the dedesignated flag at t, the era
of t, t+1 availability as its own field (register_and_shard /
register_only / neither — a coverage fact kept separate from
collapse), and the t+1 fiscal-year distance (the next register
row's distance for the cik when no exact t+1 row exists; a
collapse measured across a missing year is a different object,
so collapse prices only at distance 1 with the t+1 accession in
the shards). Collapse forms as commissioned: collapse_zero
(support_t > 0 and support_t1 = 0) and collapse_fraction
(support_t1 <= 25% of support_t, floor support_t >= 4).

The matrix of record is the EFTS harvest hit shards: (adsh,
leaf) lines, one matrix across all eras. t+1 accession resolves
from the register (modal accession over the cik's FY t+1 rows).

    tplus1_join.py --cells CELLS --knowns K --hits-glob G
                   --out-json O [--db-pre DB --leaves-py L]

Venue only (the shards are venue-resident; submissions fetches
ride the venue's egress).
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

UA = {"User-Agent": "lane-03 mining research contact@example.com",
      "Accept-Encoding": "gzip"}


def fetch_json(url):
    import gzip
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return json.loads(raw)


def resolve_t1_submissions(cik, fy):
    """The cik's FY t+1 10-K-family accession from the SEC
    submissions population: filings whose reportDate falls in
    fy+1, form in the 10-K family; earliest-filed original
    preferred over amendments. Returns (accession, form,
    report_date) or None."""
    base = f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"
    try:
        data = fetch_json(base)
    except Exception:  # noqa: BLE001
        return None
    blocks = [data.get("filings", {}).get("recent", {})]
    want = str(fy + 1)
    found = []

    def scan(block):
        n = len(block.get("accessionNumber", []))
        for i in range(n):
            form = block["form"][i]
            if not form.startswith("10-K"):
                continue
            rd = block.get("reportDate", [""] * n)[i]
            if rd[:4] != want:
                continue
            found.append((block.get("filingDate", [""] * n)[i],
                          "/A" in form,
                          block["accessionNumber"][i], form, rd))

    scan(blocks[0])
    if not found:
        for extra in data.get("filings", {}).get("files", [])[:6]:
            try:
                scan(fetch_json(
                    "https://data.sec.gov/submissions/"
                    + extra["name"]))
            except Exception:  # noqa: BLE001
                continue
            if found:
                break
    if not found:
        return None
    found.sort(key=lambda t: (t[1], t[0]))
    _, _, acc, form, rd = found[0]
    return acc, form, rd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--hits-glob", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--db-pre")
    ap.add_argument("--leaves-py")
    args = ap.parse_args()

    t0 = time.time()
    cells = json.load(open(args.cells))["cells"]

    reg = {}
    cik_years = defaultdict(set)
    cik_year_acc = defaultdict(Counter)
    for r in csv.DictReader(open(args.knowns)):
        fy = int(r["fiscal_year"])
        reg[(r["cik"], fy, r["risk_class"])] = r
        cik_years[r["cik"]].add(fy)
        cik_year_acc[(r["cik"], fy)][r["accession"]] += 1

    def t1_accession(cik, fy):
        c = cik_year_acc.get((cik, fy + 1))
        return c.most_common(1)[0][0] if c else None

    def t1_distance(cik, fy):
        later = [y for y in cik_years.get(cik, ()) if y > fy]
        return (min(later) - fy) if later else None

    # Cured resolution: the filing population, per cik.
    sub_res = {}
    for cik in sorted({c["cik"] for c in cells}):
        for fy in sorted({int(c["fiscal_year"]) for c in cells
                          if c["cik"] == cik}):
            sub_res[(cik, fy)] = resolve_t1_submissions(cik, fy)
        time.sleep(0.12)
    print("submissions resolved:",
          sum(1 for v in sub_res.values() if v), "of",
          len(sub_res), "cik-years", flush=True)

    needed = set()
    for c in cells:
        needed.add(c["accession_t"])
        a1 = t1_accession(c["cik"], int(c["fiscal_year"]))
        if a1:
            needed.add(a1)
        s1 = sub_res.get((c["cik"], int(c["fiscal_year"])))
        if s1:
            needed.add(s1[0])

    counts = defaultdict(Counter)  # accession -> leaf -> lines
    files = sorted(glob.glob(args.hits_glob))
    pairs = 0
    for f in files:
        with open(f) as fh:
            for line in fh:
                pairs += 1
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                acc = rec.get("adsh")
                if acc in needed:
                    counts[acc][rec.get("leaf")] += 1

    def vec(acc, cls):
        if acc is None or acc not in counts:
            return None
        return {leaf: n for leaf, n in counts[acc].items()
                if leaf and leaf.split(".")[0] == cls}

    out_cells = []
    for c in cells:
        cik, fy, cls = c["cik"], int(c["fiscal_year"]), c["class"]
        acc_t = c["accession_t"]
        acc_1 = t1_accession(cik, fy)
        vt, v1 = vec(acc_t, cls), vec(acc_1, cls)
        reg_t = reg.get((cik, fy, cls), {})
        reg_1 = reg.get((cik, fy + 1, cls), {})
        if acc_1 is None:
            avail = "neither"
        elif acc_1 in counts:
            avail = "register_and_shard"
        else:
            avail = "register_only"
        dist = t1_distance(cik, fy)
        sup_t = len(vt) if vt is not None else None
        sup_1 = len(v1) if v1 is not None else None
        mass_t = sum(vt.values()) if vt is not None else None
        mass_1 = sum(v1.values()) if v1 is not None else None
        cosine = None
        if vt and v1:
            keys = set(vt) | set(v1)
            dot = sum(vt.get(k, 0) * v1.get(k, 0) for k in keys)
            nt = math.sqrt(sum(v * v for v in vt.values()))
            n1 = math.sqrt(sum(v * v for v in v1.values()))
            cosine = round(dot / (nt * n1), 4) if nt and n1 else 0.0
        priced = (dist == 1 and sup_t is not None and sup_1 is not None)
        # Cured (filing-population) t+1 fields.
        s1 = sub_res.get((cik, fy))
        acc_1s = s1[0] if s1 else None
        v1s = vec(acc_1s, cls)
        sup_1s = len(v1s) if v1s is not None else None
        mass_1s = sum(v1s.values()) if v1s is not None else None
        if acc_1s is None:
            avail_c = "not_filed"
        elif acc_1s in counts:
            avail_c = "filed_and_in_matrix"
        else:
            avail_c = "filed_not_in_matrix"
        priced_c = (acc_1s is not None and acc_1s in counts
                    and sup_t is not None and sup_1s is not None)
        out_cells.append({
            "cik": cik, "fiscal_year": fy, "class": cls,
            "era": c["era"], "state_t": c["state_t"],
            "dedesignated_t": reg_t.get("dedesignated"),
            "accession_t": acc_t,
            "support_t": sup_t, "mass_t": mass_t,
            "accession_t1": acc_1, "state_t1": reg_1.get("state"),
            "t1_availability": avail, "t1_distance": dist,
            "support_t1": sup_1, "mass_t1": mass_1,
            "cosine": cosine,
            "collapse_zero": (bool(sup_t and sup_1 == 0)
                              if priced else None),
            "collapse_fraction": (
                bool(sup_t >= 4 and sup_1 <= 0.25 * sup_t)
                if priced else None),
            "accession_t1_submissions": acc_1s,
            "t1_form": s1[1] if s1 else None,
            "t1_report_date": s1[2] if s1 else None,
            "t1_availability_cured": avail_c,
            "support_t1_cured": sup_1s, "mass_t1_cured": mass_1s,
            "collapse_zero_cured": (bool(sup_t and sup_1s == 0)
                                    if priced_c else None),
            "collapse_fraction_cured": (
                bool(sup_t >= 4 and sup_1s <= 0.25 * sup_t)
                if priced_c else None),
        })

    # pre133 held-body sub-table — separate matrix, separate
    # section, never mixed with the shard numbers above.
    sub_table = []
    if args.db_pre and args.leaves_py:
        import bakeoff_pass2 as bp
        pre = [c for c in cells if c["era"] == "pre133"]
        accs = set()
        for c in pre:
            accs.add(c["accession_t"])
            s1 = sub_res.get((c["cik"], int(c["fiscal_year"])))
            if s1:
                accs.add(s1[0])
        units = [{"accession": a} for a in sorted(accs)]
        fs = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)
        for c in pre:
            cik, fy, cls = c["cik"], int(c["fiscal_year"]), c["class"]
            s1 = sub_res.get((cik, fy))
            a1s = s1[0] if s1 else None
            bt = fs.get(c["accession_t"])
            b1 = fs.get(a1s) if a1s else None
            sup_bt = (sum(1 for x in bt if x.split(".")[0] == cls)
                      if bt is not None else None)
            sup_b1 = (sum(1 for x in b1 if x.split(".")[0] == cls)
                      if b1 is not None else None)
            both = sup_bt is not None and sup_b1 is not None
            sub_table.append({
                "cik": cik, "fiscal_year": fy, "class": cls,
                "accession_t": c["accession_t"],
                "accession_t1_submissions": a1s,
                "body_support_t": sup_bt, "body_support_t1": sup_b1,
                "collapse_zero_body": (
                    bool(sup_bt and sup_b1 == 0) if both else None),
                "collapse_fraction_body": (
                    bool(sup_bt >= 4 and sup_b1 <= 0.25 * sup_bt)
                    if both else None),
            })

    out = {
        "form": "t+1 collapse join v3 (cured) over the term-pass-2 "
                "S1-and-closure flag list (input population): t+1 "
                "resolved from the SEC submissions filing "
                "population per cik (10-K family, reportDate in "
                "t+1), availability the filing-population fact, "
                "collapse priced where the filed t+1 accession "
                "is shard-observed; register-resolved v2 fields "
                "carried alongside; pre133 held-body sub-table "
                "separate on its face, never mixed into one price",
        "population_cells": len(cells),
        "shard_files": len(files), "shard_pairs_scanned": pairs,
        "accessions_needed": len(needed),
        "cells": out_cells,
        "pre133_body_subtable": sub_table,
        "wall_s": round(time.time() - t0, 1),
    }
    json.dump(out, open(args.out_json, "w"), indent=1)
    priced = sum(1 for c in out_cells
                 if c["collapse_zero_cured"] is not None)
    print("tplus1 v3 done:", len(out_cells), "cells,", priced,
          "cured-priced; cured availability:",
          Counter(c["t1_availability_cured"] for c in out_cells),
          "; pre133 sub-table rows:", len(sub_table))


if __name__ == "__main__":
    main()
