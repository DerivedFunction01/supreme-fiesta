#!/usr/bin/env python3
"""Ordered Within clause fences on single-rule-hit docs
(lag-closing leg (b); fork v227-v230, plan rule 13 —
re-derived on our frame, precision first under rule 14).

Universe: the drawn face. A doc is single-hit when exactly
one folded battery record claims it (fn_features doc_records
folded at the branch/variant marks --, ::, #). On our frame
that universe is 41 docs — thin, and stated on the output
face (the phrase-cache frontier face carries none: every
frontier doc is claimed by five or more folded records).
Texts: the collected postings' unit_text for those docs.

Candidate fences are ordered token bigrams (x -> y) within
one unit, y in the exit vocabulary, derived from DEV
single-hit FP docs (x in at least 2 such docs — the universe
is small). A fence removes the single-hit docs carrying it.
Admissibility (the fork's discipline restated): DEV TP loss
0 and DEV FP removal >= 1 on this thin universe, each fence
then read on OOS and ALL; the composed face is read over the
struck stack (composition-claimed gated set).

Usage: fence_price.py --postings GLOB [--out PATH]
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import Counter, defaultdict

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"
EXIT = {"expired", "expires", "terminated", "terminates",
        "cancelled", "canceled", "lapsed", "redeemed", "matured",
        "settled", "unwound", "discontinued"}
TOK = re.compile(r"[a-z0-9][a-z0-9\-']*")


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def base(r):
    return r.split("--")[0].split("::")[0].split("#")[0]


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--postings", required=True)
    ap.add_argument("--out", default=f"{R}/within-fences-20261216.json")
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
    folded = {d: {base(r) for r in recs}
              for d, recs in ff["doc_records"].items() if d in drawn}
    single = {d for d, rs in folded.items() if len(rs) == 1}

    con = duckdb.connect()
    con.execute("SET memory_limit='1200MB'")
    doc_bg = defaultdict(set)
    for p in sorted(globmod.glob(args.postings)):
        try:
            rows = con.execute(
                f"SELECT doc_id, unit_text FROM read_parquet('{p}')").fetchall()
        except Exception:
            continue
        for d, txt in rows:
            if d in single and txt:
                toks = TOK.findall(txt.lower())
                for i in range(len(toks) - 1):
                    if toks[i + 1] in EXIT:
                        doc_bg[d].add((toks[i], toks[i + 1]))
    dev_fp = {d for d in single if split(d) == "DEV" and d not in gold_active}
    cand = Counter()
    for d in dev_fp:
        for bg in doc_bg[d]:
            cand[bg] += 1
    fences = {}
    for bg, n in cand.items():
        if n < 2:
            continue
        removed = {d for d in single if bg in doc_bg[d]}
        face = {}
        for part in ("DEV", "OOS", "ALL"):
            sel = removed if part == "ALL" else \
                {d for d in removed if split(d) == part}
            face[part] = {"removed_tp": len(sel & gold_active),
                          "removed_fp": len(sel - gold_active)}
        if face["DEV"]["removed_tp"] == 0 and face["DEV"]["removed_fp"] >= 1:
            fences[f"{bg[0]}->{bg[1]}"] = face
        print(f"fence {bg}: DEV -{face['DEV']['removed_fp']}FP/"
              f"{face['DEV']['removed_tp']}TP OOS -{face['OOS']['removed_fp']}FP/"
              f"{face['OOS']['removed_tp']}TP", flush=True)
    removed_all = set()
    for name in fences:
        x, y = name.split("->")
        removed_all |= {d for d in single if (x, y) in doc_bg[d]}
    comp = json.load(open(beside("composition-claimed-20261213.json",
                                 f"{R}/composition-claimed-20261213.json")))
    stack = set(comp["gated"])

    def score(c):
        tp = len(c & gold_active); fp = len(c - gold_active)
        fn = len(gold_active - c)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    out = {"basis": f"drawn face; single-hit (folded) {len(single)} docs, "
                    f"texts read for {len(doc_bg)} of them",
           "fences_admissible": fences,
           "composed_removed": {"docs": len(removed_all),
                                "tp": len(removed_all & gold_active),
                                "fp": len(removed_all - gold_active)},
           "stack_before": score(stack),
           "stack_after": score(stack - removed_all)}
    json.dump(out, open(args.out, "w"), indent=1)
    print(json.dumps({k: out[k] for k in
                      ("basis", "composed_removed", "stack_before", "stack_after")}),
          flush=True)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
