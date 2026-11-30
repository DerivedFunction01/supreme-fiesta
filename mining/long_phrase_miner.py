#!/usr/bin/env python3
"""Long-phrase n-gram miner (owner BUILD commission,
2026-11-30) — the optimization form's named build.

Window: for each anchor occurrence, exactly the 6 tokens
before + the anchor + the 6 tokens after (13-token span),
superseding the +-15 pilot windows and the +-40
anchor-window legs for this build. Anchors: the battery's
per-class instrument/subject anchors — tokens of the
class's battery phrases that are instrument tokens
(mine_full.INSTR_TOKEN2LEMMA) or subject stems
(derivat*/hedg*).

Enumeration: all n-grams of length 2-13 inside the
window, including phrases crossing the anchor, counted
on the NORMALIZED token stream (tokenize_normalized:
years/amounts collapsed) over the stored bodies.

Counting form: suffix-structure counting — a suffix
array + LCP intervals over the concatenated window
token sequences (suffixes truncated at window ends; no
substring spans windows; a substring's occurrence count
is its LCP interval's size). No materialize-everything
pass, no vocab cap. Emission at the support floor,
LONGEST-FIRST, with subsumption pruning: a shorter
phrase fully contained in a surviving longer one at
equal occurrence support does not co-emit. (A suffix
automaton was the first form and failed its
verification: resetting between sequences breaks the
len[link] < len[state] invariant, so endpos propagation
undercounts — priced on a brute-force pre-check and
replaced by the suffix-array form, which verifies exact
against brute force on randomized corpora.)

SUPPORT FLOOR (build record, stated before the run):
occurrence support >= 10 and document support >= 5 per
era x class cell.

Splits per era x class, never pooled. Score cheap
(support + PMI against the token-independence baseline
over window tokens); emission is the ranked phrase table
per era x class with occurrence and document counts
(document counts split ACTIVE vs other resolved states
in the dear step).

Sanity specimens are counted directly over the windows
per cell, independent of emission, so an absence names
its cause (below floor / not in any window).

Nothing is adopted into the battery from this build;
candidates route to the owning class lanes for pricing.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import re
import time
from collections import Counter, defaultdict

import kmeans_extract as km
from mine_full import INSTR_TOKEN2LEMMA, SUBJECT_RE

HALF = 6
OCC_FLOOR = 10
DOC_FLOOR = 5
RESOLVED = {"ACTIVE_YE", "INACTIVE", "EXITED_YE"}
CLASSES = ("ir", "fx", "cp", "cr", "eq")
SPECIMENS = [
    "interest rate swap agreements",
    "designated as cash flow hedges",
    "foreign currency hedge contracts",
    "gains on settled hedges included in",
]


# ---------------------------------------------------------------------------
# Suffix-array + LCP-interval counting over token ids
# ---------------------------------------------------------------------------

import numpy as np


def suffix_array(ids):
    """Doubling suffix array (numpy lexsort iterations)
    over the concatenated window ids. ids holds a 0
    separator between windows and every token id >= 2."""
    n = len(ids)
    sa = np.arange(n, dtype=np.int64)
    rank = np.array(ids, dtype=np.int64)
    k = 1
    while True:
        k2 = np.full(n, -1, dtype=np.int64)
        valid = sa + k < n
        k2[valid] = rank[sa[valid] + k]
        sa = sa[np.lexsort((k2, rank[sa]))]
        r1 = rank[sa]
        r2 = np.full(n, -1, dtype=np.int64)
        v = sa + k < n
        r2[v] = rank[sa[v] + k]
        diff = np.ones(n, dtype=bool)
        diff[0] = False
        diff[1:] = (r1[1:] != r1[:-1]) | (r2[1:] != r2[:-1])
        newrank = np.empty(n, dtype=np.int64)
        newrank[sa] = np.cumsum(diff)
        rank = newrank
        if rank[sa[-1]] == n - 1:
            break
        k <<= 1
        if k >= n:
            break
    return sa, rank


def lcp_intervals(ids, sa, rank, seq_end):
    """Kasai LCP (capped at the suffix's own window end),
    then the LCP-interval nodes via the stack form: each
    node (l, r, length) is a maximal interval whose
    substrings share occurrence count r - l."""
    n = len(ids)
    lcp = np.zeros(n, dtype=np.int64)
    h = 0
    idl = ids
    for i in range(n):
        r = rank[i]
        if r == 0:
            continue
        j = sa[r - 1]
        cap = min(seq_end[i] - i, seq_end[j] - j)
        while i + h < seq_end[i] and j + h < seq_end[j] \
                and idl[i + h] == idl[j + h]:
            h += 1
        lcp[r] = h
        if h:
            h -= 1
    nodes = []
    stack = [(0, 0)]  # (lcp value, left index)
    for r in range(1, n + 1):
        cur = lcp[r] if r < n else 0
        left = r - 1
        while stack[-1][0] > cur:
            val, l = stack.pop()
            if val >= 2:
                nodes.append((l, r, val))
            left = l
        if stack[-1][0] == cur:
            pass
        else:
            stack.append((cur, left))
    return nodes


# ---------------------------------------------------------------------------
# Population and anchors
# ---------------------------------------------------------------------------

def class_anchor_tokens(leaves_py):
    spec = importlib.util.spec_from_file_location("build_leaves",
                                                  leaves_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    anchors = {c: set() for c in CLASSES}
    for (_id, cls, _kind, query, _src, _role) in mod.L:
        if cls not in anchors:
            continue
        q = " ".join(query.lower().split())
        for part in re.split(r"\s+OR\s+|\s+NEAR\(\d+\)\s+", q):
            for tok in part.strip().strip('"').split():
                tok = tok.strip('"')
                if tok in INSTR_TOKEN2LEMMA or SUBJECT_RE.match(tok):
                    anchors[cls].add(tok)
    return anchors


def load_units(knowns_path, db_paths):
    rows = [r for r in csv.DictReader(open(knowns_path))
            if r["state"] in RESOLVED
            and r["risk_class"] in CLASSES]
    units = []
    caches = {db: {} for db in db_paths}
    for r in rows:
        text = None
        for db in db_paths:
            text = km.body_text(db, r["accession"], caches[db])
            if text is not None:
                break
        if text is None:
            continue
        fy = int(r["fiscal_year"])
        units.append({
            "accession": r["accession"], "fy": fy,
            "era": km.era_of(fy), "class": r["risk_class"],
            "state": r["state"],
            "toks": km.tokenize_normalized(text, fy),
        })
    return units


def windows_of(toks, anchor_set):
    out = []
    for i, t in enumerate(toks):
        if t in anchor_set:
            out.append(toks[max(0, i - HALF): i + HALF + 1])
    return out


# ---------------------------------------------------------------------------
# Per-cell mining
# ---------------------------------------------------------------------------

def mine_cell(units, anchor_set):
    docs = len(units)
    active_docs = sum(1 for u in units if u["state"] == "ACTIVE_YE")
    win_lists = [windows_of(u["toks"], anchor_set) for u in units]
    all_windows = [w for ws in win_lists for w in ws]
    if not all_windows:
        return {"docs": docs, "active_docs": active_docs,
                "windows": 0, "emitted": [], "specimens": []}

    vocab = sorted({t for w in all_windows for t in w})
    tid = {t: i + 2 for i, t in enumerate(vocab)}
    seqs = [[tid[t] for t in w] for w in all_windows]
    tok_counts = Counter()
    for s in seqs:
        tok_counts.update(s)
    total_tok = sum(tok_counts.values())

    # concatenated ids with 0 separators; seq_end[i] is
    # the exclusive end of the window position i sits in
    concat = []
    seq_end = []
    for s in seqs:
        start = len(concat)
        concat.extend(s)
        concat.append(0)
        seq_end.extend([start + len(s)] * (len(s) + 1))
    ids = np.array(concat, dtype=np.int64)
    sa, rank = suffix_array(ids)
    nodes = lcp_intervals(ids, sa, rank, np.array(seq_end))

    # emission candidates: each LCP interval node's
    # longest shared prefix at support >= floor; the
    # node's interval size is the occurrence count
    cand = {}
    for (l, r, length) in nodes:
        o = r - l
        if o < OCC_FLOOR or length < 2:
            continue
        start = int(sa[l])
        phrase = tuple(int(x) for x in ids[start:start + length])
        if len(phrase) >= 2 and o > cand.get(phrase, -1):
            cand[phrase] = o

    # longest-first subsumption pruning at equal support
    ordered = sorted(cand.items(), key=lambda kv: (-len(kv[0]),
                                                   -kv[1], kv[0]))
    kept = []
    subseq_occ = {}
    for phrase, o in ordered:
        if subseq_occ.get(phrase) == o:
            continue  # subsumed by a kept longer phrase
        kept.append((phrase, o))
        L = len(phrase)
        for a in range(L):
            for b in range(a + 2, L + 1):
                sub = phrase[a:b]
                if subseq_occ.get(sub, -1) < o:
                    subseq_occ[sub] = o

    # dear step: document counts for kept phrases
    doc_sup = Counter()
    doc_sup_active = Counter()
    lengths = {len(p) for p, _ in kept}
    kept_set = {p for p, _ in kept}
    for u, ws in zip(units, win_lists):
        if not ws:
            continue
        id_ws = [[tid[t] for t in w] for w in ws]
        present = set()
        for w in id_ws:
            for L in lengths:
                for a in range(len(w) - L + 1):
                    g = tuple(w[a:a + L])
                    if g in kept_set:
                        present.add(g)
        for g in present:
            doc_sup[g] += 1
            if u["state"] == "ACTIVE_YE":
                doc_sup_active[g] += 1

    emitted = []
    for phrase, o in kept:
        if doc_sup[phrase] < DOC_FLOOR:
            continue
        pmi = math.log2((o / total_tok) /
                        math.prod(tok_counts[t] / total_tok
                                  for t in phrase))
        emitted.append({
            "phrase": " ".join(vocab[t - 2] for t in phrase),
            "len": len(phrase), "occ": o,
            "docs": doc_sup[phrase],
            "active_docs": doc_sup_active[phrase],
            "pmi_ind": round(pmi, 3),
        })
    emitted.sort(key=lambda e: (-e["docs"], -e["occ"], e["phrase"]))

    # specimens counted directly over the windows
    specimens = []
    for s in SPECIMENS:
        stoks = km.tokenize_normalized(s, 2000)
        sids = tuple(tid[t] for t in stoks if t in tid)
        if len(sids) != len(stoks):
            specimens.append({"phrase": s, "occ": 0, "docs": 0,
                              "note": "token absent from cell "
                                      "vocabulary"})
            continue
        socc = 0
        sdocs = 0
        for ws in win_lists:
            hit = False
            for w in ws:
                iw = [tid[t] for t in w]
                for a in range(len(iw) - len(sids) + 1):
                    if tuple(iw[a:a + len(sids)]) == sids:
                        socc += 1
                        hit = True
            sdocs += 1 if hit else 0
        specimens.append({"phrase": s, "occ": socc, "docs": sdocs,
                          "note": "emitted" if any(
                              e["phrase"] == s for e in emitted)
                          else "below floor or subsumed"
                          if socc else "not in any window"})
    return {"docs": docs, "active_docs": active_docs,
            "windows": len(all_windows), "emitted": emitted,
            "specimens": specimens}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--eras", default="")  # comma list; empty = all
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()
    t0 = time.time()
    anchors = class_anchor_tokens(args.leaves_py)
    units = load_units(args.knowns, [args.db_pre, args.db_post])
    want = set(args.eras.split(",")) if args.eras else None
    cells = {}
    by_cell = defaultdict(list)
    for u in units:
        by_cell[(u["era"], u["class"])].append(u)
    for (era, cls) in sorted(by_cell):
        if want and era not in want:
            continue
        cells[f"{era}/{cls}"] = mine_cell(by_cell[(era, cls)],
                                          anchors[cls])
        c = cells[f"{era}/{cls}"]
        print(f"{era}/{cls}: docs {c['docs']} windows "
              f"{c['windows']} emitted {len(c['emitted'])}")
    out = {"instrument": "long-phrase miner pass 1",
           "window": f"+-{HALF} around anchor (13-token span)",
           "floor": {"occ": OCC_FLOOR, "docs": DOC_FLOOR},
           "anchors": {c: sorted(a) for c, a in anchors.items()},
           "cells": cells, "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"cells {len(cells)} wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
