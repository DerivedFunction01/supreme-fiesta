#!/usr/bin/env python3
"""Gen2 per-release delta + Gate 11 diff-blame
(lag commission 2026-12-18, fork v405-v406 re-derived).

The fork's failure: its self-reported gen2 face stood
flat while the live probe had dropped -2 (IR, CR);
only diff-blame caught it. Local form: per-class x
per-archetype ACTIVE-fire counts recomputed from the
probe records for every release face we hold (pre,
venue-pre, post, venue-post), consecutive deltas
tabulated, and any per-class archetype DROP between
consecutive faces fails loudly unless it carries a
named cause in CAUSES. Self-reported faces are never
read.

Usage: gen2_diff_blame.py [--out PATH]; exit 1 on an
unnamed drop.
"""
import json
import os
import sys

S = "/home/hatch/workspace/gen2-fy-scratch/step5"
FACES = ("pre", "venue-pre", "post", "venue-post")
CLASSES = ("ir", "fx", "cp", "cr", "eq")
FAMS = ("POS", "DES", "ACT")
# Named causes for legitimate drops, keyed
# (from_face, to_face, class, family). Empty today:
# no drop on our faces is expected or excused.
CAUSES = {}


def counts(name):
    probes = json.load(open(f"{S}/{name}.json"))["probes"]
    gen = [p for p in probes if "states" in p]
    out = {}
    for c in CLASSES:
        act = [p for p in gen if p["states"][c] == "ACTIVE_YE"]
        for f in FAMS:
            out[(c, f)] = sum(1 for p in act if p["fires"][c][f])
    return out, len(gen)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "ga-stage/gen2-diff-blame-20261218.json")
    args = ap.parse_args()
    faces = {}
    for name in FACES:
        faces[name], n = counts(name)
    drops = []
    deltas = []
    for a, b in zip(FACES, FACES[1:]):
        for c in CLASSES:
            for f in FAMS:
                d = faces[b][(c, f)] - faces[a][(c, f)]
                if d != 0:
                    deltas.append({"from": a, "to": b, "class": c,
                                   "family": f, "delta": d,
                                   "from_n": faces[a][(c, f)],
                                   "to_n": faces[b][(c, f)]})
                if d < 0 and (a, b, c, f) not in CAUSES:
                    drops.append({"from": a, "to": b, "class": c,
                                  "family": f, "delta": d})
    face_totals = {}
    for name in FACES:
        face_totals[name] = sum(1 for v in faces[name].values() if v > 0)
    result = {"basis": "per-class x archetype ACTIVE-fire counts "
                       "recomputed from probe records per release "
                       "face; consecutive deltas; any drop without "
                       "a named cause in CAUSES fails loudly",
              "face_totals_firing_archetypes": face_totals,
              "deltas": deltas,
              "unnamed_drops": drops,
              "verdict": "clean" if not drops else "defect"}
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(result, open(args.out, "w"), indent=1)
    print("firing archetypes per face:", face_totals)
    print("nonzero deltas:", len(deltas),
          "| unnamed drops:", len(drops))
    for d in drops:
        print("  DROP", d)
    print("verdict:", result["verdict"])
    print("saved", args.out)
    sys.exit(0 if not drops else 1)


if __name__ == "__main__":
    main()
