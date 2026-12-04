#!/usr/bin/env python3
"""Form-(a) benchmark — supervised classifiers over the gold bases.

Commission (coordinator, 2026-11-29): the bake-off has priced ML
as feature extraction (form b) throughout; form (a) — train a
model on the filled gold — stands unrun, and no end-to-end
classifier metric over gold exists in the record. This leg
measures it, under the bake-off harness's discipline. It is a
benchmark, not an adoption: no output enters the cascade, the
register, or the stage.

Bases: the seven standing bases (A-fx / A-cp ACTIVE cells; the
five B INACTIVE bases), held bodies only, assembled exactly as
the pipeline assembles them (bakeoff_pass2.load_units +
make_bases over the pre-2001 store). Era scope is therefore
pre-2001: every post-2001 cell has held actives 0 today, and
cells at the S.4 floor price as specimen readings.

Feature spaces, each reported separately:
  leaf     — the document x leaf firing matrix
             (bakeoff_pass2.leaf_firing_sets over the battery).
  tfidf    — TF-IDF n-grams from the pipeline's shared per-unit
             counts (kmeans_extract.count_units_par); vocabulary
             and idf fit on the derivation half only, the pricing
             half transformed against them (the transform
             replicates matrix_from_counts' formula with the
             derivation half's df).
  plus     — the combination-plus extended space
             (extraction_pipeline.extended_feature_sets: leaf +
             ph: + sf: + abs: + frame: + manner: + exotic: +
             longitudinal), taken as the pipeline constructs it;
             its ranking component derives over the full basis in
             the pipeline's form, named in the report.

Models (the chartered classical set): L1 logistic, L2 logistic,
complement Naive Bayes, depth-<=4 decision tree, and a small
random forest (300 trees) whose wall is priced per fit.

Splits: bakeoff_pass2.split_basis — the harness's stratified
50/50 derivation/pricing split, seed bakeoff_pass2.SEED.
Reported per (basis x space x model) on the pricing half:
target-state precision / recall / support, the complement's
precision / recall, accuracy, the by-true-state prediction
distribution (ACTIVE_YE / INACTIVE / EXITED_YE rows), fit wall
and per-decision evaluation time (the form-(a) cost evidence).
A pooled line per (space x model) aggregates the pricing halves
across bases and is named pooled-descriptive: detectors spot,
nothing chains — the per-basis rows are the prices.
"""
import argparse
import json
import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
from scipy import sparse  # noqa: E402

import bakeoff_pass2 as bp  # noqa: E402
import extraction_pipeline as ep  # noqa: E402
from families.battery import battery_phrases, load_leaves  # noqa: E402
from kmeans_extract import count_units_par  # noqa: E402


def tfidf_transform(per_unit, rows, vocab, df, n_der):
    """matrix_from_counts' formula with a fixed vocabulary and
    the derivation half's document frequencies."""
    vidx = {g: i for i, g in enumerate(vocab)}
    X = np.zeros((len(rows), len(vocab)), dtype=np.float64)
    import math
    for out_r, r in enumerate(rows):
        for g, c in per_unit[r].items():
            j = vidx.get(g)
            if j is not None:
                X[out_r, j] = (1.0 + math.log(c)) * (
                    math.log((1 + n_der) / (1 + df[g])) + 1.0)
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return X / norms


