#!/usr/bin/env python3
"""Vocabulary coverage census — pass 1 (measurement commission).

Per era x class, over gold bodies: what share of the held-out
discriminative signal mass is carried by forms the counted
battery already holds, and what survives outside it.

Candidate space: the ranking leg's own feature space —
build_matrix's n-gram (1-3) vocabulary over the units' anchor
windows (derivative contexts), min_df as the leg uses it,
vocab cap 6,000 as built. Every gram in that space is priced on
the pricing half from the matrix itself (firings = units whose
window counts carry the gram). A gram's signal mass =
max(0, precision - base_rate) x firings on the pricing half —
excess true-positive mass over the basis's own base rate.
Battery membership is the ranking leg's own test: the gram's
surface form in the battery phrase set (families.battery's
battery_phrases over load_leaves).

Per basis the census reports: total mass, inside mass and share,
outside mass and share; the same shares restricted to the union
of the four ranking methods' derivation top-25 (the instruments'
own surfaced space); and the residual vocabulary — outside grams
surviving the standing bar (precision >= .80, >= 3 firings),
counted and mass-weighted, terms listed. That residual is the
measured non-exhaustiveness, stated as signal mass.

Bounds: the census measures coverage of the signal that prices —
a phrase that never discriminates is outside the space that
matters, by construction. Eras: pre-2001 direct (held bodies).
Post-2001 has no held-body supply at census scale and is read
through the era leg's leaf-space forms in the report, named as
the thinner instrument.

    coverage_census.py --knowns K --db-pre DB --leaves-py L
                       --out-json O

Requires: zstandard, numpy, scikit-learn, scipy. Venue only.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

from families.battery import battery_phrases, load_leaves  # noqa: E402

import bakeoff_pass2 as bp  # noqa: E402
import kmeans_extract as km  # noqa: E402


def basis_census(name, basis, battery):
    units, target = basis["units"], basis["target"]
    min_df = 2 if basis["kind"] == "cell" else 3
    X, vocab = km.build_matrix(units, min_df)
    y = np.array([1 if u["state"] == target else 0 for u in units])
    der, pri = bp.split_basis(units, target)
    base = float(y[pri].mean()) if len(pri) else 0.0
    Xp = (X[pri] > 0)
    firings = Xp.sum(axis=0)
    hits = Xp[y[pri] == 1].sum(axis=0) if (y[pri] == 1).any() else np.zeros(len(vocab))
    with np.errstate(invalid="ignore", divide="ignore"):
        prec = np.where(firings > 0, hits / np.maximum(firings, 1), 0.0)
    mass = np.maximum(0.0, prec - base) * firings

    # ranking instruments' surfaced space: union of top-25s
    from sklearn.feature_selection import chi2, mutual_info_classif
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import ComplementNB
    endorsed = set()
    Xd, yd = X[der], y[der]
    try:
        lr = LogisticRegression(solver="saga", l1_ratio=1.0, C=1.0,
                                max_iter=1000, random_state=bp.SEED)
        lr.fit(Xd, yd)
        endorsed |= set(np.argsort(-lr.coef_[0])[:25].tolist())
    except Exception:
        pass
    nb = ComplementNB()
    nb.fit(Xd, yd)
    if nb.classes_.tolist() == [0, 1]:
        endorsed |= set(np.argsort(
            -(nb.feature_log_prob_[1] - nb.feature_log_prob_[0]))[:25].tolist())
    chi, _ = chi2(Xd, yd)
    endorsed |= set(np.argsort(-np.nan_to_num(chi))[:25].tolist())
    mi = mutual_info_classif(Xd, yd, random_state=bp.SEED)
    endorsed |= set(np.argsort(-mi)[:25].tolist())

    def term(j):
        return km.decode_gram(vocab[j]) if bp.INTERNED else " ".join(vocab[j])

    inside = np.array([term(j) in battery for j in range(len(vocab))])
    total = float(mass.sum())
    in_mass = float(mass[inside].sum())
    out_mass = total - in_mass
    e_idx = np.array(sorted(endorsed)) if endorsed else np.array([], dtype=int)
    e_total = float(mass[e_idx].sum()) if len(e_idx) else 0.0
    e_in = float(mass[e_idx][inside[e_idx]].sum()) if len(e_idx) else 0.0

    def survivors(mask):
        idx = [j for j in range(len(vocab))
               if mask(j) and firings[j] >= 3 and prec[j] >= 0.80]
        idx.sort(key=lambda j: -mass[j])
        return [{"term": term(j), "firings": int(firings[j]),
                 "precision": round(float(prec[j]), 3),
                 "mass": round(float(mass[j]), 2)} for j in idx]

    out_surv = survivors(lambda j: not inside[j])
    in_surv = survivors(lambda j: inside[j])
    return {
        "target": target, "units": len(units),
        "pricing_units": len(pri), "base_rate": round(base, 3),
        "vocab": len(vocab),
        "mass_total": round(total, 2),
        "mass_inside": round(in_mass, 2),
        "share_inside": round(in_mass / total, 4) if total else None,
        "mass_outside": round(out_mass, 2),
        "share_outside": round(out_mass / total, 4) if total else None,
        "endorsed_mass_total": round(e_total, 2),
        "endorsed_share_inside": (round(e_in / e_total, 4)
                                  if e_total else None),
        "outside_survivors": out_surv,
        "outside_survivor_mass": round(sum(s["mass"] for s in out_surv), 2),
        "inside_survivors": in_surv,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--normalize-years", action="store_true",
                    help="price the phrase space over year-normalized "
                         "token streams (owner rule 2026-11-29); the "
                         "default run is the literal form, and a leg "
                         "re-priced on normalized tokens reports both")
    ap.add_argument("--normalize-amounts", action="store_true",
                    help="additionally normalize non-zero amounts "
                         "(implies year normalization; zero stays 0)")
    args = ap.parse_args()

    t0 = time.time()
    units, _ = bp.load_units(args.knowns, args.db_pre,
                             keep_toks=True, intern=True,
                             normalize_years=args.normalize_years,
                             normalize_amounts=args.normalize_amounts)
    battery = battery_phrases(load_leaves(args.leaves_py))
    bases = bp.make_bases(units)
    out = {"form": "coverage census: held-out excess-precision "
                   "mass over the ranking leg's window n-gram "
                   "space, split by the leg's own battery test; "
                   "residual = outside survivors at the standing bar",
           "tokenization": ("year+amount-normalized (years in "
                            "[fy-15, fy+20] -> yr0000; non-zero "
                            "amounts -> amt0000; zero stays 0)"
                            if args.normalize_amounts else
                            "year-normalized (reference window "
                            "[fy-15, fy+20] -> yr0000)"
                            if args.normalize_years else "literal"),
           "battery_phrases": len(battery), "bases": {}}
    for name, basis in bases.items():
        out["bases"][name] = basis_census(name, basis, battery)
        b = out["bases"][name]
        print("basis done:", name, "share_inside", b["share_inside"],
              "outside survivors", len(b["outside_survivors"]),
              flush=True)
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("coverage_census done, wall", out["wall_s"])


if __name__ == "__main__":
    main()
