#!/usr/bin/env python3
"""Model-level era weighting grid (lane 03, v2.8 A6).

Prices, at model level, whether the finalized classifier
trains era-branch models or one pooled model with era
features. Per class, over the banked leaf hit matrix:

- pooled: one logistic model over leaf indicators + era
  one-hot features;
- per-era: one logistic model per era over leaf
  indicators only;
- shrunk mixtures at prediction level:
  p = w * p_era + (1 - w) * p_pooled with
  w = n_e / (n_e + k), k in {25, 100, 400}, n_e the era's
  training support for the class.

Labels: ACTIVE_YE positive, INACTIVE negative; EXITED_YE
cells are excluded from the binary (stated on the output
face). Evaluation: sha1(accession)-parity split halves,
trained and tested in both directions, AUC averaged.
The model class is held fixed (L2 logistic, deterministic
full-batch training) so the comparison prices the
weighting structure, not the learner.

Inputs: --knowns CSV, --hits FILE (repeatable),
--classes ir,fx,... --out-json PATH.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from kmeans_extract import era_of  # noqa: E402

CLASSES = ("ir", "fx", "cp", "cr", "eq")
ERAS = ("pre2001", "fas133", "fas161", "offsetting", "asu")
KS = (25, 100, 400)


def norm_accession(raw: str) -> str:
    return (raw or "").replace("-", "").strip()


def load_register(path):
    cells = {}
    fy = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            acc = norm_accession(row["accession"])
            if not acc:
                continue
            cells[(acc, row["risk_class"])] = row["state"]
            fy[acc] = int(row["fiscal_year"])
    return cells, fy


def load_hits(paths):
    fired = {}
    leaves = set()
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                acc = norm_accession(row["adsh"])
                fired.setdefault(acc, set()).add(row["leaf"])
                leaves.add(row["leaf"])
    return fired, sorted(leaves)


def design(accessions, fired, leaves, fy, with_era):
    leaf_idx = {leaf: i for i, leaf in enumerate(leaves)}
    era_idx = {era: len(leaves) + i for i, era in enumerate(ERAS)}
    width = len(leaves) + (len(ERAS) if with_era else 0)
    X = np.zeros((len(accessions), width))
    for r, acc in enumerate(accessions):
        for leaf in fired.get(acc, ()):
            X[r, leaf_idx[leaf]] = 1.0
        if with_era:
            X[r, era_idx[era_of(fy[acc])]] = 1.0
    return X


def fit_logistic(X, y, l2=1.0, iters=300, lr=0.5):
    Xb = np.hstack([X, np.ones((X.shape[0], 1))])
    w = np.zeros(Xb.shape[1])
    n = max(len(y), 1)
    for _ in range(iters):
        z = Xb @ w
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        grad = Xb.T @ (p - y) / n
        grad[:-1] += l2 * w[:-1] / n
        w -= lr * grad
    return w


def predict(w, X):
    Xb = np.hstack([X, np.ones((X.shape[0], 1))])
    return 1.0 / (1.0 + np.exp(-np.clip(Xb @ w, -30, 30)))


def auc(scores, y):
    pos = scores[y == 1]
    neg = scores[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    order = np.argsort(np.concatenate([pos, neg]))
    ranks = np.empty(len(order))
    ranks[order] = np.arange(1, len(order) + 1)
    # average ranks for ties
    s = np.concatenate([pos, neg])
    _, inv, counts = np.unique(s, return_inverse=True, return_counts=True)
    sums = np.zeros(len(counts))
    np.add.at(sums, inv, ranks)
    avg = sums / counts
    rp = avg[inv][: len(pos)]
    return float((rp.sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def half_of(acc):
    return hashlib.sha1(acc.encode()).digest()[0] % 2


def run_class(cls, cells, fy, fired, leaves):
    accs = sorted({a for (a, c) in cells if c == cls})
    rows = []
    for acc in accs:
        state = cells[(acc, cls)]
        if state not in ("ACTIVE_YE", "INACTIVE"):
            continue
        rows.append((acc, 1 if state == "ACTIVE_YE" else 0))
    if len(rows) < 40:
        return {"support": len(rows), "note": "below grid floor"}
    accs = [a for a, _ in rows]
    y_all = np.array([v for _, v in rows], dtype=float)
    X_pool = design(accs, fired, leaves, fy, with_era=True)
    X_leaf = design(accs, fired, leaves, fy, with_era=False)
    eras = [era_of(fy[a]) for a in accs]
    halves = np.array([half_of(a) for a in accs])
    variants = ["pooled", "per_era"] + [f"shrunk{k}" for k in KS]
    scores = {v: [] for v in variants}
    for train_half in (0, 1):
        tr = halves == train_half
        te = ~tr
        if y_all[tr].sum() < 5 or y_all[te].sum() < 5:
            continue
        w_pool = fit_logistic(X_pool[tr], y_all[tr])
        p_pool = predict(w_pool, X_pool[te])
        era_models = {}
        for era in ERAS:
            m = tr & np.array([e == era for e in eras])
            if m.sum() >= 20 and 0 < y_all[m].sum() < m.sum():
                era_models[era] = fit_logistic(X_leaf[m], y_all[m])
        p_era = np.full(te.sum(), np.nan)
        idx_te = np.where(te)[0]
        for j, i in enumerate(idx_te):
            if eras[i] in era_models:
                p_era[j] = predict(era_models[eras[i]], X_leaf[i : i + 1])[0]
        fill = np.nanmean(p_pool) if np.isnan(p_era).any() else None
        p_era_f = np.where(np.isnan(p_era), p_pool, p_era)
        cand = {"pooled": p_pool, "per_era": p_era_f}
        n_e = {
            era: int((tr & np.array([e == era for e in eras])).sum())
            for era in ERAS
        }
        for k in KS:
            w = np.array(
                [n_e[eras[i]] / (n_e[eras[i]] + k) for i in idx_te]
            )
            cand[f"shrunk{k}"] = w * p_era_f + (1 - w) * p_pool
        for v in variants:
            a = auc(cand[v], y_all[te])
            if a is not None:
                scores[v].append(a)
    return {
        "support": len(rows),
        "positives": int(y_all.sum()),
        "auc": {
            v: (round(float(np.mean(s)), 4) if s else None)
            for v, s in scores.items()
        },
        "winner": max(
            (v for v in variants if scores[v]),
            key=lambda v: float(np.mean(scores[v])),
            default=None,
        ),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--hits", action="append", required=True)
    ap.add_argument("--classes", default=",".join(CLASSES))
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    cells, fy = load_register(args.knowns)
    fired, leaves = load_hits(args.hits)
    out = {
        "basis": (
            "Model-level era weighting grid (A6): per class, "
            "L2 logistic over the banked leaf hit matrix; "
            "ACTIVE_YE vs INACTIVE (EXITED_YE excluded); "
            "sha1-parity split halves both directions, AUC "
            "averaged; pooled carries era one-hots, per-era "
            "branches do not; shrunk mixtures blend "
            "predictions with w = n_e/(n_e+k)."
        ),
        "leaves": leaves,
        "leaf_count": len(leaves),
        "classes": {},
    }
    for cls in args.classes.split(","):
        out["classes"][cls] = run_class(cls, cells, fy, fired, leaves)
    Path(args.out_json).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({c: r.get("winner") for c, r in out["classes"].items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
