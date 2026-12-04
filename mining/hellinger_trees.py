#!/usr/bin/env python3
"""Hellinger split criterion — pass 1 (second math proposal, item 2a).

The standing tree form (leg_combinations) is sklearn's
DecisionTreeClassifier, criterion=gini, depth <= 4,
min_samples_leaf 3; its accepted paths (target purity >= .80,
support >= 3) are priced on the pricing half at the standing cut.
This instrument prices a cost-normalized Hellinger-gain split
criterion beside it, in a custom greedy builder whose other
constants match the standing form exactly:

  lines per basis:
    sklearn_gini  — the incumbent, re-run (must reproduce the
                    standing tree paths; a divergence is reported,
                    not smoothed)
    custom_gini   — the custom builder with gini gain (isolates
                    builder-vs-criterion: custom_gini vs
                    sklearn_gini prices the builder, custom_gini
                    vs custom_hellinger prices the criterion)
    custom_hellinger — split score H(pL, pR) * sqrt(nL*nR)/n,
                    H the Hellinger distance between the child
                    class distributions over {target, other};
                    the sqrt(nL*nR)/n factor is the cost
                    normalization (a split isolating a tiny leaf
                    is discounted by its imbalance)

Custom builder: exhaustive single-feature splits, max score wins
(ties to the lowest feature index), split only on score > 0,
depth <= 4, children >= 3. Path acceptance and pricing identical
to leg_combinations.

    hellinger_trees.py --knowns K --db-pre DB --leaves-py L
                       --nonuse-data N --out-json O

Requires: zstandard, numpy, scikit-learn, scipy. Venue only.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import numpy as np  # noqa: E402

import bakeoff_pass2 as bp  # noqa: E402

MAX_DEPTH = 4
MIN_LEAF = 3


def gini_gain(pl, pr, nl, nr):
    def gini(p):
        return 1.0 - p * p - (1 - p) * (1 - p)
    n = nl + nr
    p = (pl * nl + pr * nr) / n
    return gini(p) - (nl * gini(pl) + nr * gini(pr)) / n


def hellinger_gain(pl, pr, nl, nr):
    h = math.sqrt((math.sqrt(pl) - math.sqrt(pr)) ** 2
                  + (math.sqrt(1 - pl) - math.sqrt(1 - pr)) ** 2) / math.sqrt(2)
    return h * math.sqrt(nl * nr) / (nl + nr)


def build_tree(F, y, idxs, score_fn, depth=0):
    """Return leaf paths as lists of (feature, want) conditions."""
    n = len(idxs)
    pos = int(y[idxs].sum())
    if depth >= MAX_DEPTH or n < 2 * MIN_LEAF or pos == 0 or pos == n:
        return [[]]
    best = None
    for j in range(F.shape[1]):
        col = F[idxs, j]
        nl = int(col.sum())
        nr = n - nl
        if nl < MIN_LEAF or nr < MIN_LEAF:
            continue
        pl = float(y[idxs][col == 1].sum()) / nl
        pr = float(y[idxs][col == 0].sum()) / nr
        s = score_fn(pl, pr, nl, nr)
        if best is None or s > best[0]:
            best = (s, j)
    if best is None or best[0] <= 0:
        return [[]]
    _, j = best
    col = F[idxs, j]
    left = idxs[col == 0]
    right = idxs[col == 1]
    paths = []
    for sub, want in ((left, False), (right, True)):
        for p in build_tree(F, y, sub, score_fn, depth + 1):
            paths.append([(j, want)] + p)
    return paths


def price_paths(paths, leaf_ids, unit_fires, units, pri, target, y):
    out = []
    seen = set()
    for conds in paths:
        if not conds:
            continue
        key = tuple(sorted(conds))
        if key in seen:
            continue
        seen.add(key)
        # derivation purity/support over the full unit set's
        # derivation half is the caller's; here paths arrive from
        # the derivation fit, so price directly.
        flags = {i: all((leaf_ids[f] in unit_fires[i]) == want
                        for f, want in conds) for i in pri}
        price = bp.price_firings(flags, units, pri, target)
        out.append({"conditions": [
            {"leaf": leaf_ids[f], "fires": bool(want)} for f, want in conds],
            "price": price, "survives": bp.survives(price)})
    out.sort(key=lambda p: (-(p["price"]["precision"] or 0),
                            -(p["price"]["firings"] or 0),
                            str(p["conditions"])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--nonuse-data", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    units, _ = bp.load_units(args.knowns, args.db_pre,
                             keep_toks=True, intern=True)
    bases = bp.make_bases(units)
    firing = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)
    out = {"form": "cost-normalized Hellinger gain vs gini as the "
                   "tree split criterion, standing constants "
                   "(depth<=4, min leaf 3, path purity>=.80 priced "
                   "at the standing cut); custom builder lines "
                   "isolate criterion from builder",
           "bases": {}}
    for bname, basis in bases.items():
        bu, target = basis["units"], basis["target"]
        der, pri = bp.split_basis(bu, target)
        unit_fires = [set(firing.get(u["accession"], [])) for u in bu]
        y = np.array([1 if u["state"] == target else 0 for u in bu])
        leaf_ids = sorted({lid for s in unit_fires for lid in s})
        lidx = {lid: j for j, lid in enumerate(leaf_ids)}
        F = np.zeros((len(bu), len(leaf_ids)), dtype=np.int8)
        for i, s in enumerate(unit_fires):
            for lid in s:
                F[i, lidx[lid]] = 1
        entry = {"target": target, "units": len(bu)}

        # incumbent: leg_combinations itself, tree section only
        inc = bp.leg_combinations(bname, basis, firing)
        entry["sklearn_gini"] = {
            "tree_surviving": sum(1 for p in inc["tree_paths"]
                                  if p["survives"]),
            "tree_emitted": len(inc["tree_paths"]),
            "paths": inc["tree_paths"]}

        der_arr = np.array(der)
        for name, fn in (("custom_gini", gini_gain),
                         ("custom_hellinger", hellinger_gain)):
            raw_paths = build_tree(F, y, der_arr, fn)
            priced = []
            for conds in raw_paths:
                if not conds:
                    continue
                # derivation acceptance: purity >= .80, support >= 3
                sub = der_arr
                for f, want in conds:
                    sel = (F[sub, f] == 1) if want else (F[sub, f] == 0)
                    sub = sub[sel]
                if len(sub) < MIN_LEAF:
                    continue
                purity = float(y[sub].mean()) if len(sub) else 0.0
                if purity < 0.80:
                    continue
                priced.append(conds)
            paths = price_paths(priced, leaf_ids, unit_fires, bu,
                                pri, target, y)
            entry[name] = {
                "tree_surviving": sum(1 for p in paths if p["survives"]),
                "tree_emitted": len(paths),
                "paths": paths}
        out["bases"][bname] = entry
        print("basis done:", bname,
              {k: entry[k]["tree_surviving"] for k in
               ("sklearn_gini", "custom_gini", "custom_hellinger")},
              flush=True)
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("hellinger_trees done, wall", out["wall_s"])


if __name__ == "__main__":
    main()
