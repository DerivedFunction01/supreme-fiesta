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

PRIMARY OBJECT (owner amendment, 2026-11-30): the
positional profile — for each anchor occurrence, the
word distribution BY OFFSET (-w..-1, +1..+w), split
ACTIVE vs INACTIVE. A word concentrated at one offset
is construction material; a word smeared across offsets
is ambient prose. The n-gram candidates and the gap
distributions derive from the profile — contiguous
phrases read off adjacent-offset concentration,
interruptions off the wider-offset mass, the lock off
yr0000's and the present-usage words' offsets — and
each annotated candidate cites the profile as its basis
(its tokens' offsets relative to the anchor and each
token's concentration at that offset).

STREAM NORMALIZATION (owner direction, 2026-11-30):
the counter runs over the stream normalized for years,
numbers, and dollars — years to yr0000
(reference-year-relative, the standing form), dollar
amounts to amt0000 under the settled recognizer, plain
numbers to num0000 — with zero literal 0 in every kind.
The number mapping is applied in this instrument only,
so no settled normalized price elsewhere is re-based.
Dollar coverage, stated on the account: the recognizer
claims $-figures in comma/decimal forms, accounting
parens, scale-digit forms, and $ + number + scale-word
compounds (million/billion) as one span; the unclaimed
miss class is word-form amounts ('several million'
forms — 72 of 80 scale-word contexts unclaimed at the
recognizer's price). Scope: this is the mining route's
stream only; the decision stage reads raw text (R-S2)
and no stage price is re-based on normalized spans.

Output routes to lane 04 (level-1 set authoring) and
lane 13's intake. Counts only; nothing here decides
usage.

CROSS-CLASS FORM (owner direction, 2026-11-30): the
instrument is generic — substitute the class's
instrument/subject anchor set for the ir swap anchor
and the same construction yields that class's candidate
structure. The anchor set per class derives from the
battery at long_phrase_miner.class_anchor_tokens (its
home), inflected into this stream's token forms. The
ir pass above is the --class ir instance with the
swap-only anchor the commission named; the cross-class
runs carry the class's full anchor set.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from collections import Counter, defaultdict

import kmeans_extract as km
from long_phrase_miner import class_anchor_tokens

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


NUM_RE = __import__("re").compile(r"^\d+(\.\d+)?$")


def num_map(tok):
    """Plain numbers to num0000; zero stays literal 0
    (owner direction, 2026-11-30). Applied in this
    instrument's stream only."""
    if NUM_RE.match(tok):
        return "0" if float(tok) == 0.0 else "num0000"
    return tok


def load_units(knowns_path, db_path, cls):
    rows = [r for r in csv.DictReader(open(knowns_path))
            if r["risk_class"] == cls
            and r["state"] in ("ACTIVE_YE", "INACTIVE")]
    cache = {}
    units = []
    for r in rows:
        text = km.body_text(db_path, r["accession"], cache)
        if text is None:
            continue
        fy = int(r["fiscal_year"])
        toks = [num_map(km.inflect_light(t))
                for t in km.tokenize_normalized(text, fy)]
        units.append({"accession": r["accession"], "fy": fy,
                      "era": km.era_of(fy), "state": r["state"],
                      "toks": toks})
    return units


def attributes(gram, cls, anchor_set):
    s = set(gram)
    anchor_tok = next(t for t in gram if t in anchor_set)
    attrs = [f"class:{cls}", f"anchor:{anchor_tok}"]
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
    ap.add_argument("--class", dest="cls", default="ir")
    ap.add_argument("--leaves-py")
    ap.add_argument("--min-active-docs", type=int, default=3)
    ap.add_argument("--top-pairs", type=int, default=40)
    args = ap.parse_args()
    t0 = time.time()

    if args.cls == "ir" and not args.leaves_py:
        anchor_set = {"swap"}  # the ir pass's named anchor
    else:
        raw = class_anchor_tokens(args.leaves_py)[args.cls]
        anchor_set = {km.inflect_light(t) for t in raw}
    anchor_occ_by_token = Counter()

    units = []
    for db in (args.db_pre, args.db_post):
        units += load_units(args.knowns, db, args.cls)
    pops = Counter((u["era"], u["state"]) for u in units)
    stream_stats = Counter()
    for u in units:
        stream_stats.update(
            t for t in u["toks"]
            if t in ("yr0000", "amt0000", "num0000", "0"))

    # (a) contiguous n-grams containing the anchor
    gram_occ = defaultdict(Counter)    # (era,state) -> gram -> occ
    gram_docs = defaultdict(lambda: defaultdict(set))
    gram_lock = defaultdict(Counter)   # (era,state) -> gram -> locked occ
    # (b) anchor x frame pairs by distance
    pair_occ = defaultdict(Counter)    # (era,state) -> (frame,d) -> occ
    pair_docs = defaultdict(lambda: defaultdict(set))
    interruptions = defaultdict(Counter)  # (frame,d) -> between-seq -> occ
    # PRIMARY: the positional profile — word counts by
    # offset around each anchor occurrence, per population
    profile_occ = defaultdict(lambda: defaultdict(Counter))
    profile_anchor_occ = Counter()     # (era,state) -> anchor occ
    for u in units:
        key = (u["era"], u["state"])
        toks = u["toks"]
        anchors = [i for i, t in enumerate(toks)
                   if t in anchor_set]
        for p in anchors:
            anchor_occ_by_token[toks[p]] += 1
        for p in anchors:
            profile_anchor_occ[key] += 1
            for d in range(-WINDOW, WINDOW + 1):
                if d == 0:
                    continue
                j = p + d
                if 0 <= j < len(toks):
                    profile_occ[key][d][toks[j]] += 1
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

    # profile emission: per population, per offset the top
    # words; per word its dominant offset + concentration
    profile_out = {}
    token_totals = {}
    for key in sorted(profile_occ):
        ek = f"{key[0]}/{key[1]}"
        totals = Counter()
        for d, ctr in profile_occ[key].items():
            totals.update(ctr)
        token_totals[key] = totals
        conc = []
        for tok, tot in totals.most_common(60):
            best_d, best_c = max(
                ((d, profile_occ[key][d].get(tok, 0))
                 for d in profile_occ[key]),
                key=lambda x: x[1])
            conc.append({"token": tok, "occ": tot,
                         "dominant_offset": best_d,
                         "concentration": round(best_c / tot, 4)
                         if tot else 0.0})
        profile_out[ek] = {
            "anchor_occurrences": profile_anchor_occ[key],
            "by_offset": {
                str(d): [{"token": t, "occ": c}
                         for t, c in profile_occ[key][d]
                         .most_common(25)]
                for d in sorted(profile_occ[key])},
            "word_concentration": conc,
        }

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
            aidx = next(i for i, t in enumerate(gram)
                        if t in anchor_set)
            basis = []
            for i, tok in enumerate(gram):
                d = i - aidx
                if d == 0:
                    continue
                tot = token_totals.get(ak, {}).get(tok, 0)
                at = profile_occ[ak][d].get(tok, 0) if ak in profile_occ else 0
                basis.append({
                    "token": tok, "offset": d,
                    "concentration_at_offset": round(at / tot, 4)
                    if tot else 0.0})
            candidates.append({
                "construction": " ".join(gram),
                "family": f"{args.cls} instruments",
                "era": era,
                "attributes_supplied": attributes(
                    gram, args.cls, anchor_set),
                "lock_slot": {
                    "kind": "year" if "yr0000" in gram else None,
                    "locked_share_active": round(
                        gram_lock[ak][gram] / occ_a, 4) if occ_a else 0.0,
                },
                "geometry": "contiguous",
                "profile_basis": basis,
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
    out = {"instrument": f"sliding-window counter pass 1 ({args.cls})",
           "anchor_set": sorted(anchor_set),
           "anchor_occurrences_by_token": dict(
               anchor_occ_by_token.most_common()),
           "window": WINDOW,
           "populations": {f"{e}/{s}": n for (e, s), n
                           in sorted(pops.items())},
           "stream": {
               "tokens": dict(stream_stats),
               "dollar_coverage": {
                   "claimed": "$-figures in comma/decimal "
                              "forms, accounting parens, "
                              "scale-digit forms, and "
                              "$ + number + scale-word "
                              "compounds as one span "
                              "(amt0000 tokens)",
                   "miss_class": "word-form amounts "
                                 "('several million' forms) "
                                 "unclaimed by design — 72 "
                                 "of 80 scale-word contexts "
                                 "at the recognizer's price"},
               "numbers": "plain numbers to num0000; zero "
                          "literal 0 in every kind"},
           "profile": profile_out,
           "candidates": candidates, "pairs": pair_rows,
           "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"units {len(units)} pops {out['populations']}")
    print(f"candidates {len(candidates)} pairs {len(pair_rows)} "
          f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
