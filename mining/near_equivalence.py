#!/usr/bin/env python3
"""NEAR hit-equivalence price — the counted battery's NEAR leaves.

Owner objective (2026-11-29): normalized NEAR mining decides
which NEAR spans equal hits. A candidate prices as a
hit-equivalent on two numbers per era x class — recall kept
(against the standing hit set's recall on gold, delta stated)
and precision gained (strictly up, amount stated). A span that
gains precision by spending recall is a precision variant, not
an equivalent; a span that keeps recall at equal precision adds
nothing.

This pass prices the standing battery in that form: per
pre-2001 basis, the detector "any leaf of the class fires"
against gold, with and without the class's NEAR-kind leaves.
The pair (recall delta, precision delta) of the NEAR subset is
the headline the coverage census's NEAR section carries, and
the form every staged NEAR candidate of the discovery cycle
must carry.

    near_equivalence.py --knowns K --db-pre DB --leaves-py L
                        --out-json O

Requires: zstandard. Venue only.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import bakeoff_pass2 as bp  # noqa: E402
import mine_pre2001 as mp  # noqa: E402


def price(flags, units, idxs, target):
    tp = sum(1 for i in idxs if flags.get(i) and units[i]["state"] == target)
    fp = sum(1 for i in idxs if flags.get(i) and units[i]["state"] != target)
    fn = sum(1 for i in idxs if not flags.get(i)
             and units[i]["state"] == target)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"precision": round(p, 4), "recall": round(r, 4),
            "tp": tp, "fp": fp, "fn": fn}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    units, _ = bp.load_units(args.knowns, args.db_pre,
                             keep_toks=True, intern=True)
    firing = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)
    leaf_class = {}
    leaf_kind = {}
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "build_leaves", args.leaves_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for (lid, cls, kind, query, _src, _role) in mod.L:
        leaf_class[lid] = cls
        leaf_kind[lid] = mp.leaf_operands(query)[0]

    bases = bp.make_bases(units)
    out = {"form": "NEAR hit-equivalence: detector = any leaf of "
                   "the basis's class fires, priced on the full "
                   "gold panel per basis, with vs without the "
                   "class's NEAR-kind leaves; the pair (recall "
                   "delta, precision delta) is the decision form",
           "bases": {}}
    for name, basis in bases.items():
        units_b, target = basis["units"], basis["target"]
        cls = name.split("-")[1]
        all_flags, nonnear_flags = {}, {}
        for j, u in enumerate(units_b):
            leaves = firing.get(u["accession"], set())
            all_flags[j] = any(leaf_class.get(l) == cls for l in leaves)
            nonnear_flags[j] = any(
                leaf_class.get(l) == cls and leaf_kind.get(l) != "near"
                for l in leaves)
        idxs = list(range(len(units_b)))
        full = price(all_flags, units_b, idxs, target)
        ablated = price(nonnear_flags, units_b, idxs, target)
        out["bases"][name] = {
            "target": target, "units": len(units_b),
            "with_near": full, "without_near": ablated,
            "near_recall_delta": round(full["recall"]
                                       - ablated["recall"], 4),
            "near_precision_delta": round(full["precision"]
                                          - ablated["precision"], 4),
        }
        print("basis done:", name, out["bases"][name]["near_recall_delta"],
              out["bases"][name]["near_precision_delta"], flush=True)
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("near_equivalence done, wall", out["wall_s"])


if __name__ == "__main__":
    main()
