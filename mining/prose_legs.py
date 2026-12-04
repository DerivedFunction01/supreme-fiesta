#!/usr/bin/env python3
"""Prose mining legs over the corpus (lane 03, owner GO
2026-11-29: 'We have the gold set, we need the prose.').

Runs over the prose corpus artifact (prose_corpus.py: docs +
token-to-positions postings, normalized + light-inflected
streams). Legs, per era x class:

  GAP ENUMERATION — inside fired NEAR windows: for each NEAR
  leaf of the class that fires in a doc, the closest firing
  pair's interior (the tokens strictly between the two anchor
  occurrence spans) contributes its 1-4-grams as candidates.
  This is the optimization form's point-1 narrowing carried
  into the leg: enumeration lives inside fired NEAR spans,
  not over anchor windows at large.
  SUFFIX COUNTING — 1-3-grams immediately following a class
  anchor token occurrence (anchor set = the class's NEAR
  operands' tokens), counted per doc.
  PRICING — candidates derived on the CIK-grouped derivation
  half (support >= 3 docs), priced on the pricing half toward
  the basis target (A: ACTIVE_YE, B: INACTIVE); survival at
  the standing cut (held-out precision >= .80, >= 3 pricing
  firings). A candidate fires in a doc iff its n-gram occurs
  in the doc's stream — the form an EFTS phrase leaf would
  fire in.
  EQUIVALENCE PAIRS — for each survivor, the two-number
  directional account against the class's simple-leaf
  detector on the same pricing half: recall-side (recall
  delta, precision delta of adding the candidate) and
  precision-side (FP admitted per true gain, precision delta,
  recall gained). UNRANKED — J ranking waits on lane 13's
  per-cell floor declarations (staging rule of record).
  NOMINATIONS — the starved cells of record (cr across eras;
  asu cp/cr; fas133 cr; fas161 eq) draw candidates from the
  processed store's non-gold population: docs whose streams
  carry >= 2 distinct surviving candidates of the cell's
  class, ranked by distinct-candidate count then firings.
  Mining nominates; blind reads decide; no nomination enters
  the register as anything but a draw. The nomination stream's
  fiscal year is the accession's own year digits (a filing-
  year proxy, named as such), and its cik joins from the raw
  fixture store's cases table.

    prose_legs.py --corpus C --knowns K --leaves-py L
                  --db-zstd P --db-raw R --out-json O

Requires: zstandard. Venue only.
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
import time
from array import array
from collections import Counter, defaultdict
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import kmeans_extract as km  # noqa: E402
import mine_pre2001 as mp  # noqa: E402
from prose_corpus import body_text_processed  # noqa: E402

CLASSES = ("ir", "fx", "cp", "cr", "eq")
STARVED = [("cr", None), ("cp", "asu"), ("cr", "asu"),
           ("cr", "fas133"), ("eq", "fas161")]


def load_module(path, name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stream_of(con, accession, n_tokens):
    toks = [None] * n_tokens
    for token, blob in con.execute(
            "SELECT token, positions FROM postings "
            "WHERE accession = ?", (accession,)):
        for p in array("I", blob):
            toks[p] = token
    return toks


def ngrams(toks, lo, hi):
    out = set()
    for n in range(lo, hi + 1):
        for i in range(len(toks) - n + 1):
            out.add(tuple(toks[i:i + n]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--db-zstd", default="")
    ap.add_argument("--db-raw", default="")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    leaves_mod = load_module(args.leaves_py, "build_leaves")
    parsed_by_class = defaultdict(list)
    anchor_tokens = defaultdict(set)
    near_by_class = defaultdict(list)
    simple_by_class = defaultdict(list)
    for row in leaves_mod.L:
        lid, cls = row[0], row[0].split(".")[0]
        if cls not in CLASSES:
            continue
        parsed = mp.leaf_operands(row[3])
        parsed_by_class[cls].append((lid, parsed))
        if parsed[0] == "near":
            near_by_class[cls].append((lid, parsed))
            for op in (parsed[1], parsed[3]):
                if op[0] == "terms":
                    anchor_tokens[cls].update(op[1])
                else:
                    anchor_tokens[cls].update(op[1])
        else:
            simple_by_class[cls].append((lid, parsed))
            if parsed[1][0] == "terms":
                anchor_tokens[cls].update(parsed[1][1])

    labels = defaultdict(dict)
    for r in csv.DictReader(open(args.knowns)):
        labels[r["accession"]][r["risk_class"]] = r["state"]

    con = sqlite3.connect(f"file:{args.corpus}?mode=ro", uri=True)
    docs = con.execute(
        "SELECT accession, cik, fy, era, n_tokens FROM docs"
    ).fetchall()
    streams = {}
    for acc, cik, fy, era, n in docs:
        streams[acc] = stream_of(con, acc, n)
    con.close()
    meta = {acc: (cik, fy, era) for acc, cik, fy, era, n in docs}
    print("corpus docs:", len(streams), flush=True)

    # Candidate enumeration per doc x class.
    gap_cands = defaultdict(Counter)   # (era, cls) -> gram -> docs
    suf_cands = defaultdict(Counter)
    doc_gap = defaultdict(set)         # (acc, cls) -> grams
    doc_suf = defaultdict(set)
    for acc, toks in streams.items():
        era = meta[acc][2]
        for cls in CLASSES:
            for lid, parsed in near_by_class[cls]:
                if not mp.leaf_fires(toks, parsed):
                    continue
                _, a, width, b = parsed
                pa = mp.operand_positions(toks, a)
                pb = mp.operand_positions(toks, b)
                best = None
                for p in pa:
                    for q in pb:
                        d = abs(p - q)
                        if best is None or d < best[0]:
                            best = (d, p, q)
                if best is None:
                    continue
                _, p, q = best
                lo, hi = min(p, q), max(p, q)
                interior = toks[lo + 1:hi]
                grams = ngrams(interior, 1, 4)
                doc_gap[(acc, cls)].update(grams)
                for g in grams:
                    gap_cands[(era, cls)][g] += 1
            anchors = anchor_tokens[cls]
            pos = [i for i, t in enumerate(toks) if t in anchors]
            grams = set()
            for i in pos:
                for n in (1, 2, 3):
                    if i + 1 + n <= len(toks):
                        grams.add(tuple(toks[i + 1:i + 1 + n]))
            doc_suf[(acc, cls)].update(grams)
            for g in grams:
                suf_cands[(era, cls)][g] += 1
    print("enumeration done", round(time.time() - t0, 1), flush=True)

    def grouped_split(units):
        by_cik = defaultdict(list)
        for u in units:
            by_cik[u["cik"]].append(u)
        der, pri, dn, pn = [], [], 0, 0
        for cik in sorted(by_cik):
            if dn <= pn:
                der.extend(by_cik[cik])
                dn += len(by_cik[cik])
            else:
                pri.extend(by_cik[cik])
                pn += len(by_cik[cik])
        return der, pri

    results = {}
    survivors_by = defaultdict(list)   # (era, cls) -> [cand dicts]
    for era in sorted({m[2] for m in meta.values()}):
        for cls in CLASSES:
            for target, tag in (("ACTIVE_YE", "A"), ("INACTIVE", "B")):
                units = []
                for acc, st in labels.items():
                    if meta.get(acc, (None, None, None))[2] != era:
                        continue
                    if cls in st:
                        units.append({
                            "accession": acc, "cik": meta[acc][0],
                            "state": st[cls],
                            "y": 1 if st[cls] == target else 0})
                if len(units) < 12:
                    continue
                der, pri = grouped_split(units)
                der_acc = {u["accession"] for u in der}
                pri_units = pri
                cands = {}
                for kind, table, docmap in (
                        ("gap", gap_cands, doc_gap),
                        ("suffix", suf_cands, doc_suf)):
                    sup = Counter()
                    for u in der:
                        for g in docmap.get((u["accession"], cls), ()):
                            sup[g] += 1
                    for g, s in sup.items():
                        if s >= 3:
                            cands[(kind, g)] = s
                priced = []
                docmap_by_kind = {"gap": doc_gap, "suffix": doc_suf}
                simple_sets = {}
                for u in pri_units:
                    toks = streams[u["accession"]]
                    simple_sets[u["accession"]] = {
                        lid for lid, parsed in simple_by_class[cls]
                        if mp.leaf_fires(toks, parsed)}
                base_tp = sum(1 for u in pri_units
                              if simple_sets[u["accession"]] and u["y"])
                base_fp = sum(1 for u in pri_units
                              if simple_sets[u["accession"]]
                              and not u["y"])
                base_fn = sum(1 for u in pri_units
                              if not simple_sets[u["accession"]]
                              and u["y"])
                npos = sum(u["y"] for u in pri_units)
                for (kind, g), dsup in sorted(cands.items()):
                    dmap = docmap_by_kind[kind]
                    fires = [u for u in pri_units
                             if g in dmap.get((u["accession"], cls), ())]
                    tp = sum(u["y"] for u in fires)
                    fp = len(fires) - tp
                    prec = tp / (tp + fp) if tp + fp else None
                    rec = tp / npos if npos else None
                    surv = (prec is not None and prec >= 0.80
                            and len(fires) >= 3)
                    row = {"kind": kind, "term": " ".join(g),
                           "derivation_support": dsup,
                           "pricing_firings": len(fires),
                           "precision": None if prec is None
                           else round(prec, 3),
                           "recall": None if rec is None
                           else round(rec, 3),
                           "survives": surv}
                    if surv:
                        new_tp = sum(
                            1 for u in pri_units if u["y"] and (
                                simple_sets[u["accession"]]
                                or u in fires))
                        new_fp = sum(
                            1 for u in pri_units if not u["y"] and (
                                simple_sets[u["accession"]]
                                or u in fires))
                        new_fn = npos - new_tp
                        b_prec = (base_tp / (base_tp + base_fp)
                                  if base_tp + base_fp else None)
                        n_prec = (new_tp / (new_tp + new_fp)
                                  if new_tp + new_fp else None)
                        b_rec = (base_tp / (base_tp + base_fn)
                                 if base_tp + base_fn else None)
                        n_rec = (new_tp / (new_tp + new_fn)
                                 if new_tp + new_fn else None)
                        row["equivalence"] = {
                            "direction_recall_side": {
                                "recall_delta": None if b_rec is None
                                else round(n_rec - b_rec, 3),
                                "precision_delta": None
                                if b_prec is None or n_prec is None
                                else round(n_prec - b_prec, 3)},
                            "direction_precision_side": {
                                "fp_admitted": new_fp - base_fp,
                                "true_gain": new_tp - base_tp,
                                "fp_per_true_gain": (
                                    round((new_fp - base_fp)
                                          / (new_tp - base_tp), 3)
                                    if new_tp > base_tp else None),
                                "precision_delta": None
                                if b_prec is None or n_prec is None
                                else round(n_prec - b_prec, 3),
                                "recall_gained": None if b_rec is None
                                else round(n_rec - b_rec, 3)},
                            "ranked": False}
                        row["basis_target"] = target
                        survivors_by[(era, cls)].append(row)
                    priced.append(row)
                results[f"{era}/{tag}-{cls}"] = {
                    "units": len(units), "derivation": len(der),
                    "pricing": len(pri_units), "positives_pricing": npos,
                    "candidates_priced": len(priced),
                    "survivors": [r for r in priced if r["survives"]],
                    "top_priced": sorted(
                        priced,
                        key=lambda r: -(r["precision"] or 0))[:10]}
        print("era done:", era, round(time.time() - t0, 1), flush=True)

    # Nominations over the processed store's non-gold population.
    nominations = {}
    if args.db_zstd and args.db_raw:
        cache = {}
        raw = sqlite3.connect(f"file:{args.db_raw}?mode=ro",
                              uri=True)
        # the raw fixture store's cases carry no cik column; cik
        # rides target_url (/data/<cik>/...) — the build_shards
        # derivation — with target_id as fallback
        cases = {}
        for acc, turl, tid, fdate in raw.execute(
                "SELECT accession, target_url, target_id, "
                "filing_date FROM cases"):
            cik = None
            if turl and "/data/" in turl:
                cik = str(int(turl.split("/data/")[1].split("/")[0]))
            elif tid and ":" in tid:
                cik = tid.split(":")[-2]
            cases[acc] = (cik, fdate)
        raw.close()
        zcon = sqlite3.connect(f"file:{args.db_zstd}?mode=ro",
                               uri=True)
        accs = [r[0] for r in zcon.execute(
            "SELECT accession FROM texts")]
        zcon.close()
        gold_accs = set(streams)
        scored = defaultdict(list)
        for acc in accs:
            if acc in gold_accs or acc not in cases:
                continue
            text = body_text_processed(args.db_zstd, acc, cache)
            if text is None:
                continue
            cik, fdate = cases[acc]
            fy = int(str(fdate)[:4]) if fdate else 0
            era = km.era_of(fy) if fy else "unknown"
            toks = [km.inflect_light(t)
                    for t in km.tokenize_normalized(text, fy)]
            grams = ngrams(toks, 1, 4)
            for (e2, cls), survs in survivors_by.items():
                if e2 != era:
                    continue
                hit = [s for s in survs
                       if s.get("basis_target") == "ACTIVE_YE"
                       and tuple(s["term"].split()) in grams]
                if len(hit) >= 2:
                    scored[(era, cls)].append({
                        "accession": acc, "cik": cik,
                        "filing_year_proxy": fy,
                        "distinct_candidates": len(hit),
                        "candidates": [s["term"] for s in hit]})
        for (era, cls), rows in scored.items():
            rows.sort(key=lambda r: -r["distinct_candidates"])
            nominations[f"{era}/{cls}"] = rows[:25]
        print("nominations done", round(time.time() - t0, 1),
              flush=True)

    out = {"form": "prose mining legs over the corpus: gap "
                   "enumeration inside fired NEAR windows + "
                   "suffix counting, priced per era x class on "
                   "the CIK-grouped split at the standing cut; "
                   "survivors carry the two-number directional "
                   "equivalence account, UNRANKED (J staging "
                   "waits on lane 13's floor declarations); "
                   "nominations are draw candidates only",
           "bases": results,
           "nominations_starved_cells": {
               f"{era or 'all'}/{cls}": (
                   nominations.get(f"{era}/{cls}", []) if era
                   else [r for k2, rows in nominations.items()
                         if k2.rsplit("/", 1)[1] == cls
                         for r in rows][:25])
               for cls, era in STARVED},
           "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("prose legs done, wall", out["wall_s"])


if __name__ == "__main__":
    main()
