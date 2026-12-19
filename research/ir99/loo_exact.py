#!/usr/bin/env python3
"""Exact LOO ablation over the standing rule set
(lag commission 2026-12-18, fork v382 re-derived).

For every folded battery record in the standing set:
composed face with the record vs without it (exact set
ablation on the drawn face, DEV/OOS/ALL). Strict
0-TP-loss records are prune candidates; each candidate
is checked against the comparison face — its claims
outside the drawn face scored on full-register gold
(the local equivalent of the fork's gen2 gate: a record
carrying ACTIVE_YE docs on the full register is not a
global 0-TP rule and is flagged, not pruned). FP yield
is priced for every candidate. Prunes are reported,
never applied here.

Usage: loo_exact.py [--out PATH]
"""
import hashlib
import json
import os
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def fold(rec):
    base = rec.rsplit("--", 1)[0] if "--" in rec else rec
    if "::" in base:
        h, v = base.split("::", 1)
        return h + "::" + v.replace("_", "-")
    return base


def face(claims, gold_active, part):
    sel = claims if part == "ALL" else \
        {d for d in claims if split(d) == part}
    ga = gold_active if part == "ALL" else \
        {d for d in gold_active if split(d) == part}
    tp = len(sel & ga)
    fp = len(sel - ga)
    return {"tp": tp, "fp": fp,
            "P": round(tp / (tp + fp), 4) if tp + fp else None,
            "R": round(tp / len(ga), 4) if ga else None}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "loo-stage/loo-exact-20261218.json")
    args = ap.parse_args()

    gold = json.load(open(f"{R}/gold_ir.json"))
    ff = json.load(open(f"{R}/fn_features.json"))
    drawn = set(ff["drawn"])
    gold_active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    comp = json.load(open(f"{R}/composition-claimed-20261213.json"))
    gated = set(comp["gated"])
    full = json.load(open(f"{R}/gold_full_ir.json"))
    # gold_full_ir.json shape: {doc: state} or rows; normalize
    if isinstance(full, dict):
        full_state = full
    else:
        full_state = {r["doc"]: r["state"] for r in full}

    rec_drawn = defaultdict(set)
    rec_outside = defaultdict(set)
    for doc, recs in ff["doc_records"].items():
        for r in recs:
            f = fold(r)
            if doc in drawn:
                rec_drawn[f].add(doc)
            else:
                rec_outside[f].add(doc)
    standing = {r: ds for r, ds in rec_drawn.items() if ds & gated}
    print("standing records:", len(standing), flush=True)

    base = {p: face(gated, gold_active, p) for p in ("DEV", "OOS", "ALL")}
    print("composed base:", base["ALL"], flush=True)

    rows = []
    for r, docs in sorted(standing.items()):
        without = gated - docs
        wf = {p: face(without, gold_active, p)
              for p in ("DEV", "OOS", "ALL")}
        dtp = base["ALL"]["tp"] - wf["ALL"]["tp"]
        dfp = base["ALL"]["fp"] - wf["ALL"]["fp"]
        row = {"record": r, "claims": len(docs),
               "dTP_all": dtp, "dFP_all": dfp,
               "dTP_dev": base["DEV"]["tp"] - wf["DEV"]["tp"],
               "dTP_oos": base["OOS"]["tp"] - wf["OOS"]["tp"],
               "strict_zero_tp_loss": dtp == 0}
        if dtp == 0:
            outside = rec_outside.get(r, set())
            full_tp = sum(1 for d in outside
                          if full_state.get(d) == "ACTIVE_YE")
            row["comparison"] = {
                "outside_claims": len(outside),
                "full_register_ACTIVE_YE": full_tp,
                "disposition": "FLAG-carries-full-register-TP"
                if full_tp > 0 else "prune-candidate-clean"}
        rows.append(row)

    cands = [r for r in rows if r["strict_zero_tp_loss"]]
    clean = [r for r in cands
             if r["comparison"]["disposition"] == "prune-candidate-clean"]
    flagged = [r for r in cands
               if r["comparison"]["disposition"] != "prune-candidate-clean"]
    # joint prune of the clean set (ablations interact)
    joint_without = gated - set().union(
        *[standing[r["record"]] for r in clean]) if clean else gated
    joint = face(joint_without, gold_active, "ALL")
    result = {
        "basis": "exact set ablation per folded record on the "
                 "drawn face; strict 0-TP-loss on ALL; comparison "
                 "check = candidate's non-drawn claims scored on "
                 "full-register gold (gold_full_ir.json); prunes "
                 "reported, not applied",
        "composed_base": base,
        "records_ablated": len(rows),
        "strict_zero_tp_loss": len(cands),
        "prune_candidates_clean": [
            {"record": r["record"], "dFP_all": r["dFP_all"]}
            for r in clean],
        "flagged_full_register": [
            {"record": r["record"], "dFP_all": r["dFP_all"],
             "full_register_ACTIVE_YE":
                 r["comparison"]["full_register_ACTIVE_YE"]}
            for r in flagged],
        "joint_clean_prune_face": {
            "face": joint,
            "dTP": base["ALL"]["tp"] - joint["tp"],
            "dFP": base["ALL"]["fp"] - joint["fp"]},
        "rows": rows}
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(result, open(args.out, "w"), indent=1)
    print("strict 0-TP-loss:", len(cands),
          "| clean prune candidates:", len(clean),
          "| flagged (full-register TP):", len(flagged))
    print("clean FP yield (sum of individual dFP):",
          sum(r["dFP_all"] for r in clean))
    print("joint clean prune:", result["joint_clean_prune_face"])
    print("saved", args.out)


if __name__ == "__main__":
    main()
