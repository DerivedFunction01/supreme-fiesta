#!/usr/bin/env python3
"""Ordered-ENear equivalent, re-derived on our frame (lag-closing
commission, fork v198; plan rule 13 — the fork's code is a
specimen, text-read only; this module is authored from the
account's description of the semantics).

The standing near-match form in our stack is unordered: two
spans match at width W when their symmetric span gap
max(s2 - e1, s1 - e2) <= W, in either token order. The ordered
form adds monotonicity: a chain of spans matches only in
strictly increasing token order, each hop's forward gap
(s_next - e_prev) within [0, W] and each next span starting
after the previous span's start. An ordered match is therefore
a subset of the unordered match on the same spans — ordering
can only narrow a form, and its price is read against the
standing leaves' faces (precision first, rule 14).

Priced here: D1-F13's re-derived path (instrument head —
verb.designate — state.hedge_type; the designate span within
NEAR(W) of a head span and within NEAR(2) of the hedge-type
span), ordered vs unordered at W = 8 (the width-tightening cell), over the
record's legs in the collections, scored on the drawn face
against IR gold (the M-b gate per cell: DEV P >= .9, OOS
P >= .9, full-face TP >= 8).

Usage: ordered_enear.py --legs GLOB [--workers N] [--out PATH]
"""
import argparse
import duckdb
import glob as globmod
import hashlib
import json
import os
from collections import defaultdict
from multiprocessing import Pool

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"
WIDTHS = (8,)
HEAD = {"tok.swap", "tok.cap", "tok.floor", "tok.collar",
        "tok.lock", "tok.fra", "tok.swaption"}


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def gap(u, v):
    return max(v[0] - u[1], u[0] - v[1])


def head_spans(spans):
    out = []
    rates = [(s, e) for (l, s, e, t) in spans if l == "tok.rate"]
    for (l, s, e, t) in spans:
        if l in HEAD:
            out.append((s, e))
        if l == "tok.chain_tail" and t in ("swaps", "swap", "caps", "cap",
                                           "floors", "floor", "collars",
                                           "collar", "locks", "lock"):
            if any(gap((s, e), (rs, re_)) <= 1 for (rs, re_) in rates):
                out.append((s, e))
    return out


def path_match(spans, width, ordered):
    """head — designate (<= width) — hedge_type (<= 2). Ordered:
    the three spans in strictly increasing token order with
    forward gaps in [0, width] / [0, 2]."""
    heads = head_spans(spans)
    des = [(s, e) for (l, s, e, t) in spans if l == "verb.designate"]
    hed = [(s, e) for (l, s, e, t) in spans if l == "state.hedge_type"]
    for h in heads:
        for d in des:
            if ordered:
                if not (d[0] > h[0] and 0 <= d[0] - h[1] <= width):
                    continue
            elif gap(h, d) > width:
                continue
            for t in hed:
                if ordered:
                    if t[0] > d[0] and 0 <= t[0] - d[1] <= 2:
                        return True
                elif gap(d, t) <= 2:
                    return True
    return False


def price_cell(task):
    width, ordered, files, drawn = task
    con = duckdb.connect()
    con.execute("SET memory_limit='1200MB'")
    units = defaultdict(list)
    for p in files:
        try:
            rows = con.execute(
                f"""SELECT doc_id, sentence_index, unit_start_tok,
                    unit_end_tok, leaf_id, start_tok, end_tok, text
                    FROM read_parquet('{p}')
                    WHERE record_id = ? OR record_id LIKE ?""",
                ["D1-F13", "D1-F13--%"]).fetchall()
        except Exception:
            continue
        for d, si, a, b, leaf, s, e, txt in rows:
            if d in drawn:
                units[(d, si, a, b)].append((leaf, s, e, (txt or "").strip(".,;:()")))
    docs = {d for (d, si, a, b), spans in units.items()
            if path_match(spans, width, ordered)}
    return width, ordered, sorted(docs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", default=f"{R}/ordered-enear-f13-20261216.json")
    args = ap.parse_args()
    base = os.path.dirname(os.path.abspath(__file__))
    if os.path.exists(REG):
        con = duckdb.connect()
        con.execute(f"ATTACH '{REG}' AS reg (READ_ONLY)")
        gold = dict(con.execute(
            "SELECT cik||'_'||fiscal_year, state FROM reg.current_state "
            "WHERE risk_class='ir'").fetchall())
    else:
        gold = json.load(open(os.path.join(base, "gold_ir.json")))
    ff_path = os.path.join(base, "fn_features.json")
    ff = json.load(open(ff_path if os.path.exists(ff_path)
                       else f"{R}/fn_features.json"))
    drawn = set(ff["drawn"])
    gold_active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}

    def score(c):
        tp = len(c & gold_active); fp = len(c - gold_active)
        fn = len(gold_active - c)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    def gate(c):
        out = {}
        for part in ("DEV", "OOS"):
            s = {d for d in c if split(d) == part}
            tp = len(s & gold_active); fp = len(s - gold_active)
            out[part] = {"tp": tp, "fp": fp,
                         "P": round(tp / (tp + fp), 4) if tp + fp else None}
        ok = all(out[p]["P"] is not None and out[p]["P"] >= 0.9 for p in out)
        return out, ok

    files = sorted(globmod.glob(args.legs))
    tasks = [(w, o, files, drawn) for w in WIDTHS for o in (False, True)]
    if args.workers > 1:
        with Pool(args.workers) as pool:
            results = pool.map(price_cell, tasks)
    else:
        results = [price_cell(t) for t in tasks]
    out = {"legs_files": len(files), "workers": args.workers, "cells": {}}
    for width, ordered, docs in sorted(results):
        c = set(docs)
        g, ok = gate(c)
        mode = "ordered" if ordered else "unordered"
        cell = {"docs": len(c), **score(c), "gate": g,
                "mb_gate": bool(ok and score(c)["tp"] >= 8)}
        out["cells"][f"F13@{mode}W{width}"] = cell
        print(f"F13 {mode} W={width}: {cell}", flush=True)
    json.dump(out, open(args.out, "w"), indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
