#!/usr/bin/env python3
"""Direction-pairing pass 2 — tier-gated strips (external candidate
item 1).

Pass 1's finding 1: the strips stage destroyed every priced pool in
both orders. QUERY-TREE-PLAN's survival matrix states the immunity
the strips violated: bound-obligation evidence (the P1 artifact
form — notional + fair-value artifact leaves, or an AOCI-derivative
leaf) is not strippable by context phrases. The cure form priced
here: strips act only on mention-only units — units where P1 does
not fire (R_c \\ P_c) — and are blocked wherever P1 fires.

Both pass-1 orders run twice per basis, ungated (pass 1's form) and
gated, on identical inputs within the run; the comparison is the
stage accounts (pool in/out, keepers, false mass, precision) at the
strips stage and at the end of each order.

    direction_pairing_gated.py --knowns K --db-pre DB
        --leaves-py L --nonuse-data N --out-json O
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

    out = {"form": "direction-pairing pass 2: tier-gated strips vs "
                   "pass-1 ungated strips, same inputs within the run",
           "artifact_leaves": {"notional": artifact_notional,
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
        ranking_proxy = {bname: {"methods": {}}}
        plus = pl.leg_combination_plus({bname: basis}, firing,
                                       ranking_proxy, frame, units)
        plus_rules = [r["features"] for r in
                      plus[bname]["assoc_rules"] if r["survives"]]
        ext = pl.extended_feature_sets(bname, basis, firing,
                                       ranking_proxy, frame, longit)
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

        def strips_ungated(i):
            return not stripped(i, strips_ordered)

        def strips_gated(i):
            # tier gate: P1-firing units are immune; strips act
            # only on mention-only units (P1 does not fire).
            return p1(i) or not stripped(i, strips_ordered)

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

        entry = {"target": target, "pricing_units": len(pri),
                 "strip_noise_prior": strip_rates,
                 "seed_profile": profile,
                 "p1_firing_in_pricing_pool":
                     sum(1 for i in pri if p1(i))}
        entry["order_a_recall_first"] = run_order([
            ("harvest", harvest),
            ("cascade", cascade),
            ("strips", strips_ungated),
        ])
        entry["order_a_gated"] = run_order([
            ("harvest", harvest),
            ("cascade", cascade),
            ("strips_gated", strips_gated),
        ])
        entry["order_b_precision_first"] = run_order([
            ("p1_artifacts", p1),
            ("p3_seed_expand", p3),
            ("cascade_plus", lambda i: cascade(i, plus_ok=True)),
            ("strips_noise_ordered", strips_ungated),
        ])
        entry["order_b_gated"] = run_order([
            ("p1_artifacts", p1),
            ("p3_seed_expand", p3),
            ("cascade_plus", lambda i: cascade(i, plus_ok=True)),
            ("strips_gated", strips_gated),
        ])
        out["bases"][bname] = entry
        print("basis done:", bname, flush=True)

    Path(args.out_json).write_text(json.dumps(out, indent=1))
    print("DONE")


if __name__ == "__main__":
    main()
