#!/usr/bin/env python3
"""Candidate-catalog reconciliation (v323+ lag line,
local equivalent of the fork's 406-candidate
reconciliation 16/81/272/37).

Our catalog: the 1,748-candidate cascade catalog
(v232-v245). Each candidate is classified against the
standing record:
- covered: dedupe flag covered_by_live (its anchor
  form stands in the live battery/stack inventory);
- priced_not_adopted: not covered, and its anchor was
  priced in a named pass at this seat (FN enrichment,
  scoped-neg mining, cross-class LOO, decision-layer
  veto set) without adoption;
- untested: neither;
- blocked: the fork's class is pre-2001-blocked; our
  catalog branches every candidate over all five eras
  uniformly, so no candidate is era-blocked in this
  form -- recorded as 0 with the reason, not silently.
"""
import json
import os
from collections import Counter

R = "/home/hatch/workspace/ir99-research"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    cat = json.load(open(f"{R}/cascade-catalog-20261217.json"))
    priced = set()
    fn = json.load(open(f"{R}/fn-enrich-20261217.json")) if os.path.exists(f"{R}/fn-enrich-20261217.json") else {}
    for cls_tbl in (fn.get("classes") or {}).values():
        for ph in (cls_tbl.get("phrases") or {}):
            priced.add(ph)
    sn = "/home/hatch/workspace/tmp-gate/sn-stage/scoped-neg-mine-20261217.json"
    if os.path.exists(sn):
        t = json.load(open(sn))
        for cls_tbl in t["classes"].values():
            priced |= set(cls_tbl["candidates"].keys())
    lx = "/home/hatch/workspace/tmp-gate/lx-stage/loo-xclass-20261217.json"
    if os.path.exists(lx):
        t = json.load(open(lx))
        for cls, tbl in t.items():
            if isinstance(tbl, dict):
                for p in tbl.get("pure_pareto_prunes", []):
                    priced.add(p["phrase"])
    rows = []
    counts = Counter()
    by_class = {}
    for cand in cat["candidates"]:
        if cand["dedupe"] == "covered_by_live":
            cls4 = "covered"
        elif cand["anchor"] in priced:
            cls4 = "priced_not_adopted"
        else:
            cls4 = "untested"
        counts[cls4] += 1
        by_class.setdefault(cand["risk_class"], Counter())[cls4] += 1
        rows.append({"candidate_id": cand["candidate_id"], "class": cls4,
                     "risk_class": cand["risk_class"], "anchor": cand["anchor"],
                     "lifecycle": cand["lifecycle"]})
    out = {"basis": "cascade catalog 1,748 reconciled against the live inventory + priced-anchor record",
           "totals": dict(counts), "blocked": 0,
           "blocked_reason": "catalog branches every candidate over all five eras uniformly; no per-candidate era block exists in this form",
           "by_class": {k: dict(v) for k, v in by_class.items()},
           "rows": rows}
    json.dump(out, open(os.path.join(here, "catalog-recon-20261217.json"), "w"), indent=1)
    print("totals:", dict(counts), "| by_class:", out["by_class"], flush=True)
    print("saved catalog-recon-20261217.json", flush=True)


if __name__ == "__main__":
    main()
