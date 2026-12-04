#!/usr/bin/env python3
"""Form-(a) training — train the chartered model set on the filled
register's decisions, both eras, full bases (no split).

Commission (coordinator, 2026-12-01, idle-venue actuation): the
bake-off cost account (mining/extraction-bakeoff-plan.md) and
CSV-RUN-PLAN S.5 carry form (a) as "benchmark grid measured,
training itself not run on this lane and named as unrun". The
benchmark (mining/forma_benchmark.py) fits on derivation halves
to measure; this instrument performs the training act itself:
the chartered classical set (L1 logistic, L2 logistic,
complement NB, depth-<=4 tree, 300-tree forest) fitted on the
FULL basis of every standing basis, in each of the benchmark's
three feature spaces (leaf / tfidf / plus), over both fixture
stores (pre-2001 and post-2001).

Assembly is the pipeline's own, identical to the benchmark's:
bakeoff_pass2.load_units + make_bases over the era's store,
leaf firing sets over the battery, the combination-plus
extended space as extraction_pipeline constructs it. The one
deliberate difference from the benchmark is the fit population:
every unit of the basis trains (the tfidf vocabulary and idf
fit on the full basis likewise), because a training run has no
held-out half. Reported per (era x basis x space x model):
fit wall, per-decision evaluation time over the basis,
resubstitution (in-sample) target precision / recall and
accuracy -- named in-sample wherever it appears; the held-out
prices of record remain the benchmark's -- and the trained
artifact's pickled size and sha256. The artifacts themselves
stay in the run directory: no output enters the cascade, the
register, or the stage.
"""
import argparse
import hashlib
import json
import os
import pickle
import sys
import time

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import numpy as np  # noqa: E402

import bakeoff_pass2 as bp  # noqa: E402
import extraction_pipeline as ep  # noqa: E402
from forma_benchmark import _tfidf_full, metrics  # noqa: E402
from kmeans_extract import count_units_par, load_battery_phrases, matrix_from_counts  # noqa: E402


def era_bases(knowns, db_path, leaves_py, nonuse_data, workers):
    """Assemble one era's bases and shared structures, in the
    benchmark's form."""
    battery = load_battery_phrases(leaves_py)
    units, _ = bp.load_units(knowns, db_path, keep_toks=True)
    bases = bp.make_bases(units)
    firing = bp.leaf_firing_sets(units, db_path, leaves_py)
    bcounts = {n: ep.class_battery_counts(b["units"], firing)
               for n, b in bases.items()}
    ranking = {}
    frame = {}
    if nonuse_data:
        nu = json.loads(open(nonuse_data).read())
        frame = {cls: sorted(nu[cls]["ngrams"].keys()) for cls in nu}
    longit = ep.longitudinal_features(units, firing)
    return bases, firing, bcounts, ranking, frame, longit, battery


def train_era(era, knowns, db_path, leaves_py, nonuse_data,
              models, workers):
    bases, firing, bcounts, _ranking, frame, longit, battery = \
        era_bases(knowns, db_path, leaves_py, nonuse_data, workers)
    ranking = {n: bp.leg_ranking(n, b, battery,
                                 _tfidf_full(b, workers))
               for n, b in bases.items()}
    leaf_ids = sorted({l for s in firing.values() for l in s})
    lidx = {l: i for i, l in enumerate(leaf_ids)}
    forms_cache = {}
    out = {"bases": {}}
    n_fits = 0
    for bname, basis in bases.items():
        bu, target = basis["units"], basis["target"]
        y = np.array([1 if u["state"] == target else 0 for u in bu])
        counts = count_units_par(bu, workers)
        spaces = {}
        F = np.zeros((len(bu), len(leaf_ids)), dtype=np.int8)
        for i, u in enumerate(bu):
            for l in firing.get(u["accession"], []):
                F[i, lidx[l]] = 1
        spaces["leaf"] = F
        min_df = 2 if basis["kind"] == "cell" else 3
        X_all, vocab = matrix_from_counts(counts, list(range(len(bu))),
                                          min_df)
        spaces["tfidf"] = X_all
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

        bout = {"target": target, "n_units": len(bu),
                "target_support": int(y.sum()), "spaces": {}}
        for sname in ("leaf", "tfidf", "plus"):
            X = spaces[sname]
            sout = {"features": int(X.shape[1]), "models": {}}
            for mname, mk in models.items():
                mdl = mk()
                t0 = time.time()
                mdl.fit(X, y)
                fit_wall = time.time() - t0
                t0 = time.time()
                pred = mdl.predict(X)
                per_dec = (time.time() - t0) / max(len(bu), 1)
                m = metrics(y, pred, lambda v: v == 1)
                blob = pickle.dumps(mdl, protocol=4)
                sout["models"][mname] = {
                    **m,
                    "reading": "resubstitution (in-sample)",
                    "fit_wall_s": round(fit_wall, 3),
                    "per_decision_s": round(per_dec, 6),
                    "artifact_bytes": len(blob),
                    "artifact_sha256": hashlib.sha256(blob).hexdigest(),
                }
                n_fits += 1
            bout["spaces"][sname] = sout
        out["bases"][bname] = bout
    out["n_fits"] = n_fits
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--nonuse-data", default="")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import ComplementNB
    from sklearn.tree import DecisionTreeClassifier

    workers = os.cpu_count() or 8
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

    t_all = time.time()
    out = {"instrument": "forma_train.py", "seed": bp.SEED,
           "form": "form (a) training itself: full-basis fits, "
                   "no split; resubstitution readings named "
                   "in-sample; held-out prices remain the "
                   "benchmark's (mining/forma-benchmark-pass1.md)",
           "eras": {}}
    for era, db in (("pre2001", args.db_pre), ("post2001", args.db_post)):
        t0 = time.time()
        sec = train_era(era, args.knowns, db, args.leaves_py,
                        args.nonuse_data, models, workers)
        sec["wall_s"] = round(time.time() - t0, 1)
        out["eras"][era] = sec
        print("era", era, "fits", sec["n_fits"], "wall", sec["wall_s"],
              flush=True)
    out["n_fits_total"] = sum(s["n_fits"] for s in out["eras"].values())
    out["wall_total_s"] = round(time.time() - t_all, 1)
    with open(args.out_json, "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print("walls", out["wall_total_s"])
    print("DONE")


if __name__ == "__main__":
    main()