def metrics(y_true, y_pred, target_mask_fn):
    yt = np.array([target_mask_fn(s) for s in y_true])
    yp = np.array([target_mask_fn(s) for s in y_pred])
    tp = int((yt & yp).sum()); fp = int((~yt & yp).sum())
    fn = int((yt & ~yp).sum()); tn = int((~yt & ~yp).sum())
    return {
        "target_precision": round(tp / (tp + fp), 3) if tp + fp else None,
        "target_recall": round(tp / (tp + fn), 3) if tp + fn else None,
        "target_support": int(yt.sum()),
        "complement_precision": round(tn / (tn + fn), 3) if tn + fn else None,
        "complement_recall": round(tn / (tn + fp), 3) if tn + fp else None,
        "accuracy": round(float((yt == yp).mean()), 3) if len(yt) else None,
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--nonuse-data", default="")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import ComplementNB
    from sklearn.tree import DecisionTreeClassifier

    workers = os.cpu_count() or 8
    t_all = time.time()
    battery = battery_phrases(load_leaves(args.leaves_py))
    units, _ = bp.load_units(args.knowns, args.db_pre, keep_toks=True)
    bases = bp.make_bases(units)
    firing = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)
    bcounts = {n: ep.class_battery_counts(b["units"], firing)
               for n, b in bases.items()}
    ranking = {n: bp.leg_ranking(n, b, battery,
                                 _tfidf_full(b, workers))
               for n, b in bases.items()}
    frame = {}
    if args.nonuse_data:
        nu = json.loads(open(args.nonuse_data).read())
        frame = {cls: sorted(nu[cls]["ngrams"].keys()) for cls in nu}
    longit = ep.longitudinal_features(units, firing)
    forms_cache = {}

    leaf_ids = sorted({l for s in firing.values() for l in s})
    lidx = {l: i for i, l in enumerate(leaf_ids)}

    models = {
        "logit_l1": lambda: LogisticRegression(
            C=1.0, solver="liblinear", max_iter=1000),
        "logit_l2": lambda: LogisticRegression(
            C=1.0, solver="lbfgs", max_iter=1000),
        "complement_nb": lambda: ComplementNB(),
        "tree_d4": lambda: DecisionTreeClassifier(
            max_depth=4, min_samples_leaf=3, random_state=bp.SEED),
        "forest_300": lambda: RandomForestClassifier(
            n_estimators=300, random_state=bp.SEED, n_jobs=workers),
    }

    out = {"seed": bp.SEED, "bases": {}, "pooled": {}}
    pooled_acc = {}
    for bname, basis in bases.items():
        bu, target = basis["units"], basis["target"]
        der, pri = bp.split_basis(bu, target)
        y = {i: 1 if bu[i]["state"] == target else 0
             for i in range(len(bu))}
        counts = count_units_par(bu, workers)
        # --- spaces over this basis (rows = basis-local indices)
        spaces = {}
        F = np.zeros((len(bu), len(leaf_ids)), dtype=np.int8)
        for i, u in enumerate(bu):
            for l in firing.get(u["accession"], []):
                F[i, lidx[l]] = 1
        spaces["leaf"] = F
        min_df = 2 if basis["kind"] == "cell" else 3
        from kmeans_extract import matrix_from_counts
        X_der, vocab = matrix_from_counts(counts, der, min_df)
        df = Counter()
        for r in der:
            for g in counts[r]:
                df[g] += 1
        X_pri = tfidf_transform(counts, pri, vocab, df, len(der))
        spaces["tfidf"] = (X_der, X_pri, len(vocab))
        sets = ep.extended_feature_sets(bname, basis, firing, ranking,
                                        frame, longit, bcounts,
                                        forms_cache)
        feats = sorted({f for s in sets for f in s})
        fidx = {f: j for j, f in enumerate(feats)}
        P = np.zeros((len(bu), len(feats)), dtype=np.int8)
        for i, s in enumerate(sets):
            for f in s:
                P[i, fidx[f]] = 1
        spaces["plus"] = P

        out["bases"][bname] = {"target": target,
                               "n_units": len(bu),
                               "n_derivation": len(der),
                               "n_pricing": len(pri), "spaces": {}}
        for sname in ("leaf", "tfidf", "plus"):
            if sname == "tfidf":
                Xd, Xp, nfeat = spaces["tfidf"]
            else:
                M = spaces[sname]
                Xd = M[der]; Xp = M[pri]
                nfeat = M.shape[1]
            y_der = np.array([y[i] for i in der])
            y_pri = np.array([y[i] for i in pri])
            states_pri = [bu[i]["state"] for i in pri]
            out["bases"][bname]["spaces"][sname] = {"features": nfeat,
                                                    "models": {}}
            for mname, mk in models.items():
                t0 = time.time()
                mdl = mk()
                mdl.fit(Xd, y_der)
                wall_fit = time.time() - t0
                t0 = time.time()
                pred = mdl.predict(Xp)
                wall_pred = time.time() - t0
                m = metrics(y_pri, pred, lambda v: v == 1)
                by_state = {}
                for st in ("ACTIVE_YE", "INACTIVE", "EXITED_YE"):
                    rows = [k for k, s in enumerate(states_pri)
                            if s == st]
                    if rows:
                        by_state[st] = {
                            "n": len(rows),
                            "read_target_share": round(
                                float(np.mean([pred[k] for k in rows])), 3)}
                out["bases"][bname]["spaces"][sname]["models"][mname] = {
                    **m, "by_true_state": by_state,
                    "fit_wall_s": round(wall_fit, 2),
                    "per_decision_s": round(wall_pred / max(len(pri), 1), 5)}
                key = (sname, mname)
                acc = pooled_acc.setdefault(
                    key, {"tp": 0, "fp": 0, "fn": 0, "tn": 0})
                for k in ("tp", "fp", "fn", "tn"):
                    acc[k] += m[k]
    for (sname, mname), a in pooled_acc.items():
        tp, fp, fn, tn = a["tp"], a["fp"], a["fn"], a["tn"]
        out["pooled"].setdefault(sname, {})[mname] = {
            "form": "pooled-descriptive (all bases' pricing halves)",
            "target_precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "target_recall": round(tp / (tp + fn), 3) if tp + fn else None,
            "target_support": tp + fn,
            "accuracy": round((tp + tn) / max(tp + fp + fn + tn, 1), 3)}
    out["wall_total_s"] = round(time.time() - t_all, 1)
    with open(args.out_json, "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print("walls", out["wall_total_s"])
    print("DONE")


def _tfidf_full(basis, workers):
    """The basis's full-row TF-IDF matrix (the ranking leg's
    input form, as the pipeline builds it)."""
    from kmeans_extract import count_units_par, matrix_from_counts
    bu = basis["units"]
    counts = count_units_par(bu, workers)
    min_df = 2 if basis["kind"] == "cell" else 3
    return matrix_from_counts(counts, list(range(len(bu))), min_df)


if __name__ == "__main__":
    main()
