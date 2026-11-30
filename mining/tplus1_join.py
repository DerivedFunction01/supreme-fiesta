#!/usr/bin/env python3
"""Longitudinal t+1 collapse — the join (lane 03's half).

Population: the 76 S1 ∧ closure cells of pricing/term-pass2-data.json
(per_cell, s1 and closure true; lane 10's commission, admitted form:
a combination input, never a verdict form).

Matrix of record: the EFTS harvest hit shards (adsh, leaf) pairs —
one matrix across all eras, so the t/t+1 comparison never confounds
collapse with an instrument change. Per-class hit count for an
accession = the number of DISTINCT leaves of that class firing on
it (the matrix's own grain). gen.* leaves are class-less and do
not enter any class's count.

Per population cell (cik, fiscal_year t, class):
  accession_t   — carried by the population row (register head)
  hits_t        — class hit count at accession_t (null if the
                  accession is absent from the matrix)
  accession_t1  — the cik's FY t+1 accession from the register
                  (modal accession over its t+1 rows; null if the
                  register holds no t+1 row for the cik)
  t1_available  — accession_t1 resolved (a missing t+1 is a
                  coverage fact, not a collapse)
  hits_t1       — class hit count at accession_t1 (0 is a true
                  zero when the filing is in the matrix under
                  other classes; null when the accession is
                  absent from the matrix entire)
  collapse_zero     — hits_t > 0 and hits_t1 == 0
  collapse_fraction — hits_t >= FLOOR and hits_t1 <= .25 * hits_t
                  (FLOOR = 4, stated here, not tuned)

Coverage and cost land with the table: cells joined, cells with
t+1 available, by era; shard files and pairs scanned; wall.

    tplus1_join.py --term-data T --knowns K --hits-glob G
                   --out-json O

Venue only (the shards are venue-resident).
"""
from __future__ import annotations

import argparse
import glob as globmod
import json
import time
from collections import Counter, defaultdict

FLOOR = 4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--term-data", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--hits-glob", action="append", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    term = json.load(open(args.term_data))
    pop = [c for c in term["per_cell"] if c.get("s1") and c.get("closure")]

    # register: (cik, fy) -> accessions (for t+1 resolution)
    import csv
    acc_by_cikfy = defaultdict(Counter)
    with open(args.knowns) as fh:
        for row in csv.DictReader(fh):
            acc = row.get("accession") or ""
            if acc:
                acc_by_cikfy[(row["cik"], int(row["fiscal_year"]))][acc] += 1

    needed = set()
    for c in pop:
        needed.add(c["accession"])
        t1 = acc_by_cikfy.get((c["cik"], c["fiscal_year"] + 1))
        if t1:
            needed.add(t1.most_common(1)[0][0])

    # one streaming pass over the shards, needed accessions only
    hits = defaultdict(Counter)   # accession -> class -> leaf set size
    leaf_sets = defaultdict(set)
    files = []
    for g in args.hits_glob:
        files.extend(sorted(globmod.glob(g)))
    pairs = 0
    for path in files:
        with open(path) as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                pairs += 1
                if rec["adsh"] in needed:
                    leaf_sets[(rec["adsh"], rec["leaf"].split(".")[0])].add(
                        rec["leaf"])
    for (acc, cls), s in leaf_sets.items():
        hits[acc][cls] = len(s)
    in_matrix = {acc for acc, _ in leaf_sets}

    rows = []
    cov = defaultdict(lambda: {"cells": 0, "joined": 0, "t1": 0})
    for c in pop:
        acc_t = c["accession"]
        t1_counter = acc_by_cikfy.get((c["cik"], c["fiscal_year"] + 1))
        acc_t1 = t1_counter.most_common(1)[0][0] if t1_counter else None
        hits_t = hits[acc_t].get(c["class"]) if acc_t in in_matrix else None
        if acc_t1 is None:
            hits_t1 = None
        elif acc_t1 in in_matrix:
            hits_t1 = hits[acc_t1].get(c["class"], 0)
        else:
            hits_t1 = None
        cz = (hits_t is not None and hits_t1 is not None
              and hits_t > 0 and hits_t1 == 0)
        cf = (hits_t is not None and hits_t1 is not None
              and hits_t >= FLOOR and hits_t1 <= 0.25 * hits_t)
        rows.append({
            "cik": c["cik"], "fiscal_year": c["fiscal_year"],
            "class": c["class"], "state": c["state"], "era": c["era"],
            "accession_t": acc_t, "hits_t": hits_t,
            "accession_t1": acc_t1, "t1_available": acc_t1 is not None,
            "t1_in_matrix": acc_t1 in in_matrix if acc_t1 else False,
            "hits_t1": hits_t1,
            "collapse_zero": cz, "collapse_fraction": cf})
        e = cov[c["era"]]
        e["cells"] += 1
        e["joined"] += hits_t is not None
        e["t1"] += acc_t1 is not None and hits_t1 is not None

    out = {"form": "t+1 collapse join over the 76 S1∧closure cells; "
                   "matrix of record: EFTS harvest hit shards, "
                   "per-class hit count = distinct class leaves "
                   "firing on the accession; collapse_fraction "
                   f"floor = {FLOOR} hits at t",
           "coverage_by_era": dict(cov),
           "join_cost": {"shard_files": len(files), "pairs_scanned": pairs,
                         "accessions_needed": len(needed),
                         "wall_s": round(time.time() - t0, 1)},
           "rows": rows}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("population:", len(rows))
    print("coverage:", dict(cov))
    print("join cost:", out["join_cost"])


if __name__ == "__main__":
    main()
