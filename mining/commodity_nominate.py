#!/usr/bin/env python3
"""Corpus-mined commodity nominations — lane 03's leg of the
commodity-vocabulary generator (coordinator commission,
2026-12-01; lane 14 owns the generator's specification).

Mine both held fixture stores (pre-2001 + post-2001 bodies,
which are the gold register's filing texts in held form) for
candidate commodity names: a token or short phrase standing in
commodity position next to a derivative-type term (futures /
forwards / swaps / options / contracts, singulars included) —
the phrase immediately before the type term in the same
sentence ("crude oil futures", "natural gas swaps",
"gold options"), or immediately after a governing
preposition ("contracts for diesel", "futures on silver").

Every nomination carries specimen provenance: anchoring
sentence count, distinct-accession count, era split, and up
to three specimen sentences with their accessions. Candidates
whose head is a known non-commodity underlying (interest
rate, currency, credit, equity…) are flagged, not dropped —
the generator's owner decides the boundary; this leg reports
what the corpus uses.

The overlap against the standing 17-name hand list
(pricing/cp-anchor-set.md S.1 + the vocabulary intake's
cotton) is computed in the output: which of the 17 the corpus
nominates, and which corpus names fall outside the 17.
"""
import argparse
import json
import re
import sys
import time
from collections import defaultdict

from families.bootstrap import ensure_cwd_on_path  # noqa: E402
ensure_cwd_on_path()
from kmeans_extract import body_text  # noqa: E402
import sqlite3  # noqa: E402

TYPE_TERMS = {
    "future", "futures", "forward", "forwards", "swap", "swaps",
    "option", "options", "contract", "contracts",
}
# tokens that may sit between the name and the type term, or
# trim off a candidate's edges — function words and the
# generic frames, never name material.
TRIM = {
    "the", "a", "an", "and", "or", "of", "for", "on", "in",
    "to", "with", "certain", "various", "such", "these",
    "those", "its", "their", "our", "commodity", "commodities",
    "derivative", "derivatives", "entered", "enter", "using",
    "use", "used", "primarily", "including", "include",
    "related", "purchase", "sale", "sell", "buy", "trading",
    "financial", "physical", "cash", "settled", "exchange",
    "traded", "otc", "listed", "standardized", "customized",
}
# heads that mark a known non-commodity underlying; flagged in
# the output, still delivered.
NONCOMMODITY_HEADS = {
    "interest", "rate", "currency", "currencies", "foreign",
    "credit", "equity", "stock", "bond", "debt", "loan",
    "mortgage", "treasury", "libor", "sofr", "basis", "index",
    "inflation", "weather", "emission", "emissions", "carbon",
    "power",  # power is electricity-adjacent; lane 14 decides
}
HAND17 = [
    "crude oil", "natural gas", "heating oil", "gasoline",
    "gold", "silver", "copper", "aluminum", "corn", "wheat",
    "soybeans", "cattle", "coffee", "electricity", "coal",
    "propane", "cotton",
]
ALIASES = {
    "crude": "crude oil", "gas": "natural gas",
    "soybean": "soybeans", "aluminium": "aluminum",
    "oil": "crude oil",
}

TOKEN_RE = re.compile(r"[a-z][a-z\-']*|\d+(?:\.\d+)?")
SENT_RE = re.compile(r"[^.!?\n]+[.!?]")


def candidates_in_sentence(toks):
    """Yield (candidate, type_term) for each type term in the
    token stream: the 1–3 token phrase immediately left of the
    type term (trimmed), and the 1–2 token phrase after a
    governing preposition immediately right of it."""
    out = []
    for i, t in enumerate(toks):
        if t not in TYPE_TERMS:
            continue
        # left phrase
        left = []
        j = i - 1
        while j >= 0 and len(left) < 3:
            w = toks[j]
            if w in TRIM and left:
                break
            if w in TRIM or not w.isalpha():
                break
            left.append(w)
            j -= 1
        left.reverse()
        while left and left[0] in TRIM:
            left.pop(0)
        if left:
            out.append((" ".join(left), t))
            if len(left) > 1:
                out.append((left[-1], t))
        # right phrase after preposition
        if i + 2 < len(toks) and toks[i + 1] in ("for", "on"):
            right = []
            j = i + 2
            while j < len(toks) and len(right) < 2:
                w = toks[j]
                if not w.isalpha() or w in TRIM:
                    break
                right.append(w)
                j += 1
            if right:
                out.append((" ".join(right), t))
    return out


