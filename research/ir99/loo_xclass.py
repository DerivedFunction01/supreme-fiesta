#!/usr/bin/env python3
"""Whole-rule LOO prune pricing, cross-class (v318-v319
lag line local equivalent).

Per class (EQ/CP/FX/CR): the rule set is the class's
counts phrases (canonical, counts frame surface variants
folded by prefix strip); the composed face is the UNION
of the class's phrase doc sets over the drawn face,
priced against the class gold. Each phrase is dropped
in turn (exact LOO) and the face re-priced: a phrase is
a pure-Pareto prune when its removal loses 0 TP and
drops >= 1 FP on ALL, with DEV/OOS faces carried.
IR's whole-rule LOO stands priced separately
(loo_prune.py, 8-record prune set, zero movement) and
is cited, not re-run.
"""
import hashlib
import json
import os
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def face(claims, ga):
    out = {}
    for part in ("DEV", "OOS", "ALL"):
        s = claims if part == "ALL" else {d for d in claims if split(d) == part}
        g = ga if part == "ALL" else {d for d in ga if split(d) == part}
        tp, fp = len(s & g), len(s - g)
        out[part] = {"tp": tp, "fp": fp,
                     "P": round(tp / (tp + fp), 4) if tp + fp else None,
                     "R": round(tp / len(g), 4) if g else None}
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ff = json.load(open(f"{R}/fn_features.json"))
    drawn = set(ff["drawn"])
    counts = json.load(open(f"{R}/counts-merged-full-frame-20261215.json"))["docs"]
    cin = json.load(open(f"{R}/counts-input-20261214.json"))
    phrase_class = {e["phrase"]: e["class"] for e in cin["class_phrases"]}
    variants = defaultdict(set)
    for doc, phrases in counts.items():
        for ph in phrases:
            variants[ph.split("|")[-1]].add(doc)
    phrase_docs = {}
    for ph in phrase_class:
        docs = set()
        for v, ds in variants.items():
            if v == ph or v.startswith(ph + " ") or v.endswith(" " + ph):
                docs |= ds
        phrase_docs[ph] = docs & drawn
    out = {"basis": "cross-class whole-rule LOO over counts phrase rule sets, union face, drawn frame"}
    for cls in ("eq", "cp", "fx", "cr"):
        gold = json.load(open(f"{R}/gold_{cls}.json"))
        ga = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
        phs = [p for p, c in phrase_class.items() if c == cls]
        union = set().union(*[phrase_docs[p] for p in phs]) if phs else set()
        base = face(union, ga)
        prunes, priced = [], 0
        for ph in phs:
            rest = set().union(*[phrase_docs[p] for p in phs if p != ph]) if len(phs) > 1 else set()
            f = face(rest, ga)
            priced += 1
            if f["ALL"]["tp"] == base["ALL"]["tp"] and f["ALL"]["fp"] < base["ALL"]["fp"]:
                prunes.append({"phrase": ph, "fp_dropped": base["ALL"]["fp"] - f["ALL"]["fp"],
                               "after": f})
        out[cls] = {"n_rules": len(phs), "base": base, "loo_priced": priced,
                    "pure_pareto_prunes": prunes}
        print(cls, "rules", len(phs), "base ALL", base["ALL"], "| prunes:", len(prunes), flush=True)
    json.dump(out, open(os.path.join(here, "loo-xclass-20261217.json"), "w"), indent=1)
    print("saved loo-xclass-20261217.json", flush=True)


if __name__ == "__main__":
    main()
