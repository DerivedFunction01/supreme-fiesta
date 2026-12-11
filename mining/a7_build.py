#!/usr/bin/env python3
"""A7 finalized classifier build — architecture pricing
(lane 03, coordinator commission 2026-12-05).

Head-on, on the live register basis, per class:
- pooled_logistic_era: the A6 champion (one logistic per
  class over all eras + era features);
- perclass_gbdt: the v3.0 S2.1 challenger form (per-class
  HistGBDT over all leaves + era features);
- pooled_gbdt: ONE HistGBDT over all classes' cells with
  class-indicator features + era + leaves (the claim's
  "pooled" arm), evaluated per class on its own cells.

Evaluation: sha1-parity split halves both directions
(the standing A6/v29 form); every cell receives exactly
one held-out prediction per arm across the two
directions. AUC per class and per era-cell; era-cells
under the S.4 floor (30 per side, held-out support)
report as specimen coverage. McNemar paired tests per
class on held-out predictions (champion vs each
challenger), discordant pairs named. EXITED_YE excluded
from the A/I basis. Features: leaf-hit indicators from
the banked hit stores + era — EFTS-expressible only.
The (a)/(b) bake-off legs join on their priced cells
(fx/cp pre2001, body basis) as standing reference in
the account, not in this driver.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kmeans_extract import era_of  # noqa: E402
from model_era_weighting import (  # noqa: E402
    ERAS, auc, design, fit_logistic, load_hits, load_register, predict,
)
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402

CLASSES = ("ir", "fx", "cp", "cr", "eq")


def gbdt_fit(X, y, seed):
    m = HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.06, max_depth=None,
        max_leaf_nodes=63, min_samples_leaf=40,
        random_state=seed)
    m.fit(X, y)
    return m


def mcnemar(y, pa, pb):
    ca = (pa >= 0.5).astype(int) == y
    cb = (pb >= 0.5).astype(int) == y
    b = int(np.sum(ca & ~cb))
    c = int(np.sum(~ca & cb))
    n = b + c
    if n == 0:
        return {"b_champion_only": 0, "c_challenger_only": 0, "p": 1.0}
    k = min(b, c)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"b_champion_only": b, "c_challenger_only": c, "p": float(p)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--hits", action="append", required=True)
    ap.add_argument("--classes", default=",".join(CLASSES))
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()
    classes = [c for c in args.classes.split(",") if c in CLASSES]

    cells, fy = load_register(args.knowns)
    fired, leaves = load_hits(args.hits)
    out = {
        "assembly": {"knowns": Path(args.knowns).name,
                     "hits": [Path(h).name for h in args.hits],
                     "leaves": len(leaves)},
        "instrument": "a7_build.py over model_era_weighting + sklearn "
                      "HistGBDT; sha1-parity split halves both directions",
        "bar": "AUC ACTIVE_YE vs INACTIVE held-out; era-cells price at "
               "S.4 floor 30/side held-out support, else specimen; "
               "McNemar paired per class",
        "classes": {},
    }

    frames = {}
    for cls in CLASSES:
        accs = sorted({a for (a, c) in cells
                       if c == cls and a in fy
                       and cells[(a, cls)] in ("ACTIVE_YE", "INACTIVE")})
        y = np.array([1 if cells[(a, cls)] == "ACTIVE_YE" else 0
                      for a in accs])
        X = design(accs, fired, leaves, fy, with_era=True)
        parity = np.array(
            [int(hashlib.sha1(a.encode()).hexdigest(), 16) % 2
             for a in accs])
        eras = np.array([ERAS.index(era_of(fy[a])) for a in accs])
        frames[cls] = (accs, y, X, parity, eras)

    # pooled GBDT arm: one model over all classes' cells.
    pooled_pred = {cls: np.zeros(len(frames[cls][1])) for cls in CLASSES}
    for half in (0, 1):
        Xtr, ytr, tests = [], [], {}
        for cls in CLASSES:
            accs, y, X, parity, eras = frames[cls]
            te = parity == half
            tr = ~te
            oh = np.zeros((len(y), len(CLASSES)))
            oh[:, CLASSES.index(cls)] = 1.0
            Xf = np.hstack([X, oh])
            Xtr.append(Xf[tr])
            ytr.append(y[tr])
            tests[cls] = (Xf[te], te)
        m = gbdt_fit(np.vstack(Xtr), np.concatenate(ytr), seed=half)
        for cls in CLASSES:
            Xte, te = tests[cls]
            pooled_pred[cls][te] = m.predict_proba(Xte)[:, 1]
        print("pooled arm half", half, "done", flush=True)

    for cls in classes:
        accs, y, X, parity, eras = frames[cls]
        pred_log = np.zeros(len(y))
        pred_gb = np.zeros(len(y))
        for half in (0, 1):
            te = parity == half
            tr = ~te
            w = fit_logistic(X[tr], y[tr])
            pred_log[te] = predict(w, X[te])
            mg = gbdt_fit(X[tr], y[tr], seed=half)
            pred_gb[te] = mg.predict_proba(X[te])[:, 1]
        cellrep = {}
        for e, era in enumerate(ERAS):
            msk = eras == e
            pos = int(y[msk].sum())
            neg = int(msk.sum() - pos)
            if pos >= 30 and neg >= 30:
                cellrep[era] = {
                    "support": int(msk.sum()), "pos": pos,
                    "auc_champion": auc(pred_log[msk], y[msk]),
                    "auc_perclass_gbdt": auc(pred_gb[msk], y[msk]),
                    "auc_pooled_gbdt": auc(pooled_pred[cls][msk], y[msk])}
            else:
                cellrep[era] = {
                    "support": int(msk.sum()), "pos": pos,
                    "verdict": "specimen coverage only — held-out side "
                               "under S.4 floor"}
        out["classes"][cls] = {
            "support": int(len(y)), "positives": int(y.sum()),
            "auc": {"pooled_logistic_era": auc(pred_log, y),
                    "perclass_gbdt": auc(pred_gb, y),
                    "pooled_gbdt": auc(pooled_pred[cls], y)},
            "mcnemar_champion_vs_perclass_gbdt":
                mcnemar(y, pred_log, pred_gb),
            "mcnemar_champion_vs_pooled_gbdt":
                mcnemar(y, pred_log, pooled_pred[cls]),
            "era_cells": cellrep}
        print(cls, "done", flush=True)
    Path(args.out_json).write_text(json.dumps(out, indent=1))
    print("written", args.out_json, flush=True)


if __name__ == "__main__":
    main()
