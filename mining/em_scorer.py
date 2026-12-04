#!/usr/bin/env python3
"""Latent-class EM scorer — pass 1 (second math proposal, item 1).

A semi-supervised Dawid-Skene-style latent-class fit over the
firing matrix, priced as a bake-off leg. Per era x class, never
pooled across eras (the proposal's own identifiability bound:
alpha/beta homogeneity across the population is what the era
structure says is false).

Annotators are family cliques: leaves grouped by (class prefix,
head token of the stem, NEAR variants folded into their stem's
clique) — lexically correlated leaves share one annotator, per
the proposal's conditional-independence patch. An annotator
emits 1 when any member leaf fires in the unit. For a class
basis the annotators are that class's cliques plus the gen.*
cliques.

Latent z is binary, priced in both directions per era x class:
z=1 iff ACTIVE_YE, and z=1 iff INACTIVE (EXITED rows are the
other side in both). Gold rows of the derivation half are
clamped; pricing-half gold rows enter the fit unlabeled and
are scored. The unlabeled mass beyond the gold panel does not
enter pass 1: post-2001 shard accessions carry no era, and
pre-2001 non-gold bodies are not loaded by the harness's unit
load — extending the fit to that mass is a named follow-on,
not silently assumed.

EM: pi, per-clique sensitivity alpha and specificity beta,
initialized from the clamped half (add-1/2 smoothing), iterated
until the parameter sum moves < 1e-7 (max 500). Score: posterior
P(z=1|x) on the pricing half; P/R at posterior >= 0.5.

Standing bound, carried in the instrument: this scorer is a
selection instrument — it ranks, draws, and prioritizes; it
labels nothing, and no acceptance of it counts toward any
floor except through a blind read.

    em_scorer.py --knowns K --db-pre DB --leaves-py L
                 --hits-glob G --out-json O

Requires: zstandard, numpy, scikit-learn, scipy. Venue only.
"""
from __future__ import annotations

import argparse
import glob as globmod
import json
import math
import sys
import time
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import numpy as np  # noqa: E402

import bakeoff_pass2 as bp  # noqa: E402
import kmeans_extract as km  # noqa: E402

CLASSES = ("ir", "fx", "cp", "cr", "eq")


def clique_of(leaf):
    prefix, _, stem = leaf.partition(".")
    if stem.startswith("near_"):
        stem = stem[5:]
    return f"{prefix}.{stem.split('_')[0]}"


def em_fit(X, clamped):
    """X: (n_units, n_cliques) 0/1. clamped: dict row -> z.
    Returns (posterior, pi, alpha, beta, iters)."""
    n, f = X.shape
    z = np.full(n, 0.5)
    for i, v in clamped.items():
        z[i] = float(v)
    free = np.array([i for i in range(n) if i not in clamped])
    ci = np.array(sorted(clamped)) if clamped else np.array([], dtype=int)
    if len(ci):
        cz = z[ci]
        n1, n0 = (cz == 1).sum(), (cz == 0).sum()
        pi = float(cz.mean())
        alpha = np.array([(X[ci][cz == 1, j].sum() + 0.5) / (n1 + 1.0)
                          for j in range(f)])
        beta = np.array([((1 - X[ci][cz == 0, j]).sum() + 0.5) / (n0 + 1.0)
                         for j in range(f)])
    else:
        pi, alpha, beta = 0.3, np.full(f, 0.6), np.full(f, 0.8)
    prev = None
    iters = 0
    for iters in range(1, 501):
        if len(free):
            Xf = X[free]
            ll1 = (math.log(max(pi, 1e-9))
                   + Xf @ np.log(np.clip(alpha, 1e-9, 1))
                   + (1 - Xf) @ np.log(np.clip(1 - alpha, 1e-9, 1)))
            ll0 = (math.log(max(1 - pi, 1e-9))
                   + Xf @ np.log(np.clip(1 - beta, 1e-9, 1))
                   + (1 - Xf) @ np.log(np.clip(beta, 1e-9, 1)))
            mx = np.maximum(ll1, ll0)
            z[free] = (np.exp(ll1 - mx)
                       / (np.exp(ll1 - mx) + np.exp(ll0 - mx)))
        w1, w0 = z, 1 - z
        pi = float(w1.mean())
        alpha = np.clip((X * w1[:, None]).sum(axis=0) / max(w1.sum(), 1e-9),
                        1e-4, 1 - 1e-4)
        beta = np.clip(((1 - X) * w0[:, None]).sum(axis=0)
                       / max(w0.sum(), 1e-9), 1e-4, 1 - 1e-4)
        cur = float(pi + alpha.sum() + beta.sum())
        if prev is not None and abs(cur - prev) < 1e-7:
            break
        prev = cur
    return z, float(pi), alpha, beta, iters


