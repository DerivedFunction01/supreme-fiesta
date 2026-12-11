#!/usr/bin/env python3
"""Bake-off entrant legs (a) + (b) on identical bases, one
class shard (lane 03, ML programme at register sufficiency).

Bases: per era, the class's decided cells (current knowns)
whose bodies are held in the named fixture-schema stores;
a basis enters the FEATURE legs only where its ACTIVE and
INACTIVE sides both clear the S.4 floor (30) on held-body
units — sub-floor cells are reported as specimen coverage,
never priced as features (SPEC S.7). Legs on each basis,
over the SAME units and the SAME TF-IDF counts (hoisted,
computed once per basis — the S.7 result-preservation
optimization form):
  (b) KMeans top-terms — kmeans_extract.run_basis (the
      standing instrument, unmodified).
  (a) form-(a) benchmark family — ComplementNB and L2
      logistic regression on the TF-IDF space, split-half
      AUC (two seeded splits, both directions), the
      forma_benchmark discipline.
Every figure carries its (assembly, instrument, bar):
assembly = knowns head + stores named on the output;
instrument = this driver + the standing modules; bar =
split-half AUC for (a), cluster stability/candidates
for (b). Learned scorers never label."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kmeans_extract as km  # noqa: E402

ERAS = ["pre2001", "fas133", "fas161", "offsetting", "asu"]
RESOLVED = ("ACTIVE_YE", "INACTIVE", "EXITED_YE")


def forma_leg(units, X, seed):
    """Split-half CNB + LR AUC, ACTIVE_YE vs INACTIVE."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.naive_bayes import ComplementNB
    y = np.array([1 if u["state"] == "ACTIVE_YE" else 0 for u in units])
    rng = np.random.RandomState(seed)
    out = {}
    for name, make in (("cnb", lambda: ComplementNB()),
                       ("lr", lambda: LogisticRegression(
                           max_iter=1000, C=1.0))):
        aucs = []
        for rep in range(2):
            idx = rng.permutation(len(y))
            half = len(y) // 2
            for tr, te in ((idx[:half], idx[half:]), (idx[half:], idx[:half])):
                if len(set(y[tr])) < 2 or len(set(y[te])) < 2:
                    continue
                m = make()
                m.fit(X[tr], y[tr])
                p = (m.predict_proba(X[te])[:, 1]
                     if hasattr(m, "predict_proba")
                     else m.decision_function(X[te]))
                aucs.append(float(roc_auc_score(y[te], p)))
        out[name] = round(float(np.mean(aucs)), 4) if aucs else None
        out[name + "_splits"] = len(aucs)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--stores", required=True,
                    help="comma-separated fixture-schema sqlite paths")
    ap.add_argument("--class", dest="cls", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--seed", type=int, default=20261205)
    a = ap.parse_args()
    stores = [s.strip() for s in a.stores.split(",") if s.strip()]
    rows = [r for r in csv.DictReader(open(a.knowns))
            if r["risk_class"] == a.cls and r["state"] in RESOLVED]
    caches = {s: {} for s in stores}
    units = []
    no_body = 0
    for r in rows:
        text = None
        for s in stores:
            text = km.body_text(s, r["accession"], caches[s])
            if text is not None:
                break
        fy = int(r["fiscal_year"])
        u = {"cik": r["cik"], "fy": fy, "accession": r["accession"],
             "class": a.cls, "state": r["state"], "era": km.era_of(fy),
             "windows": [], "no_body": text is None}
        if text is not None:
            u["windows"] = km.span_windows(text)
        else:
            no_body += 1
        units.append(u)
    battery = set()
    try:
        sys.path.insert(0, str(HERE.parent))
        from families.battery import battery_phrases
        battery = battery_phrases()
    except Exception as exc:  # battery only marks known phrases
        print("battery unavailable:", exc)
    results = []
    for era in ERAS:
        cell = [u for u in units if u["era"] == era
                and u["state"] in ("ACTIVE_YE", "INACTIVE")]
        held = [u for u in cell if not u["no_body"]]
        n_act = sum(1 for u in held if u["state"] == "ACTIVE_YE")
        n_ina = sum(1 for u in held if u["state"] == "INACTIVE")
        entry = {"era": era, "cells": len(cell), "held": len(held),
                 "held_active": n_act, "held_inactive": n_ina}
        if n_act < 30 or n_ina < 30:
            entry["verdict"] = ("specimen coverage only — held-body "
                                "sides under the S.4 floor")
            results.append(entry)
            continue
        per_unit = km.count_units_par(held)
        X, vocab = km.matrix_from_counts(per_unit, list(range(len(held))),
                                         min_df=2)
        entry["forma"] = forma_leg(held, X, a.seed)
        entry["kmeans"] = km.run_basis(
            f"{a.cls}-{era}", held, min_df=2, kmax=10, battery=battery,
            kind="cell", prebuilt=(X, vocab))
        results.append(entry)
        print(era, "forma", entry["forma"], "| kmeans cands",
              sum(len(c["candidate_leaves"])
                  for c in entry["kmeans"].get("clusters", [])),
              flush=True)
    out = {"class": a.cls,
           "assembly": {"knowns": Path(a.knowns).name,
                        "stores": [Path(s).name for s in stores],
                        "decided_cells_class": len(rows),
                        "no_body": no_body},
           "instrument": "bakeoff_ab.py over kmeans_extract "
                         "(run_basis/count_units_par/matrix_from_counts) "
                         "+ sklearn CNB/LR split-half",
           "bar": "S.4 floor 30 per side on held-body units; "
                  "(a) split-half AUC ACTIVE vs INACTIVE; "
                  "(b) cluster stability + candidate leaves",
           "bases": results}
    Path(a.out_json).write_text(json.dumps(out, indent=1))
    print("DONE", a.cls)
    return 0


if __name__ == "__main__":
    sys.exit(main())
