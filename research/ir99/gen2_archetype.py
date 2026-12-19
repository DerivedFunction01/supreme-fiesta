#!/usr/bin/env python3
"""Gen2 archetype mining on our comparison face
(lag commission 2026-12-18, fork v397/v398 re-derived).

The fork directed itself to archetype mining and
multi-operator EQ/CR compound families, then did
neither. Local substrate: the gen2 Step 5 probe
records (160 probes; per probe, ground-truth states
for all five classes and per-class fires for the
three archetype families POS / DES / ACT, each the
{fy}-pinned form). Primary face: venue-post.json —
the venue-priced re-run, byte-identical in size to
the pre-check post.json and reproduced exactly, so
the comparison face is venue-confirmed. pre.json is
mined alongside as the as-authored (fy token absent)
comparison.

Mining: per class x family, fire counts on probes
where the class's ground-truth state is ACTIVE_YE
vs not; compound families per class — all unions and
intersections of the three predicates — priced as
classifiers for ACTIVE_YE (TP/FP/P/R over the probe
set). EQ and CR compounds are the commission's
focus; all classes are reported.

Usage: gen2_archetype.py [--out PATH]
"""
import itertools
import json
import os
from collections import Counter

S = "/home/hatch/workspace/gen2-fy-scratch/step5"
CLASSES = ("ir", "fx", "cp", "cr", "eq")
FAMS = ("POS", "DES", "ACT")


def mine(probes):
    # 16 of 160 records are generation refusals (error
    # records with no states/fires) — excluded, as in the
    # Step 5 record's denominators.
    probes = [p for p in probes if "states" in p]
    per = {}
    compounds = {}
    for c in CLASSES:
        act = [p for p in probes if p["states"][c] == "ACTIVE_YE"]
        non = [p for p in probes if p["states"][c] != "ACTIVE_YE"]
        per[c] = {}
        for f in FAMS:
            per[c][f] = {
                "fires_on_active": sum(1 for p in act
                                       if p["fires"][c][f]),
                "n_active": len(act),
                "fires_on_non": sum(1 for p in non
                                    if p["fires"][c][f]),
                "n_non": len(non)}
        compounds[c] = {}
        for k in (1, 2, 3):
            for combo in itertools.combinations(FAMS, k):
                for op in ("OR", "AND"):
                    if k == 1 and op == "AND":
                        continue
                    name = f"{op}({','.join(combo)})"
                    def fires(p, combo=combo, op=op):
                        vals = [p["fires"][c][f] for f in combo]
                        return any(vals) if op == "OR" else all(vals)
                    tp = sum(1 for p in act if fires(p))
                    fp = sum(1 for p in non if fires(p))
                    compounds[c][name] = {
                        "tp": tp, "fp": fp,
                        "P": round(tp / (tp + fp), 4) if tp + fp else None,
                        "R": round(tp / len(act), 4) if act else None}
    return per, compounds


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "ga-stage/gen2-archetype-20261218.json")
    args = ap.parse_args()
    post = json.load(open(f"{S}/venue-post.json"))
    pre = json.load(open(f"{S}/pre.json"))
    assert len(post["probes"]) == len(pre["probes"]) == 160  # incl. 16 refusals
    per_post, comp_post = mine(post["probes"])
    per_pre, _ = mine(pre["probes"])

    # archetypes dead on ACTIVE in both faces (never fire)
    dead = [f"{c}/{f}" for c in CLASSES for f in FAMS
            if per_post[c][f]["fires_on_active"] == 0
            and per_pre[c][f]["fires_on_active"] == 0]
    cured = [f"{c}/{f}" for c in CLASSES for f in FAMS
             if per_pre[c][f]["fires_on_active"] == 0
             and per_post[c][f]["fires_on_active"] > 0]
    result = {
        "basis": "archetype mining over the Step 5 probe records "
                 "(160 probes, venue-priced post-cure face primary; "
                 "venue outputs byte-size-identical to the pre-check "
                 "and reproduced exactly); compounds priced as "
                 "ACTIVE_YE classifiers per class on probe ground "
                 "truth; nothing adopted",
        "per_archetype_post": per_post,
        "per_archetype_pre": per_pre,
        "compounds_post": comp_post,
        "dead_both_faces": dead,
        "cured_by_fy_token": cured}
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(result, open(args.out, "w"), indent=1)
    print("dead on ACTIVE in both faces:", dead)
    print("cured by the fy token:", cured)
    for c in CLASSES:
        best = max(comp_post[c].items(),
                   key=lambda kv: (kv[1]["R"] or 0) * (kv[1]["P"] or 0))
        print(f"{c}: archetypes on ACTIVE "
              + " ".join(f"{f} {per_post[c][f]['fires_on_active']}/"
                         f"{per_post[c][f]['n_active']}" for f in FAMS)
              + f" | best compound {best[0]} P {best[1]['P']} "
                f"R {best[1]['R']}")
    for c in ("eq", "cr"):
        print(f"--- {c} compounds (post) ---")
        for name, v in sorted(comp_post[c].items(),
                              key=lambda kv: -(kv[1]["tp"])):
            print(f"  {name}: TP {v['tp']} FP {v['fp']} "
                  f"P {v['P']} R {v['R']}")
    print("saved", args.out)


if __name__ == "__main__":
    main()
