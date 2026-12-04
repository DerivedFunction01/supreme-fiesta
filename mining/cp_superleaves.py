#!/usr/bin/env python3
"""CP super-leaves (external candidate item 2).

The hypothesis under price: individual commodity specifics starve
combination support on A-cp / B-cp, so three super-leaves built from
lane 06's 16 specifics (pricing/cp-anchor-set.md §1) — energy,
metals, ag — should enter combinations where the specifics cannot.

Step 1 is the census, and the hypothesis can die there: per-specific
support in the A-cp and B-cp bases, split by derivation/pricing half
and by target state, at the combination leg's own support floor
(max(3, 10% of the derivation half)).

Step 2 prices the super-leaves in the combination space: the 182
leaf firings extended with the 16 specific firings and the 3
super-leaf firings (OR over group members), run through the harness's
own apriori + depth-<=4 tree forms, identical constants to
leg_combinations. Every rule/path touching a specific or super-leaf
feature is reported with its pricing-half price; specifics and
super-leaves also price standalone on the pricing half.

Groups (from the 16 specifics):
  energy: crude oil, natural gas, heating oil, gasoline,
          electricity, coal, propane
  metals: gold, silver, copper, aluminum
  ag:     corn, wheat, soybeans, cattle, coffee

Venue execution only.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import bakeoff_pass2 as bp  # noqa: E402

SPECIFICS = ["crude oil", "natural gas", "heating oil", "gasoline",
             "gold", "silver", "copper", "aluminum", "corn", "wheat",
             "soybeans", "cattle", "coffee", "electricity", "coal",
             "propane"]
GROUPS = {
    "energy": ["crude oil", "natural gas", "heating oil", "gasoline",
               "electricity", "coal", "propane"],
    "metals": ["gold", "silver", "copper", "aluminum"],
    "ag": ["corn", "wheat", "soybeans", "cattle", "coffee"],
}


def spec_fires(unit, name):
    return bp.phrase_fires(unit, tuple(name.split()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    units, _ = bp.load_units(args.knowns, args.db_pre, keep_toks=True)
    bases = bp.make_bases(units)
    firing = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)

    out = {"form": "CP super-leaves: support census + extended "
                   "combination pricing on A-cp / B-cp",
           "specifics": SPECIFICS, "groups": GROUPS, "bases": {}}
    walls = {}
    for bname in ("A-cp", "B-cp"):
        t0 = time.time()
        basis = bases[bname]
        bu, target = basis["units"], basis["target"]
        der, pri = bp.split_basis(bu, target)
        floor = max(3, int(0.10 * len(der)))

        # per-unit specific / super-leaf firings
        spec_by_unit = []
        for u in bu:
            fired = {s for s in SPECIFICS if spec_fires(u, s)}
            sup = {g for g, members in GROUPS.items()
                   if any(m in fired for m in members)}
            spec_by_unit.append((fired, sup))

        census = {}
        for s in SPECIFICS:
            row = {}
            for half_name, half in (("derivation", der), ("pricing", pri)):
                idx = [i for i in half if s in spec_by_unit[i][0]]
                row[half_name] = {
                    "firings": len(idx),
                    "target_firings": sum(
                        1 for i in idx if bu[i]["state"] == target),
                    "at_combination_floor": len(idx) >= floor}
            census[s] = row
        group_census = {}
        for g in GROUPS:
            row = {}
            for half_name, half in (("derivation", der), ("pricing", pri)):
                idx = [i for i in half if g in spec_by_unit[i][1]]
                row[half_name] = {
                    "firings": len(idx),
                    "target_firings": sum(
                        1 for i in idx if bu[i]["state"] == target),
                    "at_combination_floor": len(idx) >= floor}
            group_census[g] = row

        # standalone pricing-half prices
        standalone = {}
        for s in SPECIFICS:
            flags = {i: s in spec_by_unit[i][0] for i in pri}
            standalone[f"spec:{s}"] = bp.price_firings(flags, bu, pri, target)
        for g in GROUPS:
            flags = {i: g in spec_by_unit[i][1] for i in pri}
            standalone[f"super:{g}"] = bp.price_firings(flags, bu, pri, target)

        # extended combination space: leaf firings + spec/super features
        unit_feats = []
        for k, u in enumerate(bu):
            feats = set(firing.get(u["accession"], []))
            fired, sup = spec_by_unit[k]
            feats |= {f"spec:{s}" for s in fired}
            feats |= {f"super:{g}" for g in sup}
            unit_feats.append(feats)
        y = np.array([1 if u["state"] == target else 0 for u in bu])
        der_trans = [unit_feats[i] for i in der]
        min_sup = floor
        freq = bp.apriori(der_trans, min_sup)
        base_rate = float(y[der].mean()) if len(der) else 0.0
        rules = []
        for itemset, sup in freq.items():
            if len(itemset) < 2:
                continue
            if not any(f.startswith(("spec:", "super:")) for f in itemset):
                continue
            hits = sum(1 for t, i in zip(der_trans, der)
                       if itemset <= t and bu[i]["state"] == target)
            conf = hits / sup if sup else 0.0
            if conf < 0.80:
                continue
            flags = {i: itemset <= unit_feats[i] for i in pri}
            price = bp.price_firings(flags, bu, pri, target)
            rules.append({"features": sorted(itemset),
                          "derivation_support": sup,
                          "derivation_confidence": round(conf, 3),
                          "lift": round(conf / base_rate, 2)
                          if base_rate else None,
                          "price": price, "survives": bp.survives(price)})
        rules.sort(key=lambda r: (-r["derivation_confidence"],
                                  -r["derivation_support"], r["features"]))

        from sklearn.tree import DecisionTreeClassifier
        feat_ids = sorted({f for s in unit_feats for f in s})
        fidx = {f: j for j, f in enumerate(feat_ids)}
        F = np.zeros((len(bu), len(feat_ids)), dtype=np.int8)
        for i, s in enumerate(unit_feats):
            for f in s:
                F[i, fidx[f]] = 1
        tree = DecisionTreeClassifier(max_depth=4, min_samples_leaf=3,
                                      random_state=bp.SEED)
        tree.fit(F[der], y[der])
        paths = []

        def walk(node, conds):
            left = tree.tree_.children_left[node]
            right = tree.tree_.children_right[node]
            if left == -1:
                vals = tree.tree_.value[node][0]
                n_node = int(tree.tree_.n_node_samples[node])
                purity = float(vals[1] / vals.sum()) if vals.sum() else 0.0
                if purity >= 0.80 and n_node >= 3 and conds and any(
                        feat_ids[f].startswith(("spec:", "super:"))
                        for f, _w in conds):
                    flags = {}
                    for i in pri:
                        flags[i] = all(
                            (feat_ids[f] in unit_feats[i]) == want
                            for f, want in conds)
                    price = bp.price_firings(flags, bu, pri, target)
                    paths.append({
                        "conditions": [
                            {"feature": feat_ids[f], "fires": bool(want)}
                            for f, want in conds],
                        "derivation_support": n_node,
                        "derivation_purity": round(purity, 3),
                        "price": price, "survives": bp.survives(price)})
                return
            feat = tree.tree_.feature[node]
            walk(left, conds + [(feat, False)])
            walk(right, conds + [(feat, True)])

        walk(0, [])
        paths.sort(key=lambda p: (-p["derivation_purity"],
                                  -p["derivation_support"],
                                  [(c["feature"], c["fires"])
                                   for c in p["conditions"]]))

        out["bases"][bname] = {
            "target": target, "units": len(bu),
            "combination_floor": floor,
            "census": census, "group_census": group_census,
            "standalone_prices": standalone,
            "extended_assoc_rules": rules[:15],
            "extended_tree_paths": paths[:15]}
        walls[bname] = round(time.time() - t0, 1)
        print("basis done:", bname, "wall", walls[bname], flush=True)

    out["walls_s"] = walls
    Path(args.out_json).write_text(json.dumps(out, indent=1))
    print("DONE")


if __name__ == "__main__":
    main()
