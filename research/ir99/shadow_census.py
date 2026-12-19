#!/usr/bin/env python3
"""Check 9(d) equivalent: duplicate / width-ladder shadow
census over our rule module (v293-v295 lag line).

Module: the fireable battery (d1-d4). Duplicate key:
(frozenset of leaf-pattern ids, era branches) — the
fork's (pos, era_max). Width-ladder shadows: records on
the same form stem whose expressions differ only in
NEAR widths, with doc-set inclusion on the drawn face
(fn_features). Every candidate removal is LOO-priced
against the composed face (the struck gated set) on
DEV/OOS/ALL before it is proposed; proposals are priced
candidates for the decision layer, nothing is cut here.
"""
import hashlib
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def ekey(rec):
    base = rec.rsplit("--", 1)[0] if "--" in rec else rec
    if "::" in base:
        h, v = base.split("::", 1)
        return h + "::" + v.replace("_", "-")
    return base


def widths_of(expr):
    return tuple(int(n) for n in re.findall(r"NEAR\((\d+)\)", expr or ""))


def stem_of(expr):
    return re.sub(r"NEAR\(\d+\)", "NEAR(*)", expr or "")


def main():
    here = os.path.dirname(os.path.abspath(__file__))

    def beside(name, fallback):
        p = os.path.join(here, name)
        return p if os.path.exists(p) else fallback

    gold = json.load(open(beside("gold_ir.json", f"{R}/gold_ir.json")))
    ff = json.load(open(beside("fn_features.json", f"{R}/fn_features.json")))
    drawn = set(ff["drawn"])
    gold_active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    comp = json.load(open(beside("composition-claimed-20261213.json",
                                 f"{R}/composition-claimed-20261213.json")))
    gated = set(comp["gated"])
    rec_docs = defaultdict(set)
    for doc, recs in ff["doc_records"].items():
        for r in recs:
            rec_docs[ekey(r)].add(doc)

    entries = {}
    for name in ("d1", "d2", "d3", "d4"):
        data = json.load(open(beside(f"fireable/{name}.json",
                                     f"{R}/fireable/{name}.json")))
        ents = data if isinstance(data, list) else data["records"]
        for e in ents:
            key = e["form_id"] + ("::" + e["variant"].replace("_", "-")
                                  if e.get("variant") else "")
            entries[key] = e
    print("battery entries:", len(entries), flush=True)

    def score(c, part):
        sel = c if part == "ALL" else {d for d in c if split(d) == part}
        ga = gold_active if part == "ALL" else {d for d in gold_active if split(d) == part}
        tp = len(sel & ga); fp = len(sel - ga); fn = len(ga - sel)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    base = {p: score(gated, p) for p in ("DEV", "OOS", "ALL")}

    def loo(rec):
        docs = rec_docs.get(rec, set())
        unique = {d for d in docs if d in gated
                  and all(d not in rec_docs.get(o, set())
                          for o in rec_docs if o != rec)}
        after = gated - unique
        return {"unique_docs": len(unique),
                "after": {p: score(after, p) for p in ("DEV", "OOS", "ALL")}}

    # exact duplicates on (leaf signature, era branches)
    sig = {}
    for key, e in entries.items():
        lp = e.get("leaf_patterns") or {}
        leaves = frozenset(lp.keys()) if isinstance(lp, dict) else frozenset(lp)
        era = e.get("era_branches") or e.get("branch") or ""
        sig.setdefault((leaves, str(era)), []).append(key)
    dup_groups = []
    for (leaves, era), keys in sig.items():
        if len(keys) > 1:
            dup_groups.append({"keys": sorted(keys),
                               "loo_of_copies": {k: loo(k) for k in sorted(keys)[1:]}})
    print("duplicate groups:", len(dup_groups), flush=True)

    # width-ladder shadows: same stem, widths differ,
    # narrower doc set included in the wider's
    by_stem = defaultdict(list)
    for key, e in entries.items():
        by_stem[(e["form_id"], stem_of(e.get("expression")))].append(key)
    shadows = []
    for (fid, stem), keys in by_stem.items():
        if len(keys) < 2:
            continue
        for a in keys:
            for b in keys:
                if a == b:
                    continue
                wa, wb = widths_of(entries[a].get("expression")), widths_of(entries[b].get("expression"))
                if not wa or wa == wb:
                    continue
                da, db = rec_docs.get(a, set()), rec_docs.get(b, set())
                if da and da <= db:
                    shadows.append({"shadow": a, "dominating": b,
                                    "widths": [wa, wb],
                                    "docs": [len(da), len(db)],
                                    "loo": loo(a)})
    print("shadow pairs:", len(shadows), flush=True)

    out = {"basis": "duplicates keyed on (leaf-pattern signature, era "
                    "branches); shadows = same form stem, NEAR-width-only "
                    "expression difference, drawn-face doc-set inclusion; "
                    "every candidate LOO-priced against the composed face",
           "base": base, "duplicate_groups": dup_groups, "shadows": shadows}
    json.dump(out, open(os.path.join(here, "shadow-census-20261217.json"), "w"),
              indent=1)
    print("saved shadow-census-20261217.json", flush=True)


if __name__ == "__main__":
    main()
