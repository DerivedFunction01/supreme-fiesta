#!/usr/bin/env python3
"""Verb-peel (Gemini package commission, item 1): take
credited long phrases and peel them shorter step by
step, pricing every rung and auditing each shortening
for negated prefixes.

Phrase stock per class: the sliding-window pass's
candidates (ACTIVE doc support >= 3, length >= 4, top
40 by support), the long-phrase miner's emitted phrases
(length >= 5, ACTIVE docs >= 3, top 20), and for ir the
Gemini ladders' phrase rungs verbatim (the package's
own specimen family, priced on this programme's bases
as a cross-check).

A rung is any contiguous sub-phrase reached by dropping
head and/or tail tokens from a stock phrase (length
>= 2). Every rung prices per era x class over the held
gold bodies (both fixture stores): TP = ACTIVE_YE
bodies firing, FP = INACTIVE bodies firing (EXITED
outside both rates). The negated-prefix audit counts,
per rung, firings whose three preceding tokens carry a
negation token (no / not / never / none / neither /
nor / without / nt) — a shortening that starts matching
under negation is named, not hidden.

Prices are the programme's two numbers per era x class,
unranked. Candidate rungs (a peel shorter than its
parent, precision >= .80 on an era basis with TP >= 3)
stage to lane 13 in the six-field form; nothing is
adopted from mining alone.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from collections import defaultdict

import kmeans_extract as km
from mine_full import PhraseMatcher

NEG = {"no", "not", "never", "none", "neither", "nor",
       "without", "nt"}
CLASSES = ("ir", "fx", "cp", "cr", "eq")

GEMINI_IR = [
    "we have entered into interest rate swap",
    "company has entered into interest rate swap",
    "entered into an interest rate swap",
    "entered into interest rate swap",
    "the company uses interest rate swaps",
    "we use interest rate swaps",
    "uses interest rate swaps",
    "use interest rate swaps",
    "party to interest rate swap",
    "party to an interest rate swap",
]


def load_units(knowns_path, db_path):
    # Register key (cik, fiscal_year, risk_class)
    # (lane 13 ruling, 2026-11-30; cure, 2026-12-01):
    # last-row-win governs the LABEL only — the head
    # row's state is the key's truth — and does not
    # govern the body set, which is every distinct
    # accession in the key's read chain. One unit per
    # (key, accession), labeled by the head state: no
    # cross-accession win, no cross-key win. Accession
    # identity is dash-stripped, so one filing read in
    # both string forms is one body, resolved by its
    # last row's string form.
    chains = {}
    for r in csv.DictReader(open(knowns_path)):
        key = (r["cik"], int(r["fiscal_year"]),
               r["risk_class"])
        ch = chains.setdefault(key, {"state": None,
                                     "bodies": {}})
        ch["state"] = r["state"]
        ch["bodies"][r["accession"].replace("-", "")] = \
            r["accession"]
    units = []
    cache = {}
    toks_cache = {}
    for (cik, fy, cls), ch in chains.items():
        state = ch["state"]
        if state not in ("ACTIVE_YE", "INACTIVE"):
            continue
        for acc in ch["bodies"].values():
            if acc not in toks_cache:
                text = km.body_text(db_path, acc, cache)
                toks_cache[acc] = (km.tokenize(text)
                                   if text is not None
                                   else None)
            toks = toks_cache[acc]
            if toks is None:
                continue
            units.append({"accession": acc, "class": cls,
                          "state": state,
                          "era": km.era_of(fy),
                          "toks": toks})
    return units


def peels(tokens):
    n = len(tokens)
    out = set()
    for h in range(n):
        for t in range(n - h):
            sub = tuple(tokens[h:n - t])
            if len(sub) >= 2:
                out.add(sub)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--windows", nargs="+", required=True)
    ap.add_argument("--long-phrases", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--candidates-json", required=True)
    ap.add_argument("--top-window", type=int, default=40)
    ap.add_argument("--top-long", type=int, default=20)
    args = ap.parse_args()
    t0 = time.time()

    units = []
    for db in (args.db_pre, args.db_post):
        units += load_units(args.knowns, db)
    by_class = defaultdict(list)
    for u in units:
        by_class[u["class"]].append(u)

    stock = defaultdict(dict)  # cls -> phrase -> source
    for path in args.windows:
        d = json.load(open(path))
        cls = path.rsplit("sliding-window-", 1)[-1] \
            .split(".")[0]
        ranked = sorted(
            (c for c in d["candidates"]
             if c["active_docs"] >= 3
             and len(c["construction"].split()) >= 4),
            key=lambda c: -c["active_docs"])
        for c in ranked[:args.top_window]:
            stock[cls][tuple(c["construction"].split())] \
                = "sliding-window"
    lp = json.load(open(args.long_phrases))
    for key, cell in lp["cells"].items():
        cls = key.split("/")[1]
        ranked = sorted(
            (p for p in cell["emitted"]
             if p["active_docs"] >= 3
             and len(p["phrase"].split()) >= 5),
            key=lambda p: -p["active_docs"])
        for p in ranked[:args.top_long]:
            stock[cls].setdefault(
                tuple(p["phrase"].split()), "long-phrase")
    for ph in GEMINI_IR:
        # literal surface forms (cure, 2026-11-30): no
        # inflection on verb phrases — tense is content
        # (past tense = fact; infinitive = policy), and
        # collapsing it manufactures negated/hypothetical
        # matches the audit then finds.
        stock["ir"].setdefault(
            tuple(km.tokenize(ph)), "gemini-ladder")

    out = {"instrument": "verb-peel pass 1",
           "classes": {}}
    candidates = []
    for cls in CLASSES:
        parents = stock.get(cls, {})
        rung_parent = {}
        for parent in parents:
            for rung in peels(parent):
                rung_parent.setdefault(rung, parent)
        rungs = sorted(rung_parent)
        matcher = PhraseMatcher(rungs)
        # stats[(rung, era)] = [tp, fp, neg]
        stats = defaultdict(lambda: [0, 0, 0])
        totals = defaultdict(lambda: [0, 0])
        for u in by_class[cls]:
            totals[u["era"]][0 if u["state"] == "ACTIVE_YE"
                             else 1] += 1
            for phrase, starts in matcher.find_all(
                    u["toks"]).items():
                if not starts:
                    continue
                row = stats[(phrase, u["era"])]
                row[0 if u["state"] == "ACTIVE_YE" else 1] += 1
                for s in starts:
                    if any(t in NEG
                           for t in u["toks"][max(0, s - 3):s]):
                        row[2] += 1
        rows = []
        for rung in rungs:
            eras = {}
            for era in ("pre2001", "fas133", "fas161",
                        "offsetting", "asu"):
                tp, fp, neg = stats.get((rung, era), (0, 0, 0))
                if tp or fp:
                    eras[era] = {"tp": tp, "fp": fp,
                                 "negated": neg}
            if not eras:
                continue
            parent = rung_parent[rung]
            rows.append({
                "rung": " ".join(rung),
                "parent": " ".join(parent),
                "parent_source": parents[parent],
                "is_parent": rung == parent,
                "eras": eras})
            for era, e in eras.items():
                prec = e["tp"] / (e["tp"] + e["fp"]) \
                    if e["tp"] + e["fp"] else 0.0
                if rung != parent and prec >= 0.80 \
                        and e["tp"] >= 3:
                    candidates.append({
                        "term": " ".join(rung),
                        "class": cls, "era": era,
                        "direction": "recall-side",
                        "numbers": {
                            "tp": e["tp"], "fp": e["fp"],
                            "precision": round(prec, 4),
                            "negated_prefix_firings":
                                e["negated"]},
                        "basis": "fixture gold panel, both "
                                 "stores (peel rung)",
                        "specimen_parent": " ".join(parent),
                        "provenance": "(d) verb-peel pass 1 "
                                      "from " +
                                      parents[parent]})
        out["classes"][cls] = {
            "stock_phrases": len(parents),
            "rungs_priced": len(rows),
            "population": {e: {"active": v[0], "inactive": v[1]}
                           for e, v in sorted(totals.items())},
            "rows": rows}
        print(f"{cls}: stock {len(parents)} rungs "
              f"{len(rows)} priced")
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    json.dump(candidates, open(args.candidates_json, "w"),
              indent=1)
    print(f"candidates {len(candidates)} wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
