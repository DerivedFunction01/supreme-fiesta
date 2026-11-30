#!/usr/bin/env python3
"""Longitudinal t+1 collapse join — v2 (lane 03's half of the
joint price with lane 10, via lane 13).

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
                   --out-json O

Venue only (the shards are venue-resident).
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--hits-glob", required=True)
    ap.add_argument("--out-json", required=True)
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

    needed = set()
    for c in cells:
        needed.add(c["accession_t"])
        a1 = t1_accession(c["cik"], int(c["fiscal_year"]))
        if a1:
            needed.add(a1)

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
        })

    out = {
        "form": "t+1 collapse join v2 over the term-pass-2 "
                "S1-and-closure flag list (input population), "
                "EFTS hit-shard matrix; raw support/mass pairs, "
                "cosine, availability and distance as separate "
                "fields; collapse priced only at distance 1 with "
                "both years shard-observed",
        "population_cells": len(cells),
        "shard_files": len(files), "shard_pairs_scanned": pairs,
        "accessions_needed": len(needed),
        "cells": out_cells,
        "wall_s": round(time.time() - t0, 1),
    }
    json.dump(out, open(args.out_json, "w"), indent=1)
    priced = sum(1 for c in out_cells if c["collapse_zero"] is not None)
    print("tplus1 v2 done:", len(out_cells), "cells,", priced,
          "priced; availability:",
          Counter(c["t1_availability"] for c in out_cells))


if __name__ == "__main__":
    main()
