#!/usr/bin/env python3
"""Full-register scoring of the composed stack (v290 lag line).

Streams the lane-02 collections' legs parquets (per-unit
leaf hits over the full frame), evaluates the struck
composition's standing records in the programme's standing
subset form (a doc carries a record iff some unit's leaf
set covers the record's leaf_patterns), and scores the
composed claim against the full decided IR register
(gold_full_ir.json: every current_state row, risk_class
ir). Faces: ALL, per era branch (the doc's fiscal year
under the standing branch bounds), per record. Records
the legs do not cover are named, never silently zeroed.
The drawn face remains the bar frame; this is a
generalization read.

Usage: full_register_score.py --legs GLOB
"""
import glob as globmod
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"
BRANCHES = [(2000, "pre133"), (2008, "fas133"), (2012, "fas161"),
            (2018, "offsetting"), (9999, "asu2017")]


def branch_of(doc):
    fy = int(doc.rsplit("_", 1)[1])
    for hi, name in BRANCHES:
        if fy <= hi:
            return name
    return "asu2017"


def ekey(rec):
    base = rec.rsplit("--", 1)[0] if "--" in rec else rec
    if "::" in base:
        h, v = base.split("::", 1)
        return h + "::" + v.replace("_", "-")
    return base


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    def beside(name, fallback):
        p = os.path.join(here, name)
        return p if os.path.exists(p) else fallback

    gold = json.load(open(beside("gold_full_ir.json", f"{R}/gold_full_ir.json")))
    decided = {d: s for d, s in gold.items() if s != "UNRESOLVED"}
    gold_active = {d for d, s in decided.items() if s == "ACTIVE_YE"}
    print("decided IR docs:", len(decided), "| active:", len(gold_active),
          flush=True)

    battery = {}
    for name in ("d1", "d2", "d3", "d4"):
        data = json.load(open(beside(f"fireable/{name}.json",
                                     f"{R}/fireable/{name}.json")))
        entries = data if isinstance(data, list) else data["records"]
        for e in entries:
            key = e["form_id"] + ("::" + e["variant"].replace("_", "-")
                                  if e.get("variant") else "")
            lp = e.get("leaf_patterns") or {}
            battery[key] = set(lp.keys()) if isinstance(lp, dict) else set(lp)

    ff = json.load(open(beside("fn_features.json", f"{R}/fn_features.json")))
    standing = set()
    for recs in ff["doc_records"].values():
        standing |= {ekey(r) for r in recs}
    standing = {r for r in standing if r in battery}
    print("standing records with battery forms:", len(standing), flush=True)

    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=4")
    unit_leaves = defaultdict(set)
    leg_records = set()
    parsed_docs = set()
    files = sorted(globmod.glob(args.legs))
    for i, p in enumerate(files):
        try:
            rows = con.execute(
                f"""SELECT record_id, doc_id, chunk_index, sentence_index,
                    unit_start_tok, unit_end_tok, leaf_id
                    FROM read_parquet('{p}')""").fetchall()
        except Exception as exc:
            print("skip", p.rsplit("/", 1)[-1], type(exc).__name__, flush=True)
            continue
        for rid, doc, ci, si, us, ue, leaf in rows:
            parsed_docs.add(doc)
            rec = ekey(rid)
            if rec in standing:
                leg_records.add(rec)
                unit_leaves[(rec, doc, ci, si, us, ue)].add(leaf)
        if (i + 1) % 100 == 0:
            print(f"legs {i + 1}/{len(files)}", flush=True)
    rec_docs = defaultdict(set)
    for (rec, doc, *_), leaves in unit_leaves.items():
        if battery[rec] <= leaves:
            rec_docs[rec].add(doc)
    claimed = set()
    for rec in standing:
        claimed |= rec_docs.get(rec, set())
    claimed &= set(decided)

    def score(c, part_docs=None):
        s = c if part_docs is None else c & part_docs
        ga = gold_active if part_docs is None else gold_active & part_docs
        tp = len(s & ga); fp = len(s - ga); fn = len(ga - s)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4) if tp + fn else None}

    out = {"basis": "composed stack (the struck composition's standing "
                    "records) evaluated over the lane-02 legs products in "
                    "the subset form, scored against the full decided IR "
                    "register; UNRESOLVED rows excluded; the drawn face "
                    "remains the bar frame",
           "decided_docs": len(decided), "gold_active": len(gold_active),
           "records_covered": sorted(rec_docs),
           "records_uncovered": sorted(standing - set(rec_docs)),
           "composed": score(claimed),
           "parsed_face": {
               "basis": "the HF-seeded-face analog on our frame: the "
                        "denominator restricted to decided docs whose "
                        "filings stand parsed in the hit store (docs "
                        "appearing in the legs products)",
               "parsed_decided": len(set(decided) & parsed_docs),
               "parsed_active": len(gold_active & parsed_docs),
               "composed": score(claimed, set(decided) & parsed_docs)},
           "per_era": {}, "per_record": {}}
    eras = defaultdict(set)
    for d in decided:
        eras[branch_of(d)].add(d)
    for era, docs in sorted(eras.items()):
        out["per_era"][era] = score(claimed, docs)
    for rec in sorted(rec_docs):
        out["per_record"][rec] = score(rec_docs[rec] & set(decided))
    json.dump(out, open(os.path.join(here, "full-register-score-20261217.json"), "w"),
              indent=1)
    print("composed full-register:", out["composed"], flush=True)
    print("saved full-register-score-20261217.json", flush=True)


if __name__ == "__main__":
    main()
