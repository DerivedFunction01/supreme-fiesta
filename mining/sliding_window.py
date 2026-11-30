#!/usr/bin/env python3
"""Sliding-window n-gram counter, first target ir swaps
(owner commission, 2026-11-30).

Over gold ir bodies (both fixture stores), on the
normalized, light-inflected stream (the prose corpus
pass's own pipeline), anchored on the swap token's
positions:

(a) contiguous n-grams (2-6) containing the anchor —
    the phrase candidates;
(b) windowed pairs, anchor x frame token by signed
    distance (+-20) — the gap distribution that prices
    the NEAR fallbacks and names the interruptions.

Counts run over BOTH populations — ACTIVE ir bodies and
the INACTIVE contrast — per era; the split is what
separates an assertion frame from a mention frame.
Candidates emit only anchor-compounded, in the annotated
inventory form (construction, family, attributes
supplied, lock slot, geometry). The yr0000 token makes
year-locked templates directly countable: the locked
share (yr0000 inside the construction or within 3 tokens
of its span) rides each construction alongside its raw
counts. Present-usage words are counted as the second
lock kind in the pair leg.

Output routes to lane 04 (level-1 set authoring) and
lane 13's intake. Counts only; nothing here decides
usage.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from collections import Counter, defaultdict

import kmeans_extract as km

ANCHOR = "swap"
WINDOW = 20
LOCK_NEAR = 3
FRAME_TOKENS = {
    "had", "hold", "held", "holding", "outstanding",
    "enter", "entered", "notional", "fair", "designated",
    "designate", "hedge", "hedges", "hedging", "currently",
    "now", "presently", "yr0000", "amt0000", "agreement",
    "agreements", "contract", "contracts", "position",
    "positions",
}
ACTIVITY = {"had", "hold", "held", "holding", "outstanding",
            "enter", "entered"}
DESIGNATION = {"designated", "designate", "hedge", "hedges",
               "hedging"}
QUANTITY = {"notional", "amt0000", "fair"}
LOCK_WORDS = {"now", "currently", "presently"}


def load_ir_units(knowns_path, db_path):
    rows = [r for r in csv.DictReader(open(knowns_path))
            if r["risk_class"] == "ir"
            and r["state"] in ("ACTIVE_YE", "INACTIVE")]
    cache = {}
    units = []
    for r in rows:
        text = km.body_text(db_path, r["accession"], cache)
        if text is None:
            continue
        fy = int(r["fiscal_year"])
        toks = [km.inflect_light(t)
                for t in km.tokenize_normalized(text, fy)]
        units.append({"accession": r["accession"], "fy": fy,
                      "era": km.era_of(fy), "state": r["state"],
                      "toks": toks})
    return units


def attributes(gram):
    s = set(gram)
    attrs = ["class:ir", "activity:swap-anchor"]
    if s & ACTIVITY:
        attrs.append("activity:assertion-verb")
    if s & DESIGNATION:
        attrs.append("designation")
    if s & QUANTITY:
        attrs.append("quantity")
    return attrs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--min-active-docs", type=int, default=3)
    ap.add_argument("--top-pairs", type=int, default=40)
    args = ap.parse_args()
    t0 = time.time()

    units = []
    for db in (args.db_pre, args.db_post):
        units += load_ir_units(args.knowns, db)
    pops = Counter((u["era"], u["state"]) for u in units)

    # (a) contiguous n-grams containing the anchor
    gram_occ = defaultdict(Counter)    # (era,state) -> gram -> occ
    gram_docs = defaultdict(lambda: defaultdict(set))
    gram_lock = defaultdict(Counter)   # (era,state) -> gram -> locked occ
    # (b) anchor x frame pairs by distance
    pair_occ = defaultdict(Counter)    # (era,state) -> (frame,d) -> occ
    pair_docs = defaultdict(lambda: defaultdict(set))
    interruptions = defaultdict(Counter)  # (frame,d) -> between-seq -> occ
    for u in units:
        key = (u["era"], u["state"])
        toks = u["toks"]
        anchors = [i for i, t in enumerate(toks) if t == ANCHOR]
        for p in anchors:
            for n in range(2, 7):
                for s in range(max(0, p - n + 1),
                               min(p + 1, len(toks) - n + 1)):
                    gram = tuple(toks[s:s + n])
                    gram_occ[key][gram] += 1
                    gram_docs[key][gram].add(u["accession"])
                    lo = max(0, s - LOCK_NEAR)
                    hi = min(len(toks), s + n + LOCK_NEAR)
                    if "yr0000" in toks[lo:hi]:
                        gram_lock[key][gram] += 1
            for d in range(-WINDOW, WINDOW + 1):
                if d == 0:
                    continue
                j = p + d
                if 0 <= j < len(toks) and toks[j] in FRAME_TOKENS:
                    frame = toks[j]
                    pair_occ[key][(frame, d)] += 1
                    pair_docs[key][(frame, d)].add(u["accession"])
                    if u["state"] == "ACTIVE_YE" and abs(d) >= 2:
                        between = tuple(toks[min(p, j) + 1:
                                             max(p, j)])
                        if 0 < len(between) <= 6:
                            interruptions[(frame, d)][between] += 1

    eras = sorted({e for e, _ in pops})
    candidates = []
    pair_rows = []
    for era in eras:
        ak = (era, "ACTIVE_YE")
        ik = (era, "INACTIVE")
        for gram, docs in gram_docs[ak].items():
            if len(docs) < args.min_active_docs:
                continue
            occ_a = gram_occ[ak][gram]
            candidates.append({
                "construction": " ".join(gram),
                "family": "ir swaps",
                "era": era,
                "attributes_supplied": attributes(gram),
                "lock_slot": {
                    "kind": "year" if "yr0000" in gram else None,
                    "locked_share_active": round(
                        gram_lock[ak][gram] / occ_a, 4) if occ_a else 0.0,
                },
                "geometry": "contiguous",
                "active_occ": occ_a, "active_docs": len(docs),
                "inactive_occ": gram_occ[ik].get(gram, 0),
                "inactive_docs": len(gram_docs[ik].get(gram, ())),
            })
        pc = Counter()
        for (frame, d), occ in pair_occ[ak].items():
            pc[(frame, d)] = occ
        for (frame, d), occ in pc.most_common(args.top_pairs):
            pair_rows.append({
                "era": era, "frame_token": frame, "distance": d,
                "active_occ": occ,
                "active_docs": len(pair_docs[ak][(frame, d)]),
                "inactive_occ": pair_occ[ik].get((frame, d), 0),
                "inactive_docs": len(pair_docs[ik].get((frame, d), ())),
                "lock_kind": ("year" if frame == "yr0000"
                              else "present-usage" if frame in LOCK_WORDS
                              else None),
                "top_interruptions": [
                    {"between": " ".join(b), "occ": c}
                    for b, c in interruptions[(frame, d)
                                               ].most_common(3)],
            })
    candidates.sort(key=lambda c: (-c["active_docs"], c["construction"]))
    out = {"instrument": "sliding-window counter pass 1 (ir swaps)",
           "anchor": ANCHOR, "window": WINDOW,
           "populations": {f"{e}/{s}": n for (e, s), n
                           in sorted(pops.items())},
           "candidates": candidates, "pairs": pair_rows,
           "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"units {len(units)} pops {out['populations']}")
    print(f"candidates {len(candidates)} pairs {len(pair_rows)} "
          f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
