#!/usr/bin/env python3
"""Pure-positional Within-span scorer (lag-closing leg (a) +
the density-gated cap form, leg (c); fork v227/v231, plan
rule 13 — re-derived on our frame; the fork's code is a
specimen, text-read only).

The scorer evaluates clauses over posting units positionally
— span co-presence within a unit, unordered NEAR by symmetric
span gap, ordered NEAR by forward gap — from legs spans only:
no regex over text, no sentence-end dependence (the unit is
the span; positions are token indices).

Equivalence face (leg a): for each battery record named, the
Within doc set (docs with one unit carrying at least one span
of every leaf in the record's leaf set) is compared against
the standing scorer's doc set for that record (fn_features).
Identity is expected exactly on the records whose semantics
are unit-level co-presence; divergences are reported per
record, not smoothed.

Density-gated cap form (leg c), the ir_cap_max_not pattern
re-derived: a doc carries the form iff some unit carries
ENear(interest, rate, 2) and ENear(rate, caps, 2) sharing the
rate span, and the doc carries the phrase "notional
principal" (read over the phrase cache's token sequences;
basis named in the output). Scored against IR gold.

Usage: within_span.py --legs GLOB --cache CACHE.json
       [--workers N] [--out PATH]
"""
import argparse
import ast
import duckdb
import glob as globmod
import hashlib
import json
import os
from collections import defaultdict
from multiprocessing import Pool

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def gap(u, v):
    return max(v[0] - u[1], u[0] - v[1])


def load_units(task):
    files, drawn = task
    con = duckdb.connect()
    con.execute("SET memory_limit='1200MB'")
    units = defaultdict(list)
    rec_units = {}
    for p in files:
        try:
            rows = con.execute(
                f"""SELECT record_id, doc_id, sentence_index, unit_start_tok,
                    unit_end_tok, leaf_id, start_tok, end_tok, text
                    FROM read_parquet('{p}')""").fetchall()
        except Exception:
            continue
        for rec, d, si, a, b, leaf, s, e, txt in rows:
            if d not in drawn:
                continue
            units[(d, si, a, b)].append((leaf, s, e, (txt or "").strip(".,;:()")))
            rec_units.setdefault(rec, {}).setdefault((d, si, a, b), set()).add(leaf)
    return units, rec_units


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=f"{R}/within-span-20261216.json")
    args = ap.parse_args()
    base = os.path.dirname(os.path.abspath(__file__))

    def beside(name, fallback):
        p = os.path.join(base, name)
        return p if os.path.exists(p) else fallback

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
    ff_records = {}
    for d, recs in ff["doc_records"].items():
        for r in recs:
            ff_records.setdefault(r, set()).add(d)

    def ekey(rid):
        # one key form for legs ids, doc_records ids and battery
        # entries: strip the trailing era/branch segment and
        # normalize the variant separator's underscores
        k = rid.rsplit("--", 1)[0] if "--" in rid else rid
        return k.replace("_", "-")

    battery = {}
    for name in ("d1.json",):
        p = beside(f"fireable/{name}", f"{R}/fireable/{name}")
        data = json.load(open(p))
        recs = data if isinstance(data, list) else data["records"]
        for r in recs:
            lp = r.get("leaf_patterns")
            if isinstance(lp, str):
                lp = ast.literal_eval(lp)
            if isinstance(lp, dict) and lp:
                key = r["form_id"]
                if r.get("variant"):
                    key += "::" + r["variant"]
                battery[ekey(key)] = set(lp.keys())
    ff_folded = {}
    for r, ds in ff_records.items():
        ff_folded.setdefault(ekey(r), set()).update(ds)

    files = sorted(globmod.glob(args.legs))
    shards = [files[i::args.workers] for i in range(args.workers) if files[i::args.workers]]
    with Pool(len(shards)) as pool:
        parts = pool.map(load_units, [(s, drawn) for s in shards])
    units = defaultdict(list)
    rec_units = {}
    for u, ru in parts:
        for k, v in u.items():
            units[k].extend(v)
        for rec, m in ru.items():
            dst = rec_units.setdefault(ekey(rec), {})
            for k, v in m.items():
                dst[k] = dst.get(k, set()) | v

    # --- leg (a): Within co-presence identity vs fn_features
    equiv = {}
    for rec, leaves in sorted(battery.items()):
        if rec not in ff_folded:
            continue
        mine = {d for (d, si, a, b), ls in rec_units.get(rec, {}).items()
                if leaves <= ls}
        theirs = ff_folded[rec] & drawn
        equiv[rec] = {"leaves": len(leaves), "within_docs": len(mine),
                      "standing_docs": len(theirs),
                      "identical": mine == theirs,
                      "only_within": len(mine - theirs),
                      "only_standing": len(theirs - mine)}
        print(f"equiv {rec}: within {len(mine)} standing {len(theirs)} "
              f"identical {mine == theirs}", flush=True)

    # --- leg (c): the density-gated cap form
    cache = json.load(open(args.cache))
    docs_phr = cache["phrases"]
    phrase_docs = set()
    for d, phr in docs_phr.items():
        for ph in phr:
            toks = ph.split()
            if any(toks[i] == "notional" and toks[i + 1] == "principal"
                   for i in range(len(toks) - 1)):
                phrase_docs.add(d)
                break
    chain_docs = set()
    for (d, si, a, b), spans in units.items():
        ints = [(s, e) for (l, s, e, t) in spans if l == "tok.interest"]
        rates = [(s, e) for (l, s, e, t) in spans if l == "tok.rate"]
        caps = [(s, e) for (l, s, e, t) in spans
                if l == "tok.cap" or (l == "tok.chain_tail"
                                      and t in ("caps", "cap"))]
        hit = False
        for r_ in rates:
            if any(gap(i, r_) <= 2 for i in ints) and \
               any(gap(r_, c) <= 2 for c in caps):
                hit = True
                break
        if hit:
            chain_docs.add(d)

    def score(c):
        tp = len(c & gold_active); fp = len(c - gold_active)
        fn = len(gold_active - c)
        return {"docs": len(c), "tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    form_docs = chain_docs & phrase_docs
    out = {"legs_files": len(files), "workers": args.workers,
           "equiv": equiv,
           "capform": {
               "phrase_basis": f"phrase cache docs {len(docs_phr)}; "
                               f"phrase docs {len(phrase_docs)}",
               "chain_only_drawn": score(chain_docs),
               "form_chain_and_phrase": score(form_docs),
               "form_docs": sorted(form_docs)}}
    json.dump(out, open(args.out, "w"), indent=1)
    print("capform chain:", out["capform"]["chain_only_drawn"], flush=True)
    print("capform form:", out["capform"]["form_chain_and_phrase"], flush=True)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
