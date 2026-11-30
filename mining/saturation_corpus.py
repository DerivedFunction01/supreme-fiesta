#!/usr/bin/env python3
"""Saturation test, corpus leg (owner commission, 2026-11-30).

Over the gold ACTIVE_YE bodies held in the two fixture
stores (pre-2001 corrected store + post-2001 fixture),
per era x class: the instrument-phrase concentration —
the distribution of ACTIVE bodies over the instrument
constructions that evidence them. A body's evidencing
constructions are its firing battery leaves of that
class (the register's evidence vocabulary).

Per cell: ACTIVE bodies held; bodies with zero class-leaf
firings (evidenced outside the battery, named as such);
distinct constructions carrying mass; top-1 / top-5 /
top-20 shares of the cell's ACTIVE bodies; the tail
shape (constructions by body-count band 1 / 2-5 / 6-20 /
21+); the top constructions named with body counts.

ir and fx are the owner's named saturation cases;
cp / cr / eq are the contrast. Output feeds lane 13's
coverage curve. Nothing here decides usage; it measures
concentration over decided (gold) bodies only.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import time
from collections import Counter, defaultdict

import bakeoff_pass2 as bp
import kmeans_extract as km

RESOLVED = {"ACTIVE_YE", "INACTIVE", "EXITED_YE"}


def load_active_units(knowns_path, db_path):
    """ACTIVE_YE units whose bodies the store holds — the
    load_units form without the pre-2001 reachability cut
    (the post-2001 fixture makes those bodies reachable)."""
    rows = [r for r in csv.DictReader(open(knowns_path))
            if r["state"] == "ACTIVE_YE"]
    cache = {}
    units = []
    for r in rows:
        text = km.body_text(db_path, r["accession"], cache)
        if text is None:
            continue
        units.append({
            "cik": r["cik"], "fy": int(r["fiscal_year"]),
            "accession": r["accession"], "class": r["risk_class"],
            "state": r["state"], "era": km.era_of(int(r["fiscal_year"])),
            "toks": km.tokenize(text),
        })
    return units


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()
    t0 = time.time()

    spec = importlib.util.spec_from_file_location("build_leaves",
                                                  args.leaves_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    leaf_class = {row[0]: row[1] for row in mod.L}

    cells = {}
    for db in (args.db_pre, args.db_post):
        units = load_active_units(args.knowns, db)
        firing = bp.leaf_firing_sets(units, db, args.leaves_py)
        for u in units:
            key = (u["era"], u["class"])
            cell = cells.setdefault(key, {
                "bodies": 0, "zero_firing_bodies": 0,
                "construction_bodies": Counter()})
            cell["bodies"] += 1
            cons = [l for l in firing.get(u["accession"], [])
                    if leaf_class.get(l) == u["class"]]
            if not cons:
                cell["zero_firing_bodies"] += 1
            for c in set(cons):
                cell["construction_bodies"][c] += 1

    out_cells = {}
    for (era, cls) in sorted(cells):
        cell = cells[(era, cls)]
        cb = cell["construction_bodies"]
        ranked = cb.most_common()
        bodies = cell["bodies"]
        def share(n):
            return round(sum(c for _, c in ranked[:n]) / bodies, 4) \
                if bodies else 0.0
        bands = Counter()
        for _, c in ranked:
            bands["1" if c == 1 else "2-5" if c <= 5
                  else "6-20" if c <= 20 else "21+"] += 1
        out_cells[f"{era}/{cls}"] = {
            "active_bodies_held": bodies,
            "zero_class_leaf_bodies": cell["zero_firing_bodies"],
            "distinct_constructions": len(ranked),
            "top1_share": share(1), "top5_share": share(5),
            "top20_share": share(20),
            "tail_bands": dict(bands),
            "top_constructions": [
                {"leaf": l, "bodies": c} for l, c in ranked[:20]],
        }
    out = {"instrument": "saturation_corpus pass 1",
           "population": "gold ACTIVE_YE bodies held in the "
                         "pre-2001 corrected store + the "
                         "post-2001 fixture",
           "cells": out_cells, "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"saturation cells: {len(out_cells)} wall "
          f"{out['wall_s']}s")
    for k, v in out_cells.items():
        print(f"  {k}: bodies {v['active_bodies_held']} "
              f"distinct {v['distinct_constructions']} "
              f"top1 {v['top1_share']} top5 {v['top5_share']} "
              f"top20 {v['top20_share']} "
              f"zero {v['zero_class_leaf_bodies']}")


if __name__ == "__main__":
    main()