def price_direction(rows, der, pri, X, target):
    clamped = {i: (1 if rows[i]["state"] == target else 0) for i in der}
    post, pi, alpha, beta, iters = em_fit(X, clamped)
    tp = fp = fn = 0
    scored = []
    for i in pri:
        pred = 1 if post[i] >= 0.5 else 0
        true = 1 if rows[i]["state"] == target else 0
        scored.append({"accession": rows[i]["accession"],
                       "posterior": round(float(post[i]), 4),
                       "true": true})
        if pred and true:
            tp += 1
        elif pred:
            fp += 1
        elif true:
            fn += 1
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    return {"target": target, "pi": round(pi, 4), "em_iters": iters,
            "pricing_units": len(pri),
            "precision": round(prec, 3) if prec is not None else None,
            "recall": round(rec, 3) if rec is not None else None,
            "tp": tp, "fp": fp, "fn": fn, "scored": scored}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--hits-glob", action="append", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    units, _ = bp.load_units(args.knowns, args.db_pre,
                             keep_toks=True, intern=True)
    body_fires = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)
    # Post-2001 gold rows have no held bodies, so load_units never
    # surfaces them; their cells form from the register directly,
    # firings from the shard matrix (the era leg's construction).
    import csv
    reg_rows = []
    with open(args.knowns) as fh:
        for r in csv.DictReader(fh):
            if int(r["fiscal_year"]) > 2000:
                reg_rows.append({
                    "accession": r["accession"], "cik": r["cik"],
                    "fy": int(r["fiscal_year"]),
                    "class": r["risk_class"], "state": r["state"]})
    shard_fires = {}
    for g in args.hits_glob:
        for path in sorted(globmod.glob(g)):
            with open(path) as fh:
                for line in fh:
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    shard_fires.setdefault(rec["adsh"], set()).add(rec["leaf"])
    out = {"form": "Dawid-Skene latent-class EM over family "
                   "cliques, per era x class, gold derivation half "
                   "clamped, pricing half scored at posterior>=0.5; "
                   "selection instrument only — labels nothing",
           "cells": {}}
    eras = sorted({km.era_of(u["fy"]) for u in units}
                  | {km.era_of(u["fy"]) for u in reg_rows})
    for era in eras:
        for cls in CLASSES:
            if era == "pre2001":
                rows = [u for u in units
                        if u["class"] == cls
                        and km.era_of(u["fy"]) == era]
            else:
                all_rows = [u for u in reg_rows
                            if u["class"] == cls
                            and km.era_of(u["fy"]) == era]
                # only shard-observed rows price: an accession
                # absent from the shard population is unobserved,
                # not a zero-hit filing (the era leg's bound)
                rows = [u for u in all_rows
                        if u["accession"] in shard_fires]
                gold_total = len(all_rows)
            if len(rows) < 8:
                continue
            fires_src = body_fires if era == "pre2001" else shard_fires
            leaf_universe = sorted({
                leaf for u in rows
                for leaf in fires_src.get(u["accession"], set())
                if leaf.split(".")[0] in (cls, "gen")})
            cliques = sorted({clique_of(l) for l in leaf_universe})
            if not cliques:
                continue
            cidx = {c: j for j, c in enumerate(cliques)}
            X = np.zeros((len(rows), len(cliques)), dtype=np.int8)
            for i, u in enumerate(rows):
                for leaf in fires_src.get(u["accession"], set()):
                    c = clique_of(leaf)
                    if c in cidx:
                        X[i, cidx[c]] = 1
            entry = {"gold_units": len(rows), "cliques": cliques}
            if era != "pre2001":
                entry["gold_rows_total"] = gold_total
                entry["joined_share"] = round(len(rows) / gold_total, 3) \
                    if gold_total else None
            for target in ("ACTIVE_YE", "INACTIVE"):
                der, pri = bp.split_basis(rows, target)
                entry[target] = price_direction(rows, der, pri, X, target)
            out["cells"][f"{era}/{cls}"] = entry
            print("cell done:", era, cls, "gold", len(rows),
                  "cliques", len(cliques), flush=True)
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("em_scorer done, wall", out["wall_s"])


if __name__ == "__main__":
    main()
