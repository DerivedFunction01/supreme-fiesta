#!/usr/bin/env python3
"""Optimization proof harness (lane 03, 2026-11-29).

Runs the pipeline's gold legs for a small basis set (A-fx + B-fx)
against ONE code version (the directory named on the command line)
and writes the assembled result plus per-leg wall / peak-RSS. The
job script runs it twice — pre-optimization code and optimized
code, identical inputs — and diffs the results. Version
differences in leg signatures are introspected, so the same
harness drives both.

    opt_proof_harness.py <code_dir> <work_dir> <out_json>
"""
from __future__ import annotations

import inspect
import json
import resource
import sys
import time
from pathlib import Path

CODE = sys.argv[1]
WORK = Path(sys.argv[2])
OUT = sys.argv[3]
sys.path.insert(0, CODE)

import bakeoff_pass2 as bp          # noqa: E402
import extraction_pipeline as pl    # noqa: E402
import kmeans_extract as km         # noqa: E402
from kmeans_extract import run_basis  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from families.battery import battery_phrases, load_leaves  # noqa: E402


def has(fn, param):
    return param in inspect.signature(fn).parameters


def main():
    legs = {}
    knowns = str(WORK / "knowns.csv")
    db = str(WORK / "fixture-pre2001.sqlite")
    leaves = str(WORK / "build_leaves.py")
    battery = battery_phrases(load_leaves(leaves))

    t0 = time.time()
    if has(bp.load_units, "intern"):
        units, _ = bp.load_units(knowns, db, keep_toks=True, intern=True)
    elif has(bp.load_units, "keep_toks"):
        units, _ = bp.load_units(knowns, db, keep_toks=True)
    else:
        units, _ = bp.load_units(knowns, db)
    all_bases = bp.make_bases(units)
    bases = {n: all_bases[n] for n in ("A-fx", "B-fx")}
    legs["load"] = {"wall": round(time.time() - t0, 2),
                    "peak_rss_mb": round(resource.getrusage(
                        resource.RUSAGE_SELF).ru_maxrss / 1024)}

    def mark(name, t0):
        legs[name] = {"wall": round(time.time() - t0, 2),
                      "peak_rss_mb": round(resource.getrusage(
                          resource.RUSAGE_SELF).ru_maxrss / 1024)}

    # Shared artifacts (optimized path only; the pre-optimization
    # code has neither the functions nor the parameters).
    matrices, bcounts, forms_cache = {}, None, {}
    if has(run_basis, "prebuilt"):
        import os
        workers = os.cpu_count() or 8
        for name, b in bases.items():
            bu = b["units"]
            min_df = 2 if b["kind"] == "cell" else 3
            counts = km.count_units_par(bu, workers)
            ranking_mx = km.matrix_from_counts(
                counts, list(range(len(bu))), min_df)
            if name.startswith("A-"):
                rows = [i for i, u in enumerate(bu) if u["windows"]]
            else:
                rows = [i for i, u in enumerate(bu)
                        if u["state"] == "INACTIVE" and u["windows"]]
            km_mx = km.matrix_from_counts(counts, rows, min_df) \
                if len(rows) >= 12 else None
            matrices[name] = {"ranking": ranking_mx, "kmeans": km_mx}

    result = {}
    t0 = time.time()
    km_out = {}
    if has(run_basis, "prebuilt"):
        km_out["A-fx"] = run_basis(
            "A-fx-pre2001-cell", bases["A-fx"]["units"], min_df=2, kmax=8,
            battery=battery, kind="cell",
            prebuilt=matrices["A-fx"]["kmeans"])
        side = [u for u in bases["B-fx"]["units"]
                if u["state"] == "INACTIVE"]
        km_out["B-fx"] = run_basis(
            "B-fx-inactive", side, min_df=3, kmax=14, battery=battery,
            kind="inactive", prebuilt=matrices["B-fx"]["kmeans"])
    else:
        km_out["A-fx"] = run_basis(
            "A-fx-pre2001-cell", bases["A-fx"]["units"], min_df=2, kmax=8,
            battery=battery, kind="cell")
        side = [u for u in bases["B-fx"]["units"]
                if u["state"] == "INACTIVE"]
        km_out["B-fx"] = run_basis(
            "B-fx-inactive", side, min_df=3, kmax=14, battery=battery,
            kind="inactive")
    result["kmeans"] = km_out
    mark("kmeans", t0)

    t0 = time.time()
    if has(bp.leg_ranking, "prebuilt"):
        result["ranking"] = {
            n: bp.leg_ranking(n, b, battery, matrices[n]["ranking"])
            for n, b in bases.items()}
    else:
        result["ranking"] = {n: bp.leg_ranking(n, b, battery)
                             for n, b in bases.items()}
    mark("ranking", t0)

    t0 = time.time()
    firing = bp.leaf_firing_sets(units, db, leaves)
    if has(pl.leg_nonuse, "bcounts"):
        bcounts = {n: pl.class_battery_counts(b["units"], firing)
                   for n, b in bases.items()}
    result["combinations"] = {n: bp.leg_combinations(n, b, firing)
                              for n, b in bases.items()}
    mark("combinations", t0)

    t0 = time.time()
    if has(bp.leg_pmi, "dist_sink"):
        sinks = {n: {} for n in bases}
        result["pmi"] = {n: bp.leg_pmi(n, b, sinks[n])
                         for n, b in bases.items()}
    else:
        sinks = None
        result["pmi"] = {n: bp.leg_pmi(n, b) for n, b in bases.items()}
    mark("pmi", t0)

    t0 = time.time()
    if has(pl.window_sweep, "pmi_dists"):
        result["window_sweep"] = pl.window_sweep(bases, result["pmi"],
                                                  sinks)
    else:
        result["window_sweep"] = pl.window_sweep(bases, result["pmi"])
    mark("window_sweep", t0)

    t0 = time.time()
    result["pass1_candidate_prices"] = bp.price_pass1(bases)
    mark("pass1_pricing", t0)

    t0 = time.time()
    if has(pl.leg_subject_forms, "forms_cache"):
        result["subject_forms"] = pl.leg_subject_forms(
            bases, result["ranking"], forms_cache)
    else:
        result["subject_forms"] = pl.leg_subject_forms(
            bases, result["ranking"])
    mark("subject_forms", t0)

    nu = json.loads((WORK / "nonuse-mlbasis-data.json").read_text())
    frame = {cls: sorted(nu[cls]["ngrams"].keys()) for cls in nu}
    t0 = time.time()
    # leg_nonuse iterates every class's B basis: it gets the full
    # basis set (its per-class work is phrase scans over firing
    # sets); the other legs run on the A-fx + B-fx subset.
    if has(pl.leg_nonuse, "bcounts"):
        all_bcounts = {n: pl.class_battery_counts(b["units"], firing)
                       for n, b in all_bases.items()}
        result["nonuse_leg"] = pl.leg_nonuse(all_bases, firing, frame,
                                              all_bcounts)
    else:
        result["nonuse_leg"] = pl.leg_nonuse(all_bases, firing, frame)
    mark("nonuse_leg", t0)

    t0 = time.time()
    if has(pl.leg_combination_plus, "bcounts"):
        result["combination_plus"] = pl.leg_combination_plus(
            bases, firing, result["ranking"], frame, units, bcounts,
            forms_cache)
    else:
        result["combination_plus"] = pl.leg_combination_plus(
            bases, firing, result["ranking"], frame, units)
    mark("combination_plus", t0)

    Path(OUT).write_text(json.dumps({"legs": legs, "result": result},
                                    indent=1))
    print("harness done:", OUT)


if __name__ == "__main__":
    main()
