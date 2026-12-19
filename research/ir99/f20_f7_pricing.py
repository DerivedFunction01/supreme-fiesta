#!/usr/bin/env python3
"""Parallel pricing harness for the D1-F20 bound re-derivation and
the D1-F7 swap-contract variant (the re-derivation sequence's two
unpriced forms).

Formation (owner's parallel-form ruling, 2026-12-16): the pricing
cells (record x width) shard across a worker pool; --workers is
priced at fire time from the venue's measured headroom — no
standing cap stands in this code. Serial mode (--workers 1) is
the same code path with a pool of one, so the sharded price is
result-preserving by construction and the desk check proves it
on the in-hand legs.

Hit model: posting-presence over legs parquets (schema: record_id,
posting_seq, doc_id, chunk_index, sentence_index, unit_start_tok,
unit_end_tok, leg_index, leaf_id, start_tok, end_tok, text). A
unit is (doc_id, sentence_index, unit_start_tok, unit_end_tok).

Paths (from the records' expressions, binding the convicted legs):
- D1-F20: the not-designated chain (op.not_designated, tok.this,
  tok.agreement, tok.as, tok.hedging, tok.instruments; NEAR(1)
  hops) co-bound with the swap chain (tok.interest, tok.rate,
  tok.swap) in one unit: inter-chain span gap <= W; the
  ctx.earnings_route leg stands in-unit as context.
- D1-F7 swap-contract variant: the swap-contract chain
  (tok.interest, tok.rate, tok.swap, tok.contract) with
  verb.hold bound within NEAR(W) of the chain's span;
  ctx.embedded stands in-unit as context.

Widths {2, 4, 6, 10}. Verdicts read precision first (rule 14):
the M-b gate per cell (DEV P >= .9, OOS P >= .9, full-face
TP >= 8), then the recall face at each admitted width.

Usage: f20_f7_pricing.py --legs GLOB [--workers N] [--out PATH]
"""
import argparse
import duckdb
import glob as globmod
import hashlib
import json
from collections import defaultdict
from multiprocessing import Pool

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"
WIDTHS = (2, 4, 6, 10)
ND_CHAIN = ["op.not_designated", "tok.this", "tok.agreement",
            "tok.as", "tok.hedging", "tok.instruments"]
SWAP_CHAIN = ["tok.interest", "tok.rate", "tok.swap"]
CONTRACT_CHAIN = ["tok.interest", "tok.rate", "tok.swap", "tok.contract"]


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def chain_span(spans, chain):
    """Widest span of an NEAR(1)-chained leaf sequence in a unit,
    or None. spans: list of (leaf, start, end)."""
    by_leaf = defaultdict(list)
    for leaf, s, e in spans:
        by_leaf[leaf].append((s, e))
    best = None
    def walk(i, cur_s, cur_e):
        nonlocal best
        if i == len(chain):
            if best is None or (cur_e - cur_s) < (best[1] - best[0]):
                best = (cur_s, cur_e)
            return
        for (s, e) in by_leaf.get(chain[i], ()):
            if cur_s is None or max(s - cur_e, cur_s - e) <= 1:
                walk(i + 1, s if cur_s is None else min(cur_s, s),
                     e if cur_e is None else max(cur_e, e))
    walk(0, None, None)
    return best


def gap(a, b):
    return max(b[0] - a[1], a[0] - b[1])


BASE = {"D1-F20": "D1-F20", "D1-F7": "D1-F7::swap-contract"}


def price_cell(task):
    record, width, files, drawn = task
    base = BASE[record]
    con = duckdb.connect()
    con.execute("SET memory_limit='1200MB'")
    units = defaultdict(list)
    ctx = defaultdict(set)
    for p in files:
        try:
            rows = con.execute(
                f"""SELECT doc_id, sentence_index, unit_start_tok,
                    unit_end_tok, leaf_id, start_tok, end_tok
                    FROM read_parquet('{p}')
                    WHERE record_id = ? OR record_id LIKE ?""",
                [base, base + "--%"]).fetchall()
        except Exception:
            continue
        for d, si, a, b, leaf, s, e in rows:
            if d not in drawn:
                continue
            if leaf.startswith("ctx."):
                ctx[d].add(leaf)
            else:
                units[(d, si, a, b)].append((leaf, s, e))
    docs = set()
    for (d, si, a, b), spans in units.items():
        if record == "D1-F20":
            nd = chain_span(spans, ND_CHAIN)
            sw = chain_span(spans, SWAP_CHAIN)
            if nd and sw and gap(nd, sw) <= width and "ctx.earnings_route" in ctx[d]:
                docs.add(d)
        else:  # D1-F7 swap-contract variant
            ch = chain_span(spans, CONTRACT_CHAIN)
            holds = [(s, e) for (leaf, s, e) in spans if leaf == "verb.hold"]
            if ch and holds and any(gap(ch, h) <= width for h in holds) and "ctx.embedded" in ctx[d]:
                docs.add(d)
    return record, width, sorted(docs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True, help="legs parquet glob")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", default=f"{R}/f20-f7-pricing.json")
    args = ap.parse_args()
    import os
    if os.path.exists(REG):
        con = duckdb.connect()
        con.execute(f"ATTACH '{REG}' AS reg (READ_ONLY)")
        gold = dict(con.execute(
            "SELECT cik||'_'||fiscal_year, state FROM reg.current_state "
            "WHERE risk_class='ir'").fetchall())
    else:  # venue form: gold rides as the exported face beside the script
        gold = {k: v for k, v in json.load(
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "gold_ir.json"))).items()}
    import os.path as _osp
    _base = _osp.dirname(_osp.abspath(__file__))
    ff = json.load(open(_osp.join(_base, "fn_features.json")
                        if _osp.exists(_osp.join(_base, "fn_features.json"))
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
    tasks = [(rec, w, files, drawn) for rec in ("D1-F20", "D1-F7") for w in WIDTHS]
    if args.workers > 1:
        with Pool(args.workers) as pool:
            results = pool.map(price_cell, tasks)
    else:
        results = [price_cell(t) for t in tasks]
    out = {"legs_files": len(files), "workers": args.workers, "cells": {}}
    for record, width, docs in sorted(results):
        c = set(docs)
        g, ok = gate(c)
        cell = {"docs": len(c), **score(c), "gate": g,
                "mb_gate": bool(ok and score(c)["tp"] >= 8)}
        out["cells"][f"{record}@W{width}"] = cell
        print(f"{record} W={width}: {cell}", flush=True)
    json.dump(out, open(args.out, "w"), indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
