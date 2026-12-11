#!/usr/bin/env python3
"""v2.9 delta model-level comparison (lane 03).

Tests the v2.9 delta's model architecture against the A6
verdict (one pooled model with era features, c6c0cd91) on
THIS programme's current register, full population, same
comparison form as A6 (sha1-parity split halves both
directions, AUC, ACTIVE_YE vs INACTIVE, EXITED excluded):

- pooled_logistic_era: the A6 champion, re-based;
- per_era_logistic: per-era logistic branches (the form
  era_weights.npz ships: per class x per era weights);
- gbdt_full: gradient-boosted trees over all leaves + era;
- gbdt_scoped: trees over the class-scoped slice only
  (leaves carrying the class token, plus token-free
  shared leaves) + era — the delta's col_idx claim;
- gbdt_scoped_resid (eq/cr only, thin classes): the
  scoped GBDT trained ONLY on the residual stratum
  (training cells where no in-scope leaf fires — the
  cascade-silent boundary, this programme's analogue of
  the delta's S3_RESID-only training), evaluated on the
  held-out residual stratum and, for reference, on all
  held-out cells; gbdt_scoped's residual-stratum AUC is
  reported beside it.

The learner for the tree forms is sklearn's
HistGradientBoosting (the delta's own trainer is not
self-contained in the bundle — it imports four lineage
modules absent from it — so this prices the ARCHITECTURE:
scoping + trees + era structure, not their exact fitter).
Stated on the output face.

Inputs: --knowns CSV, --hits FILE (repeatable),
--classes ir,fx,... --out-json PATH.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kmeans_extract import era_of  # noqa: E402
from model_era_weighting import (  # noqa: E402
    ERAS, design, fit_logistic, load_hits, load_register, predict,
)

CLASSES = ("ir", "fx", "cp", "cr", "eq")
TOKEN = {c: re.compile(r"(?:^|[._])%s(?:[._]|$)" % c) for c in CLASSES}


def auc(y, p):
    y = np.asarray(y)
    p = np.asarray(p)
    pos = p[y == 1]
    neg = p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    order = np.argsort(p)
    ranks = np.empty(len(p))
    ranks[order] = np.arange(1, len(p) + 1)
    # average ranks for ties
    _, inv, counts = np.unique(p, return_inverse=True, return_counts=True)
    sums = np.zeros(len(counts))
    np.add.at(sums, inv, ranks)
    avg = sums / counts
    ranks = avg[inv]
    r_pos = ranks[y == 1].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def scope_mask(leaves, cls):
    mask = []
    for leaf in leaves:
        toks = [c for c in CLASSES if TOKEN[c].search(leaf)]
        mask.append(not toks or cls in toks)
    return np.array(mask, dtype=bool)


def gbdt_fit(X, y, seed):
    from sklearn.ensemble import HistGradientBoostingClassifier

    m = HistGradientBoostingClassifier(
        max_iter=220, max_depth=5, learning_rate=0.08,
        min_samples_leaf=10, l2_regularization=1.0,
        random_state=seed)
    m.fit(X, y)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--hits", action="append", required=True)
    ap.add_argument("--classes", default="ir,fx,cp,cr,eq")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    cells, fy = load_register(args.knowns)
    fired, leaves = load_hits(args.hits)
    classes = [c for c in args.classes.split(",") if c in CLASSES]
    out = {
        "form": "v2.9 architecture vs A6 pooled verdict, current "
                "register, split-half AUC both directions; tree "
                "learner is sklearn HistGBDT (architecture test, "
                "not the delta's fitter — see fragment)",
        "leaves": len(leaves),
        "classes": {},
    }
    for cls in classes:
        accs = sorted({a for (a, c) in cells if c == cls and a in fy})
        y = np.array([1 if cells[(a, cls)] == "ACTIVE_YE" else 0
                      for a in accs
                      if cells[(a, cls)] in ("ACTIVE_YE", "INACTIVE")])
        accs = [a for a in accs
                if cells[(a, cls)] in ("ACTIVE_YE", "INACTIVE")]
        X_full = design(accs, fired, leaves, fy, with_era=True)
        X_noera = design(accs, fired, leaves, fy, with_era=False)
        smask = scope_mask(leaves, cls)
        sidx = np.where(smask)[0]
        era_cols = list(range(len(leaves), len(leaves) + len(ERAS)))
        scoped_cols = list(sidx) + era_cols
        X_scoped = X_full[:, scoped_cols]
        parity = np.array([int(hashlib.sha1(a.encode()).hexdigest(), 16) % 2
                           for a in accs])
        eras = np.array([ERAS.index(era_of(fy[a])) for a in accs])
        resid = (X_noera[:, sidx].sum(axis=1) == 0)
        forms = {k: [] for k in ("pooled_logistic_era", "per_era_logistic",
                                 "gbdt_full", "gbdt_scoped")}
        resid_forms = {k: [] for k in ("gbdt_scoped", "gbdt_scoped_resid")}
        resid_all = []
        for half in (0, 1):
            tr = parity != half
            te = ~tr
            # pooled logistic + era
            w = fit_logistic(X_full[tr], y[tr])
            forms["pooled_logistic_era"].append(auc(y[te], predict(w, X_full[te])))
            # per-era logistic (pooled fallback where an era's
            # training support cannot fit its own branch)
            p = np.full(te.sum(), np.nan)
            te_idx = np.where(te)[0]
            for e in range(len(ERAS)):
                tr_e = tr & (eras == e)
                sel = eras[te] == e
                if tr_e.sum() >= 20 and y[tr_e].sum() not in (0, tr_e.sum()):
                    w_e = fit_logistic(X_noera[tr_e], y[tr_e])
                    p[sel] = predict(w_e, X_noera[te][sel])
                elif sel.any():
                    p[sel] = predict(w, X_full[te][sel])  # pooled fallback
            forms["per_era_logistic"].append(auc(y[te], p))
            # gbdt full + scoped
            m_full = gbdt_fit(X_full[tr], y[tr], seed=half)
            forms["gbdt_full"].append(
                auc(y[te], m_full.predict_proba(X_full[te])[:, 1]))
            m_sc = gbdt_fit(X_scoped[tr], y[tr], seed=half)
            p_sc = m_sc.predict_proba(X_scoped[te])[:, 1]
            forms["gbdt_scoped"].append(auc(y[te], p_sc))
            # residual stratum
            te_resid = resid[te]
            if te_resid.sum() > 20 and y[te][te_resid].sum() not in (0, te_resid.sum()):
                resid_forms["gbdt_scoped"].append(
                    auc(y[te][te_resid], p_sc[te_resid]))
                tr_resid = tr & resid
                if tr_resid.sum() > 50 and y[tr_resid].sum() not in (0, tr_resid.sum()):
                    m_r = gbdt_fit(X_scoped[tr_resid], y[tr_resid], seed=half)
                    p_r = m_r.predict_proba(X_scoped[te])[:, 1]
                    resid_forms["gbdt_scoped_resid"].append(
                        auc(y[te][te_resid], p_r[te_resid]))
                    resid_all.append(auc(y[te], p_r))
        mean = lambda v: (float(np.mean([x for x in v if x is not None]))
                          if any(x is not None for x in v) else None)
        out["classes"][cls] = {
            "support": int(len(y)),
            "positives": int(y.sum()),
            "scoped_leaves": int(smask.sum()),
            "residual_share": float(resid.mean()),
            "auc": {k: mean(v) for k, v in forms.items()},
            "residual_stratum_auc": {k: mean(v) for k, v in resid_forms.items()},
            "gbdt_scoped_resid_all_cells_auc": mean(resid_all),
        }
    Path(args.out_json).write_text(json.dumps(out, indent=2, sort_keys=True))
    print(json.dumps(out["classes"], sort_keys=True))


if __name__ == "__main__":
    main()