def mine_store(db_path, era_label, gold_accs):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    accs = [r[0] for r in con.execute(
        "SELECT accession FROM cases ORDER BY accession")]
    con.close()
    cache = {}
    cands = defaultdict(lambda: {
        "sentences": 0, "accessions": set(), "eras": set(),
        "gold": False, "specimens": [], "type_terms": set()})
    n_bodies = 0
    for acc in accs:
        text = body_text(db_path, acc, cache)
        cache.pop(acc, None)
        if not text:
            continue
        n_bodies += 1
        for sent in SENT_RE.findall(text):
            toks = TOKEN_RE.findall(sent.lower())
            if not any(t in TYPE_TERMS for t in toks):
                continue
            seen_here = set()
            for cand, tt in candidates_in_sentence(toks):
                if cand in seen_here:
                    continue
                seen_here.add(cand)
                c = cands[cand]
                c["sentences"] += 1
                c["accessions"].add(acc)
                c["eras"].add(era_label)
                c["type_terms"].add(tt)
                if acc in gold_accs:
                    c["gold"] = True
                if len(c["specimens"]) < 3:
                    s = " ".join(sent.split())
                    if all(sp["accession"] != acc
                           for sp in c["specimens"]):
                        c["specimens"].append(
                            {"accession": acc, "sentence": s[:400]})
    return cands, n_bodies


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--knowns", default="")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    gold_accs = set()
    if args.knowns:
        import csv
        gold_accs = {r["accession"] for r in
                     csv.DictReader(open(args.knowns))}

    t0 = time.time()
    merged = {}
    bodies = {}
    for db, era in ((args.db_pre, "pre2001"),
                    (args.db_post, "post2001")):
        cands, n = mine_store(db, era, gold_accs)
        bodies[era] = n
        for name, c in cands.items():
            m = merged.setdefault(name, {
                "sentences": 0, "accessions": set(), "eras": set(),
                "gold": False, "specimens": [], "type_terms": set()})
            m["sentences"] += c["sentences"]
            m["accessions"] |= c["accessions"]
            m["eras"] |= c["eras"]
            m["gold"] = m["gold"] or c["gold"]
            m["type_terms"] |= c["type_terms"]
            for sp in c["specimens"]:
                if len(m["specimens"]) < 3:
                    m["specimens"].append(sp)

    rows = []
    for name, m in merged.items():
        head = name.split()[-1]
        rows.append({
            "name": name,
            "sentences": m["sentences"],
            "n_accessions": len(m["accessions"]),
            "eras": sorted(m["eras"]),
            "gold_keyed": m["gold"],
            "type_terms": sorted(m["type_terms"]),
            "noncommodity_head": head in NONCOMMODITY_HEADS
            or name in NONCOMMODITY_HEADS,
            "specimens": m["specimens"],
        })
    rows.sort(key=lambda r: (-r["n_accessions"], r["name"]))

    nominated17 = {}
    for h in HAND17:
        hits = [r["name"] for r in rows
                if r["name"] == h or r["name"].endswith(" " + h)
                or ALIASES.get(r["name"]) == h]
        nominated17[h] = sorted(set(hits))
    outside = [r["name"] for r in rows
               if r["name"] not in HAND17
               and ALIASES.get(r["name"]) not in HAND17
               and not any(r["name"].endswith(" " + h) for h in HAND17)]

    out = {
        "instrument": "commodity_nominate.py",
        "bodies_mined": bodies,
        "n_candidates": len(rows),
        "candidates": rows,
        "hand17": HAND17,
        "hand17_nominated": {h: v for h, v in nominated17.items() if v},
        "hand17_not_nominated": [h for h, v in nominated17.items()
                                 if not v],
        "outside_hand17": outside,
        "wall_s": round(time.time() - t0, 1),
    }
    with open(args.out_json, "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print("bodies", bodies, "candidates", len(rows),
          "wall", out["wall_s"])
    print("DONE")


if __name__ == "__main__":
    main()
