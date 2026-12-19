#!/usr/bin/env python3
"""Entity x instrument-bigram STD15 recall mining
(exe-bigram-mining; fork v268-v279 form, re-derived).

Candidates: a slot token (national adjective / volume unit
/ instrument token, closed vocabularies) co-present in a
posting unit with an instrument bigram (closed list, from
the class's measured instrument set). A doc's hits for a
candidate = the number of its units carrying the candidate.
Candidates are priced per era x mh in {2,3,4,5}: the doc
set of that era with hits >= mh. Faces: the candidate's
NEW claims (its doc set minus the struck stack's claims)
priced DEV/OOS/ALL against gold, and the composed stack
face. This is a recall family: under rule 14 a candidate
is adopted only where its new-claims precision holds at
the bar (.9) on BOTH halves, with at least one new TP.

Substrate: the collected postings' unit texts over the
drawn face.

Memory form: the dataset stays in the engine. Rows stream
through fetchmany in bounded batches; per unit, slot and
bigram presence are read by two compiled alternation
regexes over the lowercased text (no token list and no
token set is ever built). Python holds only aggregates:
the (slot, bigram, doc) unit counts and the drawn doc
id set.

Usage: bigram_mine.py --postings GLOB [--workers N]
       [--out PATH]
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"
NATIONAL = ("american japanese european british swiss canadian australian "
            "mexican brazilian korean chinese german french italian spanish "
            "dutch swedish norwegian danish finnish austrian belgian irish "
            "portuguese greek turkish indian russian polish hungarian czech "
            "israeli taiwanese thai malaysian indonesian chilean colombian "
            "peruvian argentine egyptian nigerian kenyan moroccan").split()
VOLUME = ["thousand", "million", "billion", "trillion"]
INSTTOK = ("swap swaps forward forwards futures option options cap caps "
           "floor floors collar collars").split()
SLOTS = ([("nat", t) for t in NATIONAL] + [("vol", t) for t in VOLUME]
         + [("inst", t) for t in INSTTOK])
BIGRAMS = [tuple(p.split()) for p in (
    "interest rate", "rate swap", "swap contract", "forward contract",
    "futures contract", "option contract", "currency swap", "credit default",
    "equity swap", "total return", "basis swap", "rate cap", "rate floor",
    "swap agreement", "forward agreement", "option agreement",
    "rate agreement", "default swap", "return swap", "interest swaps")]
MHS = (2, 3, 4, 5)
SEP = re.compile(r"[^a-z0-9]+")

# Presence patterns with the same semantics as token-set
# membership over [a-z0-9]+ tokens: a slot matches as a
# whole token; a bigram matches as two adjacent tokens
# (separator = any run of non-token characters). Longest
# slot alternatives first so "swaps" wins over "swap" at
# the same position. A bigram match's text is exactly
# tok1 + separator + tok2, so the pair is recovered by
# splitting the match on the separator class.
_SLOT_ALT = "|".join(re.escape(t) for _, t in
                     sorted(SLOTS, key=lambda kv: -len(kv[1])))
SLOTRE = re.compile(r"(?<![a-z0-9])(?:" + _SLOT_ALT + r")(?![a-z0-9])")
_BIG_ALT = "|".join(re.escape(a) + r"[^a-z0-9]+" + re.escape(b)
                    for a, b in BIGRAMS)
# Zero-width lookahead so overlapping adjacent pairs both
# register ("interest rate swap" carries (interest, rate)
# and (rate, swap)), as the token-pair set did.
BIGRE = re.compile(r"(?<![a-z0-9])(?=(" + _BIG_ALT + r")(?![a-z0-9]))")


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def era(doc):
    fy = int(doc.rsplit("_", 1)[1])
    return ("pre133" if fy <= 2000 else "fas133" if fy <= 2008 else
            "fas161" if fy <= 2012 else "offsetting" if fy <= 2018 else "asu2017")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--postings", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=f"{R}/bigram-mine-20261217.json")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    def beside(name, fallback):
        p = os.path.join(here, name)
        return p if os.path.exists(p) else fallback

    import duckdb
    if os.path.exists(REG):
        con = duckdb.connect()
        con.execute(f"ATTACH '{REG}' AS reg (READ_ONLY)")
        gold = dict(con.execute(
            "SELECT cik||'_'||fiscal_year, state FROM reg.current_state "
            "WHERE risk_class='ir'").fetchall())
    else:
        gold = json.load(open(beside("gold_ir.json", f"{R}/gold_ir.json")))
    ff = json.load(open(beside("fn_features.json", f"{R}/fn_features.json")))
    drawn = set(ff["drawn"])
    gold_active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    comp = json.load(open(beside("composition-claimed-20261213.json",
                                 f"{R}/composition-claimed-20261213.json")))
    gated = set(comp["gated"])

    # Streaming form: bounded fetchmany batches; the engine
    # holds the dataset, Python holds only the aggregates.
    files = sorted(globmod.glob(args.postings))
    con2 = duckdb.connect()
    con2.execute("SET threads=4")
    hits = defaultdict(int)  # (slot, bigram, doc) -> unit count
    docs_seen = set()
    for p in files:
        cur = con2.execute(
            f"""SELECT doc_id, unit_text FROM read_parquet('{p}')
                WHERE unit_text IS NOT NULL""")
        while True:
            rows = cur.fetchmany(512)
            if not rows:
                break
            for d, t in rows:
                if d not in drawn:
                    continue
                docs_seen.add(d)
                low = t.lower()
                slots_here = set(SLOTRE.findall(low))
                if not slots_here:
                    continue
                bigs_here = set()
                for m in BIGRE.finditer(low):
                    parts = SEP.split(m.group(1))
                    bigs_here.add((parts[0], parts[-1]))
                for s in slots_here:
                    for b in bigs_here:
                        hits[(s, b, d)] += 1
        print("streamed", p.rsplit("/", 1)[-1], flush=True)
    print("docs with units:", len(docs_seen), flush=True)
    print("candidate-doc hits:", len(hits), flush=True)

    def score(c, part):
        ga = gold_active if part == "ALL" else \
            {d for d in gold_active if split(d) == part}
        sel = c if part == "ALL" else {d for d in c if split(d) == part}
        tp = len(sel & ga); fp = len(sel - ga); fn = len(ga - sel)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    by_cand = defaultdict(dict)
    for (s, b, d), n in hits.items():
        by_cand[(s, b)][d] = n
    results = {}
    adopted = []
    for (s, b), dh in sorted(by_cand.items()):
        for e in ("pre133", "fas133", "fas161", "offsetting", "asu2017"):
            edocs = {d: n for d, n in dh.items() if era(d) == e}
            if not edocs:
                continue
            for mh in MHS:
                docs = {d for d, n in edocs.items() if n >= mh}
                new = docs - gated
                if not new:
                    continue
                faces = {p_: score(new, p_) for p_ in ("DEV", "OOS", "ALL")}
                if faces["ALL"]["tp"] == 0 and faces["ALL"]["fp"] == 0:
                    continue
                key = f"{s}|{' '.join(b)}|{e}|mh{mh}"
                results[key] = {"new_claims": len(new), "faces": faces}
                dev, oos = faces["DEV"], faces["OOS"]
                if (dev["P"] is not None and dev["P"] >= 0.9
                        and oos["P"] is not None and oos["P"] >= 0.9
                        and faces["ALL"]["tp"] >= 1):
                    adopted.append(key)
                    print("ADOPT", key, faces, flush=True)
    json.dump({"basis": "slot x bigram co-presence per unit; era x mh "
                        "grid; new-claims faces against the struck stack",
               "docs_with_units": len(docs_seen),
               "candidates_priced": len(results), "adopted": adopted,
               "results": results}, open(args.out, "w"), indent=1)
    print("candidates priced:", len(results), "| adopted:", len(adopted), flush=True)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
