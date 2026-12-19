#!/usr/bin/env python3
"""DEV leave-one-out rule-precision prune audit
(exe-loo-prune; fork v288 form, re-derived).

Every standing record is LOO-scored on DEV alone: the
docs it uniquely claims on DEV, split TP/FP — removing it
moves the composed DEV face by exactly those counts. The
prune set = records at LOO +0/+0 (no unique DEV doc)
whose standing DEV precision (our Check-7 equivalent)
reads <= 0.50. The set is priced against the composed
face on BOTH faces before any cut: a prune is a
composition-level act, and the cut lands only where the
composed face holds TP on both faces (DEV holds by
construction; the OOS unique-doc face decides).

Record ids fold to battery entries as in the standing
harnesses (branch stripped at the last '--', variant
underscores to hyphens).

Usage: loo_prune.py [--out PATH]
"""
import hashlib
import json
import os
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def fold(rec):
    base = rec.rsplit("--", 1)[0] if "--" in rec else rec
    if "::" in base:
        h, v = base.split("::", 1)
        return h + "::" + v.replace("_", "-")
    return base


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=f"{R}/loo-prune-20261217.json")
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

    rec_docs = defaultdict(set)
    claimed_by = defaultdict(set)
    for doc, recs in ff["doc_records"].items():
        for r in recs:
            fr = fold(r)
            rec_docs[fr].add(doc)
            claimed_by[doc].add(fr)

    def score(c, part):
        ga = gold_active if part == "ALL" else \
            {d for d in gold_active if split(d) == part}
        sel = c if part == "ALL" else {d for d in c if split(d) == part}
        tp = len(sel & ga); fp = len(sel - ga); fn = len(ga - sel)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    base = {p: score(gated, p) for p in ("DEV", "OOS", "ALL")}
    table = {}
    prune = []
    for rec, docs in sorted(rec_docs.items()):
        uniq = {d for d in docs if claimed_by[d] <= {rec}}
        row = {"docs": len(docs),
               "per_form": {p: score(docs, p) for p in ("DEV", "OOS", "ALL")},
               "loo_dev": {"tp": len([d for d in uniq
                                      if d in gold_active and split(d) == "DEV"]),
                           "fp": len([d for d in uniq
                                      if d not in gold_active and split(d) == "DEV"])},
               "loo_oos": {"tp": len([d for d in uniq
                                      if d in gold_active and split(d) == "OOS"]),
                           "fp": len([d for d in uniq
                                      if d not in gold_active and split(d) == "OOS"])}}
        table[rec] = row
        dev_p = row["per_form"]["DEV"]["P"]
        if row["loo_dev"] == {"tp": 0, "fp": 0} and dev_p is not None and dev_p <= 0.50:
            prune.append(rec)
    # price the prune set against the composed face
    lost = set()
    for rec in prune:
        lost |= {d for d in rec_docs[rec] if claimed_by[d] <= {rec}}
    after = {p: score(gated - lost, p) for p in ("DEV", "OOS", "ALL")}
    cut_lands = (after["DEV"]["tp"] == base["DEV"]["tp"]
                 and after["OOS"]["tp"] == base["OOS"]["tp"])
    json.dump({"basis": "LOO on DEV over fn_features doc_records folded "
                        "to battery entries; prune = LOO +0/+0 and DEV "
                        "precision <= 0.50; set priced on the composed face",
               "base": base, "prune_set": prune, "prune_after": after,
               "cut_lands": cut_lands, "table": table},
              open(args.out, "w"), indent=1)
    print("records:", len(table), "| prune set:", prune)
    print("base:", {k: (v["tp"], v["fp"]) for k, v in base.items()},
          "| after:", {k: (v["tp"], v["fp"]) for k, v in after.items()},
          "| cut lands:", cut_lands)
    print("saved", args.out)


if __name__ == "__main__":
    main()
