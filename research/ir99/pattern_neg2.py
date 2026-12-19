#!/usr/bin/env python3
"""Precomputed compound non-use pattern sweep at pattern
scale (exe-pattern-neg; fork v272-v280 form, re-derived).

The pattern set is PRECOMPUTED — the full closed-vocabulary
pair grid x widths 2-6, not derived per rule — and applied
at stack scale: a claimed doc is excluded when any of its
posting units carries the pair within the width. Faces per
pattern: the struck stack minus excluded docs, DEV/OOS/ALL.
DEV selection is pure-Pareto (FP down, TP held); adoption
requires the OOS face pure-Pareto as well. The composed
face of all DEV-selected patterns applied together is
priced on both halves.

Texts face: the collected postings' unit texts for the
drawn docs (the cascade's posting units); claimed docs
with no unit texts on that face cannot be excluded and are
counted on the record.

Usage: pattern_neg.py --postings GLOB [--workers N]
       [--out PATH]
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict
from multiprocessing import Pool

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"
NEG = ["no", "not", "never", "none"]
STATE = ["outstanding", "designated", "longer", "effect", "force"]
CESS = ["terminated", "expired", "matured", "settled", "converted"]
REM = ["outstanding", "remaining", "balance"]
PAIRS = sorted({(a, b) for a in NEG for b in STATE}
               | {(a, b) for a in CESS for b in REM})
WIDTHS = (2, 3, 4, 5, 6)
TOKRE = re.compile(r"[a-z0-9]+")


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def pair_min_gap(tokens, x, y):
    xs = [i for i, t in enumerate(tokens) if t == x]
    if not xs:
        return None
    ys = [i for i, t in enumerate(tokens) if t == y]
    if not ys:
        return None
    return min(abs(i - j) - 1 for i in xs for j in ys)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--postings", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=f"{R}/pattern-neg-20261217.json")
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

    # single-process streaming form (the pooled form wedged:
    # workers died and the parent blocked on collection with
    # ~0 CPU in 43 min; written off and re-fired in this form).
    # State: per (doc, pair) the minimum gap over its units;
    # every width's excluded set derives from that one pass.
    files = sorted(globmod.glob(args.postings))
    con2 = duckdb.connect()
    con2.execute("SET threads=4")
    min_gap = defaultdict(dict)
    for p in files:
        rows = con2.execute(
            f"""SELECT doc_id, unit_text FROM read_parquet('{p}')
                WHERE unit_text IS NOT NULL""").fetchall()
        for d, t in rows:
            if d not in gated:
                continue
            toks = TOKRE.findall(t.lower())
            st = min_gap[d]
            for pair in PAIRS:
                g = pair_min_gap(toks, pair[0], pair[1])
                if g is not None and (pair not in st or g < st[pair]):
                    st[pair] = g
        print("streamed", p.rsplit("/", 1)[-1], flush=True)
    covered = set(min_gap)
    print("gated docs:", len(gated), "| with unit texts:", len(covered), flush=True)

    def score(c, part):
        ga = gold_active if part == "ALL" else \
            {d for d in gold_active if split(d) == part}
        sel = c if part == "ALL" else {d for d in c if split(d) == part}
        tp = len(sel & ga); fp = len(sel - ga); fn = len(ga - sel)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    base = {p: score(gated, p) for p in ("DEV", "OOS", "ALL")}
    results = {}
    selected_excl = set()
    for (x, y) in PAIRS:
        # per width, excluded docs (monotone in width)
        for w in WIDTHS:
            excl = {d for d in covered
                    if min_gap[d].get((x, y), 99) <= w}
            excl &= gated
            if not excl:
                continue
            faces = {p: score(gated - excl, p) for p in ("DEV", "OOS", "ALL")}
            dev, oos = faces["DEV"], faces["OOS"]
            selected = (dev["fp"] < base["DEV"]["fp"]
                        and dev["tp"] == base["DEV"]["tp"])
            adopted = bool(selected and oos["fp"] < base["OOS"]["fp"]
                           and oos["tp"] == base["OOS"]["tp"])
            key = f"{x}+{y}|w{w}"
            results[key] = {"excluded": len(excl), "faces": faces,
                            "selected_dev": selected, "adopted": adopted}
            if selected:
                selected_excl |= excl
            if selected or adopted:
                print(f"{key}: DEV FP {base['DEV']['fp']}->{dev['fp']} TP "
                      f"{base['DEV']['tp']}->{dev['tp']} | OOS FP "
                      f"{base['OOS']['fp']}->{oos['fp']} TP "
                      f"{base['OOS']['tp']}->{oos['tp']} | sel {selected} adopt {adopted}",
                      flush=True)
    composed = {p: score(gated - selected_excl, p) for p in ("DEV", "OOS", "ALL")}
    json.dump({"basis": "precomputed pair grid x widths applied at stack "
                        "scale over the collected postings' unit texts",
               "gated_docs": len(gated), "docs_with_texts": len(covered),
               "base": base, "composed_selected": composed,
               "results": results}, open(args.out, "w"), indent=1)
    print("patterns priced:", len(results), "| composed:", composed, flush=True)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
