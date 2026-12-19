#!/usr/bin/env python3
"""Comparative-year pin sweep, local form (v330-v331
lag line). Our standing forms carry no {fy} pin
construct (verified by census: the battery and the
sentence-line harnesses contain no fy / fy_m1 / fy_p1
pin; era branching is the pin form). The transferable
desk half prices FY sub-window variants of each
legs-covered standing record: single-year pins
(FY == y) and dual-year windows (FY in {y, y+1})
against the record's full face, screened by the
fork's acceptance gate in our terms: a variant is a
pure-Pareto restriction iff dTP == 0 and dFP < 0 on
ALL with no OOS FP increase (zero OOS bleed). The
expansion half of the fork's sweep (pins ADDING
out-of-window docs) needs firings outside each
record's era window, which the era-scoped collections
never captured; it is a venue/EFTS leg, not priced
here, and the table states that basis.

Usage: fy_pin_sweep.py --legs GLOB
"""
import glob as globmod
import hashlib
import json
import os
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def fy(doc):
    return int(doc.rsplit("_", 1)[-1])


def face(claims, ga):
    out = {}
    for part in ("DEV", "OOS", "ALL"):
        s = claims if part == "ALL" else {d for d in claims if split(d) == part}
        g = ga if part == "ALL" else {d for d in ga if split(d) == part}
        tp, fp = len(s & g), len(s - g)
        out[part] = {"tp": tp, "fp": fp,
                     "P": round(tp / (tp + fp), 4) if tp + fp else None,
                     "R": round(tp / len(g), 4) if g else None}
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    gold = json.load(open(f"{R}/gold_ir.json"))
    ff = json.load(open(f"{R}/fn_features.json"))
    drawn = set(ff["drawn"])
    ga = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    rec_docs = defaultdict(set)
    for p in sorted(globmod.glob(args.legs)):
        cur = con.execute(
            f"SELECT DISTINCT record_id, doc_id FROM read_parquet('{p}')")
        while True:
            rows = cur.fetchmany(8000)
            if not rows:
                break
            for rec, d in rows:
                if d in drawn:
                    rec_docs[rec].add(d)
    out = {"basis": "FY sub-window variants per legs-covered record; expansion half unpriceable from era-scoped collections (venue/EFTS leg)",
           "records": {}}
    n_pareto = 0
    for rec, docs in sorted(rec_docs.items()):
        base = face(docs, ga)
        years = sorted({fy(d) for d in docs})
        variants = {}
        for y in years:
            for name, win in ((f"fy=={y}", {y}), (f"fy in {{{y},{y + 1}}}", {y, y + 1})):
                sub = {d for d in docs if fy(d) in win}
                if not sub or sub == docs:
                    continue
                f = face(sub, ga)
                if (f["ALL"]["tp"] == base["ALL"]["tp"] and f["ALL"]["fp"] < base["ALL"]["fp"]
                        and f["OOS"]["fp"] <= base["OOS"]["fp"]):
                    variants[name] = f
                    n_pareto += 1
        out["records"][rec] = {"base": base, "years": years,
                               "pareto_restrictions": variants}
    json.dump(out, open(os.path.join(here, "fy-pin-sweep-20261217.json"), "w"), indent=1)
    print("records swept:", len(rec_docs), "| pure-Pareto restriction variants:", n_pareto, flush=True)
    print("saved fy-pin-sweep-20261217.json", flush=True)


if __name__ == "__main__":
    main()
