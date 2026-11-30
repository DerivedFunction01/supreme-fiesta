#!/usr/bin/env python3
"""Peel-gate formalization — pass 1 (second math proposal, item 2b).

Every candidate priced in a landed pipeline output is re-gated
under the Beta-Binomial credible-bound peel form against the
standing support-floor gate:

  standing:  precision >= .80 and firings >= 3 (in the candidate's
             own priced direction)
  peel:      posterior Beta(hits + 1, misses + 1) on p = the
             ACTIVE share among the candidate's firings;
             peel ACTIVE   when LCB95(p) >= 1 - eps+
             peel INACTIVE when UCB95(p) <= eps-
             (eps grid {.05, .10, .20}, uniform prior)

A candidate priced toward ACTIVE carries p-hat = its precision;
a candidate priced toward INACTIVE carries p-hat = 1 - precision.
The two peel statements are one statement in the candidate's own
direction: the credible bound on the ACTIVE share excludes the
middle. Output: per (basis, leg) the standing survivors, the peel
survivors per eps, and the disagreement sets in both directions.

    peel_gates.py <pipeline-output.json> <out.json>

Requires: scipy (beta quantiles).
"""
from __future__ import annotations

import json
import sys

from scipy.stats import beta as beta_dist

EPS_GRID = (0.05, 0.10, 0.20)


def peel_verdict(firings, hits_active, eps):
    """hits_active: firings whose true state is ACTIVE_YE."""
    if firings <= 0:
        return None
    a, b = hits_active + 1, firings - hits_active + 1
    lcb = beta_dist.ppf(0.05, a, b)
    ucb = beta_dist.ppf(0.95, a, b)
    if lcb >= 1 - eps:
        return "ACTIVE"
    if ucb <= eps:
        return "INACTIVE"
    return None


def standing(price):
    return (price.get("precision") is not None
            and price["precision"] >= 0.80
            and price.get("firings", 0) >= 3)


def candidates_from(result):
    """Yield (basis, leg, label, firings, hits_in_priced_direction,
    priced_direction)."""
    for bname, res in (result.get("ranking") or {}).items():
        target = "ACTIVE_YE" if bname.startswith("A-") else "INACTIVE"
        for method, mres in res["methods"].items():
            for c in mres["candidates"]:
                p = c["price"]
                if p.get("firings"):
                    yield (bname, f"ranking.{method}", c["term"],
                           p["firings"],
                           int(round(p["precision"] * p["firings"])),
                           target)
    for bname, res in (result.get("combinations") or {}).items():
        target = "ACTIVE_YE" if bname.startswith("A-") else "INACTIVE"
        for r in res.get("assoc_rules", []):
            p = r["price"]
            if p.get("firings"):
                yield (bname, "combinations.assoc",
                       "+".join(r["leaves"]), p["firings"],
                       int(round(p["precision"] * p["firings"])), target)
        for r in res.get("tree_paths", []):
            p = r["price"]
            if p.get("firings"):
                label = "&".join(
                    f"{c['leaf']}={int(bool(c['fires']))}"
                    for c in r["conditions"])
                yield (bname, "combinations.tree", label, p["firings"],
                       int(round(p["precision"] * p["firings"])), target)
    for bname, res in (result.get("combination_plus") or {}).items():
        target = "ACTIVE_YE" if bname.startswith("A-") else "INACTIVE"
        for section in ("assoc_rules", "tree_paths"):
            for r in res.get(section, []):
                p = r.get("price") or {}
                if p.get("firings"):
                    items = r.get("features") or [
                        c.get("leaf") or c.get("feature")
                        for c in r.get("conditions", [])]
                    yield (bname, f"plus.{section}", "+".join(
                        str(x) for x in items), p["firings"],
                        int(round(p["precision"] * p["firings"])), target)
    for entry in result.get("pass1_candidate_prices") or []:
        for bname, p in (entry.get("prices") or {}).items():
            if isinstance(p, dict) and p.get("firings"):
                target = "ACTIVE_YE" if bname.startswith("A-") else "INACTIVE"
                yield (bname, "pass1", entry["phrase"], p["firings"],
                       int(round(p["precision"] * p["firings"])), target)


def main():
    result = json.load(open(sys.argv[1]))
    out = {"form": "Beta-Binomial credible-bound peel gates vs the "
                   "standing support-floor gate, over every priced "
                   "candidate in the input pipeline output; uniform "
                   "Beta(1,1) prior; eps grid {.05, .10, .20}",
           "bases": {}}
    totals = {e: {"peel_only": 0, "standing_only": 0, "both": 0}
              for e in EPS_GRID}
    for bname, leg, label, firings, hits_dir, target in candidates_from(result):
        hits_active = hits_dir if target == "ACTIVE_YE" else firings - hits_dir
        rec = out["bases"].setdefault(bname, {"candidates": 0,
                                              "standing_survivors": [],
                                              "peel": {}})
        rec["candidates"] += 1
        price = {"firings": firings,
                 "precision": round(hits_dir / firings, 3)}
        if standing(price):
            rec["standing_survivors"].append(label)
        for eps in EPS_GRID:
            key = str(eps)
            prec = rec["peel"].setdefault(
                key, {"survivors": [], "peel_only": [],
                      "standing_only": []})
            v = peel_verdict(firings, hits_active, eps)
            peeled = (v == "ACTIVE") if target == "ACTIVE_YE" else (v == "INACTIVE")
            if peeled:
                prec["survivors"].append(label)
            if peeled and not standing(price):
                prec["peel_only"].append(
                    {"label": label, "leg": leg, "firings": firings,
                     "precision": price["precision"]})
                totals[eps]["peel_only"] += 1
            if standing(price) and not peeled:
                prec["standing_only"].append(
                    {"label": label, "leg": leg, "firings": firings,
                     "precision": price["precision"]})
                totals[eps]["standing_only"] += 1
            if peeled and standing(price):
                totals[eps]["both"] += 1
    out["totals"] = {str(k): v for k, v in totals.items()}
    json.dump(out, open(sys.argv[2], "w"), indent=1)
    print("totals:", out["totals"])
    for bname, rec in out["bases"].items():
        print(bname, "candidates", rec["candidates"],
              "standing survivors", len(rec["standing_survivors"]),
              {e: len(rec["peel"][e]["survivors"]) for e in rec["peel"]})


if __name__ == "__main__":
    main()
