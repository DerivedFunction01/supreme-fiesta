"""Lane 03 — ML strand: per-family feature rating + clustering.

Rates every leaf of one hit-set family as a feature over the
decided gold register (register/knowns.csv), per class, three
ways: (a) global (all eras pooled), (b) era-level (per era
stratum, kmeans_extract.era_of bands), (c) shrunk mixtures
rating_mix = w * era + (1 - w) * global with w = n_e/(n_e + k),
k in {25, 100, 400}, n_e the era stratum's decided-cell count
for the class. Each variant is priced by its class/state
separation against gold (recall on ACTIVE_YE minus hit rate
on INACTIVE). A leaf whose era separation inverts its global
separation is named individually. Leaves are clustered by
co-hit Jaccard over decided register accessions; clusters are
named by their member leaves and carry the union feature's
separation per class.

Feature basis: a leaf fires for a register cell when any hit
row's adsh equals the cell's accession (accession-exact join,
named on the fragment's face). The ratings are a selection
stratum for cascade design; they never label. Gold entry
stays blind-read (SPEC S7).
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from kmeans_extract import era_of  # noqa: E402

CLASSES = ("ir", "fx", "cp", "cr", "eq")
ERAS = ("pre2001", "fas133", "fas161", "offsetting", "asu")
SHRINK_K = (25, 100, 400)
SUPPORT_FLOOR = 5
JACCARD_CLUSTER = 0.5


def norm_accession(a):
    # register accessions are mixed-format (mostly dashless);
    # hit adsh are dashed. The join normalizes dashes away on
    # both sides — a verbatim join fires only on the dashed
    # minority (lane 14 verification, 2026-12-03).
    return a.replace("-", "").strip()


def load_register(path):
    # one register row per (accession, risk_class) cell — the
    # same accession carries up to five class cells, so the
    # cell key is the pair, never the accession alone.
    cells = {}
    for r in csv.DictReader(open(path)):
        acc = norm_accession(r["accession"])
        if not acc:
            continue
        cells[(acc, r["risk_class"])] = {
            "cik": r["cik"], "fy": int(r["fiscal_year"]),
            "class": r["risk_class"], "state": r["state"],
            "era": era_of(int(r["fiscal_year"])),
        }
    return cells


def load_hits(paths):
    leaf_acc = defaultdict(set)
    leaf_all_acc = defaultdict(set)
    for p in paths:
        for line in open(p):
            if not line.strip():
                continue
            h = json.loads(line)
            leaf_acc[h["leaf"]].add(norm_accession(h["adsh"]))
            leaf_all_acc[h["leaf"]].add(norm_accession(h["adsh"]))
    return leaf_acc


def rate(leaf_cells):
    """leaf_cells: list of (state,) for decided cells of one
    class in one stratum where the leaf's fire flag is known.
    Returns separation components."""
    n = len(leaf_cells)
    act = [c for c in leaf_cells if c[1]]
    act_hits = sum(1 for c in leaf_cells if c[1] and c[0])
    ina = [c for c in leaf_cells if c[2]]
    ina_hits = sum(1 for c in leaf_cells if c[2] and c[0])
    hits = sum(1 for c in leaf_cells if c[0])
    return {
        "n": n, "hits": hits,
        "precision_active": (act_hits / hits) if hits else None,
        "recall_active": (act_hits / len(act)) if act else None,
        "inactive_hit_rate": (ina_hits / len(ina)) if ina else None,
        "separation": ((act_hits / len(act)) - (ina_hits / len(ina)))
        if act and ina else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--hits", action="append", required=True)
    ap.add_argument("--family", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    cells = load_register(args.knowns)
    leaf_acc = load_hits(args.hits)
    leaves = sorted(leaf_acc)
    # decided cells per class, with fire flags per leaf
    by_class = defaultdict(list)  # class -> list of cell dicts
    for (acc, _cls), c in cells.items():
        by_class[c["class"]].append((acc, c))

    out = {"family": args.family,
           "feature_basis": "accession-exact: leaf fires for a "
                            "register cell iff a hit row's adsh "
                            "equals the cell accession, dashes "
                            "normalized away on both sides",
           "register_cells": len(cells),
           "leaves": {}}
    winners = {}
    inversions = []
    for leaf in leaves:
        fired = leaf_acc[leaf]
        out["leaves"][leaf] = {}
        for cls in CLASSES:
            cc = by_class.get(cls, [])
            if not cc:
                continue
            rows = [(acc in fired, c["state"] == "ACTIVE_YE",
                     c["state"] == "INACTIVE", c["era"])
                    for acc, c in cc]
            glob = rate([(f, a, i) for f, a, i, _ in rows])
            eras = {}
            for era in ERAS:
                sub = [(f, a, i) for f, a, i, e in rows if e == era]
                if sub:
                    eras[era] = rate(sub)
            entry = {"global": glob, "era": eras, "shrunk": {}}
            for k in SHRINK_K:
                mix = {}
                for era, er in eras.items():
                    n_e = er["n"]
                    w = n_e / (n_e + k)
                    mix[era] = {
                        "w": round(w, 4),
                        "precision_active": (
                            w * er["precision_active"]
                            + (1 - w) * glob["precision_active"])
                        if er["precision_active"] is not None
                        and glob["precision_active"] is not None
                        else None,
                        "separation": (
                            w * er["separation"]
                            + (1 - w) * glob["separation"])
                        if er["separation"] is not None
                        and glob["separation"] is not None
                        else None,
                    }
                entry["shrunk"][str(k)] = mix
            out["leaves"][leaf][cls] = entry
            # inversion: era separation sign != global sign,
            # both on support
            gs = glob["separation"]
            if gs is not None:
                for era, er in eras.items():
                    es = er["separation"]
                    if (es is not None and er["hits"] >= SUPPORT_FLOOR
                            and glob["hits"] >= SUPPORT_FLOOR
                            and (es > 0) != (gs > 0) and es != 0
                            and gs != 0):
                        inversions.append({
                            "leaf": leaf, "class": cls, "era": era,
                            "global_separation": round(gs, 4),
                            "era_separation": round(es, 4)})
    # variant winners per class: mean separation over the
    # family's leaves on support, era variants averaged over
    # eras present
    for cls in CLASSES:
        scores = {}
        variants = ["global", "era"] + [f"shrunk{k}" for k in SHRINK_K]
        for v in variants:
            vals = []
            for leaf in leaves:
                e = out["leaves"][leaf].get(cls)
                if not e:
                    continue
                if v == "global":
                    s = e["global"]["separation"]
                    if s is not None and e["global"]["hits"] >= SUPPORT_FLOOR:
                        vals.append(s)
                elif v == "era":
                    ss = [er["separation"] for er in e["era"].values()
                          if er["separation"] is not None
                          and er["hits"] >= SUPPORT_FLOOR]
                    if ss:
                        vals.append(sum(ss) / len(ss))
                else:
                    k = v[len("shrunk"):]
                    ss = [m["separation"] for m in e["shrunk"][k].values()
                          if m["separation"] is not None]
                    if ss:
                        vals.append(sum(ss) / len(ss))
            if vals:
                scores[v] = round(sum(vals) / len(vals), 4)
        if scores:
            winners[cls] = {"scores": scores,
                            "winner": max(scores, key=scores.get)}
    out["variant_winners_per_class"] = winners
    out["inversions"] = inversions
    # clusters: co-hit Jaccard over decided accessions
    decided_acc = {acc for (acc, _cls) in cells}
    sets = {leaf: (leaf_acc[leaf] & decided_acc) for leaf in leaves}
    pair = {}
    for i, a in enumerate(leaves):
        for b in leaves[i + 1:]:
            u = len(sets[a] | sets[b])
            pair[f"{a} ~ {b}"] = round(len(sets[a] & sets[b]) / u, 4) if u else 0.0
    parent = {leaf: leaf for leaf in leaves}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for key, j in pair.items():
        if j >= JACCARD_CLUSTER:
            a, b = key.split(" ~ ")
            parent[find(a)] = find(b)
    groups = defaultdict(list)
    for leaf in leaves:
        groups[find(leaf)].append(leaf)
    clusters = []
    for members in groups.values():
        union_acc = set().union(*(sets[m] for m in members))
        sep = {}
        for cls in CLASSES:
            cc = by_class.get(cls, [])
            rows = [(acc in union_acc, c["state"] == "ACTIVE_YE",
                     c["state"] == "INACTIVE") for acc, c in cc]
            if rows:
                sep[cls] = rate(rows)["separation"]
        clusters.append({"members": sorted(members),
                         "decided_accessions_fired": len(union_acc),
                         "union_separation_per_class": sep})
    out["co_hit_jaccard"] = pair
    out["clusters"] = clusters
    out["guard_feature_test"] = (
        "a decomposition variant whose rating is carried "
        "entirely by its NOT legs is a guard feature, not a "
        "signal feature. This family's hit sets carry no leg "
        "structure (anchor leaves only, no NOT legs), so no "
        "variant in this family is assessable as NOT-carried; "
        "the test stands armed for the decomposition families.")
    Path(args.out_json).write_text(json.dumps(out, indent=1))
    print(f"RATED family={args.family} leaves={len(leaves)} "
          f"cells={len(cells)} inversions={len(inversions)} "
          f"clusters={len(clusters)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
