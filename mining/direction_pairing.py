#!/usr/bin/env python3
"""Direction-pairing pass 1 (lane 03, 2026-11-29).

Prices the ORDER itself on one priced basis per class, under the
shared harness (stratified derivation/pricing split; stages are
built on the derivation half and priced on the pricing half):

  order (a) recall-first, as it stands:
    harvest (>= 1 class battery leaf) -> cascade (the class's
    surviving combination) -> strips (priced context phrases)
  order (b) precision-first, from the dispositioned deltas:
    P1 obligatory-artifact patterns (notional + fair-value
    artifact leaves, or an AOCI-derivative leaf) -> P3
    seed-and-expand (derivation-half verified specimens as seeds;
    expansion = characteristic-profile match or same-filer
    adjacent-year neighbour) -> cascade with longitudinal
    features admitted (combination-plus surviving rules) ->
    strips in noise-matrix order (the class's priced context
    rates order the strips; the prior orders, never evidences).

Per stage per order: pool in/out, keepers, false mass,
surviving-pool precision, wall seconds. Adoption follows the
prices; this pass recommends nothing by itself.

    direction_pairing.py --knowns K --db-pre DB --leaves-py L
        --nonuse-data N --out-json O
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import bakeoff_pass2 as bp          # noqa: E402
import extraction_pipeline as pl    # noqa: E402

CONTEXT_PHRASES = [p for p, _home, kind in bp.PASS1_CANDIDATES
                   if kind == "context"]


def stage_metrics(pool, units, target):
    keepers = sum(1 for i in pool if units[i]["state"] == target)
    return {"pool": len(pool), "keepers": keepers,
            "false_mass": len(pool) - keepers,
            "precision": round(keepers / len(pool), 3) if pool else None}


def rule_fires(rule_items, unit_fires):
    return set(rule_items) <= unit_fires


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--nonuse-data", default="")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    units, _ = bp.load_units(args.knowns, args.db_pre, keep_toks=True)
    bases = bp.make_bases(units)
    firing = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)
    leaf_ids = sorted({lid for s in firing.values() for lid in s})
    artifact_notional = [l for l in leaf_ids if "notional" in l]
    artifact_fv = [l for l in leaf_ids
                   if re.search(r"fair_value|_fv|fairvalue", l)]
    artifact_aoci = [l for l in leaf_ids if "aoci" in l]
    longit = pl.longitudinal_features(units, firing)

    frame = {}
    if args.nonuse_data:
        nu = json.loads(Path(args.nonuse_data).read_text())
        frame = {cls: sorted(nu[cls]["ngrams"].keys()) for cls in nu}

    out = {"artifact_leaves": {"notional": artifact_notional,
                               "fair_value": artifact_fv,
                               "aoci": artifact_aoci},
           "bases": {}}
    for bname, basis in bases.items():
        bu, target = basis["units"], basis["target"]
        cls = bname.split("-")[1]
        der, pri = bp.split_basis(bu, target)
        uf = [set(firing.get(u["accession"], [])) for u in bu]
        combos = bp.leg_combinations(bname, basis, firing)
        surv_rules = [r["leaves"] for r in combos["assoc_rules"]
                      if r["survives"]]
        surv_paths = [[(c["leaf"], c["fires"]) for c in p["conditions"]]
                      for p in combos["tree_paths"] if p["survives"]]
        # combination-plus rules (longitudinal admitted) for order (b)
        ranking_proxy = {bname: {"methods": {}}}
        plus = pl.leg_combination_plus({bname: basis}, firing,
                                       ranking_proxy, frame, units)
        plus_rules = [r["features"] for r in
                      plus[bname]["assoc_rules"] if r["survives"]]
        ext = pl.extended_feature_sets(bname, basis, firing,
                                       ranking_proxy, frame, longit)
        # context strip phrases priced on this basis's pricing half:
        # noise prior = context-phrase false-side rate per phrase
        strip_rates = {}
        for ph in CONTEXT_PHRASES:
            toks = tuple(ph.split())
            hits = [i for i in pri if bp.phrase_fires(bu[i], toks)]
            if hits:
                strip_rates[ph] = round(
                    sum(1 for i in hits if bu[i]["state"] != target)
                    / len(hits), 3)
        strips_ordered = sorted(strip_rates, key=lambda p: -strip_rates[p])

        def harvest(i):
            return any(l.startswith(f"{cls}.") for l in uf[i])

        def cascade(i, plus_ok=False):
            if any(rule_fires(r, uf[i]) for r in surv_rules):
                return True
            if any(all(((leaf in uf[i]) == want) for leaf, want in path)
                   for path in surv_paths if path):
                return True
            if plus_ok and any(rule_fires(set(r), ext[i])
                               for r in plus_rules):
                return True
            return False

        def stripped(i, ordered):
            return any(bp.phrase_fires(bu[i], tuple(ph.split()))
                       for ph in ordered)

        def p1(i):
            f = uf[i]
            return bool((set(artifact_notional) & f)
                        and (set(artifact_fv) & f)) or \
                bool(set(artifact_aoci) & f)

        seeds = [i for i in der if bu[i]["state"] == target]
        profile = []
        if seeds:
            from collections import Counter
            cnt = Counter()
            for i in seeds:
                cnt.update(uf[i])
            profile = [l for l, c in cnt.items()
                       if c >= max(2, 0.4 * len(seeds))]
        seed_keys = {(bu[i]["cik"], bu[i]["fy"]) for i in seeds}

        def p3(i):
            if profile:
                need = max(2, int(0.5 * len(profile)))
                if sum(1 for l in profile if l in uf[i]) >= need:
                    return True
            return any((bu[i]["cik"], bu[i]["fy"] + d) in seed_keys
                       for d in (-1, 1))

        def run_order(order):
            pool = list(pri)
            stages = [{"stage": "pool", **stage_metrics(pool, bu, target),
                       "wall_s": 0.0}]
            for name, fn in order:
                t0 = time.time()
                pool = [i for i in pool if fn(i)]
                stages.append({"stage": name,
                               **stage_metrics(pool, bu, target),
                               "wall_s": round(time.time() - t0, 2)})
            return stages

        stages_a = run_order([
            ("harvest", harvest),
            ("cascade", cascade),
            ("strips", lambda i: not stripped(i, strips_ordered)),
        ])
        stages_b = run_order([
            ("p1_artifacts", p1),
            ("p3_seed_expand", p3),
            ("cascade_plus", lambda i: cascade(i, plus_ok=True)),
            ("strips_noise_ordered",
             lambda i: not stripped(i, strips_ordered)),
        ])
        out["bases"][bname] = {
            "target": target, "pricing_units": len(pri),
            "strip_noise_prior": strip_rates,
            "seed_profile": profile,
            "order_a_recall_first": stages_a,
            "order_b_precision_first": stages_b}
        print("basis done:", bname, flush=True)

    Path(args.out_json).write_text(json.dumps(out, indent=1))
    print("DONE")


if __name__ == "__main__":
    main()
