#!/usr/bin/env python3
"""Lane 03 — hit-count band pricing (lane 13 verify
measure (b)).

Prices the distinct-leaf count of the class's battery as
a SCREEN: on gold-headed (accession, class) rows from
lane 02's filing-shaped counts (set (ii) — the five-class
leaf tranches), per class in the modern era, P(ACTIVE_YE)
by band k = 1..8 individually and k >= 9 pooled, plus the
finer bands 1 / 2-4 / 5-8 / 9-20 / 21+ where the cell
supports them, plus the k = 0 band (gold pairs the
payloads never name). Bands are screen/routing evidence
only, never filing evidence.

The register join is at this seat: heads by (accession,
class) from knowns.csv (last row in file order per
register key, projected); the counts row's file_year is
cross-checked against the register's fiscal year for the
pair and mismatches are counted and named, never silently
preferred. Modern era: fas161 + offsetting + asu
(2009+), era as carried on the counts rows.
"""

import argparse
import csv
import json
import time
from collections import defaultdict

from kmeans_extract import era_of

MODERN = ("fas161", "offsetting", "asu")
CLASSES = ("ir", "fx", "cp", "cr", "eq")


def bands_of(k):
    fine = ("1" if k == 1 else "2-4" if k <= 4 else
            "5-8" if k <= 8 else "9-20" if k <= 20 else "21+")
    return (str(k) if k <= 8 else "9+", fine)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()
    t0 = time.time()

    heads = {}
    for r in csv.DictReader(open(args.knowns)):
        heads[(r["cik"], int(r["fiscal_year"]),
               r["risk_class"])] = (r["state"], r["accession"])
    by_pair = {}
    gold_pairs = set()
    for (cik, fy, cls), (state, acc) in heads.items():
        by_pair[(acc, cls)] = (state, fy)
        gold_pairs.add((acc, cls))

    seen = {}
    fy_mismatch = []
    n_rows = 0
    with open(args.counts) as fh:
        for line in fh:
            n_rows += 1
            r = json.loads(line)
            if not r.get("gold_headed"):
                continue
            key = (r["accession"], r["class"])
            seen[key] = r
            g = by_pair.get(key)
            if g and g[1] != r["file_year"]:
                fy_mismatch.append(
                    {"accession": key[0], "class": key[1],
                     "register_fy": g[1],
                     "counts_fy": r["file_year"]})

    cells = {}
    for cls in CLASSES:
        # modern-era gold population for the class
        pop = {(acc, c): by_pair[(acc, c)]
               for (acc, c) in gold_pairs if c == cls}
        per_band = defaultdict(lambda: [0, 0])   # band -> [active, n]
        per_fine = defaultdict(lambda: [0, 0])
        present = 0
        for key, (state, fy) in pop.items():
            r = seen.get(key)
            if r is None or r["era"] not in MODERN:
                # absent from the counts, or not modern on
                # the register's own year: the k=0 band is
                # counted on register-era membership below
                continue
            present += 1
            k = r["distinct_leaves"]
            b, f = bands_of(k)
            per_band[b][1] += 1
            per_fine[f][1] += 1
            if state == "ACTIVE_YE":
                per_band[b][0] += 1
                per_fine[f][0] += 1
        # k=0: modern gold pairs (register era) with no row
        zero = [0, 0]
        for key, (state, fy) in pop.items():
            if era_of(fy) not in MODERN:
                continue
            if key not in seen:
                zero[1] += 1
                if state == "ACTIVE_YE":
                    zero[0] += 1
        def price(tab):
            return {b: {"active": a, "n": n,
                        "p_active": round(a / n, 4) if n else None}
                    for b, (a, n) in sorted(tab.items())}
        cells[cls] = {
            "gold_pairs_modern_present": present,
            "k0": {"active": zero[0], "n": zero[1],
                   "p_active": round(zero[0] / zero[1], 4)
                   if zero[1] else None},
            "bands": price(per_band),
            "fine_bands": price(per_fine)}
    out = {"instrument": "hit-count band pricing (measure b)",
           "counts_rows_total": n_rows,
           "gold_rows_seen": len(seen),
           "fy_mismatches": fy_mismatch[:50],
           "fy_mismatch_count": len(fy_mismatch),
           "modern_eras": MODERN,
           "cells": cells, "wall_s": round(time.time() - t0, 1)}
    with open(args.out_json, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({"gold_rows_seen": len(seen),
                      "fy_mismatches": len(fy_mismatch),
                      "wall_s": out["wall_s"]}))


if __name__ == "__main__":
    main()
