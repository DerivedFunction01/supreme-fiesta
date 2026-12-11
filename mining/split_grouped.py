#!/usr/bin/env python3
"""CIK-grouped split variant pricing (external candidate item 4).

The bake-off harness stratifies its derivation/pricing split over
(cik, fy) units (bakeoff_pass2.split_basis), so a filer with several
gold years can sit in both halves and the pricing half is not
filer-blind. This instrument prices the exposure: the derivation-
sensitive legs (necessity ranking, combination discovery, PMI) and
the pass-1 candidate pricing run twice per basis — once under the
standing split, once under a CIK-grouped split in which every CIK
sits entirely in one half — and the delta is reported per basis.

Grouped split form: CIKs in seeded-shuffled order (same SEED as the
harness) are assigned greedily to whichever half currently holds
fewer target units (ties: fewer total units, then derivation). The
achieved half sizes and target counts are reported, not assumed.

Leakage under the standing split is counted directly: pricing-half
units whose CIK also appears in the derivation half, and the number
of distinct CIKs straddling the split.

Venue execution only (loads bodies via bakeoff_pass2.load_units).
Output: one JSON with per-basis split stats and per-leg results
under both split forms.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bakeoff_pass2 as bp  # noqa: E402

from families.battery import battery_phrases, load_leaves  # noqa: E402


def grouped_split(units, target):
    groups = {}
    for i, u in enumerate(units):
        groups.setdefault(str(u["cik"]), []).append(i)
    ciks = sorted(groups)
    rng = np.random.default_rng(bp.SEED)
    order = [ciks[j] for j in rng.permutation(len(ciks))]
    der, pri = [], []
    der_pos = pri_pos = 0
    for cik in order:
        idxs = groups[cik]
        pos = sum(1 for i in idxs if units[i]["state"] == target)
        if der_pos < pri_pos or (der_pos == pri_pos and len(der) <= len(pri)):
            der.extend(idxs)
            der_pos += pos
        else:
            pri.extend(idxs)
            pri_pos += pos
    return sorted(der), sorted(pri)


def split_stats(units, target, der, pri):
    der_ciks = {str(units[i]["cik"]) for i in der}
    pri_ciks = {str(units[i]["cik"]) for i in pri}
    return {
        "derivation_units": len(der),
        "pricing_units": len(pri),
        "derivation_target": sum(1 for i in der if units[i]["state"] == target),
        "pricing_target": sum(1 for i in pri if units[i]["state"] == target),
        "straddling_ciks": len(der_ciks & pri_ciks),
        "pricing_units_with_cik_in_derivation": sum(
            1 for i in pri if str(units[i]["cik"]) in der_ciks),
        "distinct_ciks": len(der_ciks | pri_ciks),
    }


def price_pass1_with(bases, split_fn):
    out = []
    for phrase, home, kind in bp.PASS1_CANDIDATES:
        toks = tuple(phrase.split())
        entry = {"phrase": phrase, "emitted_from": home, "kind": kind,
                 "prices": {}}
        for bname, basis in bases.items():
            if bname != home and bname[2:] != home[2:]:
                continue
            units, target = basis["units"], basis["target"]
            _, pri = split_fn(units, target)
            flags = {i: bp.phrase_fires(units[i], toks) for i in pri}
            entry["prices"][bname] = bp.price_firings(flags, units, pri, target)
        out.append(entry)
    return out


def summarize_leg(res):
    if "methods" in res:  # ranking leg
        out = {}
        for m, mres in res["methods"].items():
            cands = mres["candidates"]
            out[m] = {
                "emitted": len(cands),
                "surviving": sum(1 for c in cands if c.get("survives")),
                "survivors": [
                    {"term": c.get("term") or c.get("phrase"),
                     "precision": (c.get("price") or {}).get("precision"),
                     "firings": (c.get("price") or {}).get("firings")}
                    for c in cands if c.get("survives")],
            }
        return out
    def label(c):
        if "leaves" in c:
            return "+".join(c["leaves"])
        if "conditions" in c:
            return ";".join(
                f"{cnd['leaf']}={int(cnd['fires'])}" for cnd in c["conditions"])
        if "pair" in c:
            return f"{c['pair'][0]}~{c['pair'][1]}@{c.get('width')}"
        return c.get("term") or c.get("phrase")

    out = {}
    for key in ("assoc_rules", "tree_paths", "candidates"):
        if key in res:
            cands = res[key]
            out[key] = {
                "emitted": len(cands),
                "surviving": sum(1 for c in cands if c.get("survives")),
                "survivors": [
                    {"form": label(c),
                     "precision": (c.get("price") or {}).get("precision"),
                     "firings": (c.get("price") or {}).get("firings")}
                    for c in cands if c.get("survives")],
            }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    battery = battery_phrases(load_leaves(args.leaves_py))
    units, _cache = bp.load_units(args.knowns, args.db_pre)
    bases = bp.make_bases(units)
    result = {"form": "CIK-grouped split variant vs standing split; "
                      "bake-off gold legs; seed shared",
              "seed": bp.SEED, "bases": {}}
    walls = {}

    firing = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)

    for form_name, split_fn in (("standing", bp.split_basis),
                                ("grouped", grouped_split)):
        t0 = time.time()
        bp._SPLIT_CACHE.clear()
        orig = bp.split_basis
        bp.split_basis = split_fn
        try:
            per_basis = {}
            for name, basis in bases.items():
                bu, target = basis["units"], basis["target"]
                der, pri = split_fn(bu, target)
                per_basis[name] = {
                    "split": split_stats(bu, target, der, pri),
                    "ranking": summarize_leg(bp.leg_ranking(name, basis, battery)),
                    "combinations": summarize_leg(
                        bp.leg_combinations(name, basis, firing)),
                    "pmi": summarize_leg(bp.leg_pmi(name, basis)),
                }
            pass1 = price_pass1_with(bases, split_fn)
        finally:
            bp.split_basis = orig
            bp._SPLIT_CACHE.clear()
        result["bases"][form_name] = per_basis
        result.setdefault("pass1_candidate_prices", {})[form_name] = pass1
        walls[form_name] = round(time.time() - t0, 1)
        print(f"{form_name} done wall {walls[form_name]}")

    result["walls_s"] = walls
    Path(args.out_json).write_text(json.dumps(result, indent=1))
    print("DONE")


if __name__ == "__main__":
    main()
