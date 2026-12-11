"""Lane 03 — the extraction pipeline (owner direction, 2026-11-29).

One entry over the whole extraction programme, built and smoke-tested
now so a thin cell's arrival is a census re-read, not a design task.
Plan of record: mining/extraction-bakeoff-plan.md (pipeline phase).

Stages:
  0. Census activation — the register is read at run start; a basis
     activates for supervised pricing when its held target side
     clears the SPEC S4 floor (30), and for discovery at 20 held
     target units (flagged sub-floor-for-pricing below 30). Skipped
     bases are named with their counts.
  1. Ingestion — gold spans (held bodies -> subject windows) and the
     182 leaves' firing sets per gold unit; the document x leaf
     firing matrix from the venue-resident EFTS hit shards.
  2. Instruments behind the common candidate form — KMeans (pass 1),
     necessity ranking / combination discovery / PMI collocations
     (pass 2 legs, imported), the window sweep (NEAR widths priced
     per class on gold: PMI pairs + the measured anchor pairs, each
     priced at widths 5/10/20/40/80 with the curve attached), and
     the firing-matrix legs (NMF topics, HDBSCAN families, leaf-graph
     neighbours, PU draw ordering, isolation-forest tail).
  3. Pricing — the shared harness (bakeoff_pass2): stratified
     derivation/pricing split, precision toward the basis target,
     survival at >= .80 precision with >= 3 pricing-half firings.

Requires: zstandard, numpy, scikit-learn, scipy. Venue only.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import glob as globmod
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bakeoff_pass2 as bp  # noqa: E402
import kmeans_extract as km  # noqa: E402
from families.battery import battery_phrases, load_leaves  # noqa: E402
from kmeans_extract import run_basis  # noqa: E402

FLOOR = 30
DISCOVERY_FLOOR = 20
SWEEP_WIDTHS = [5, 10, 20, 40, 80]
ANCHOR_PAIRS = [("swap", ("notional",)), ("swap", ("fair", "value")),
                ("forward", ("notional",)), ("option", ("notional",)),
                ("swap", ("designated",))]


# ---------------------------------------------------------------------------
# Stage 0 — census activation
# ---------------------------------------------------------------------------

def census_activation(knowns_path, units):
    rows = [r for r in csv.DictReader(open(knowns_path))
            if r["state"] in bp.RESOLVED]
    held = Counter((u["class"], u["era"], u["state"]) for u in units)
    reg = Counter((r["risk_class"], bp.era_of(int(r["fiscal_year"])),
                   r["state"]) for r in rows)
    table = {}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        for era in ("pre-2001", "fas133", "fas161", "offsetting", "asu2017"):
            a_reg = reg.get((cls, era, "ACTIVE_YE"), 0)
            a_held = held.get((cls, era, "ACTIVE_YE"), 0)
            table[f"A-{cls}:{era}"] = {
                "register_active": a_reg, "held_active": a_held,
                "pricing_active": a_held >= FLOOR}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        i_held = sum(v for (c, e, s), v in held.items()
                     if c == cls and s == "INACTIVE")
        table[f"B-{cls}"] = {
            "held_inactive": i_held,
            "discovery_active": i_held >= DISCOVERY_FLOOR,
            "pricing_at_floor": i_held >= FLOOR}
    return table


# ---------------------------------------------------------------------------
# Window sweep — NEAR widths priced per class on gold
# ---------------------------------------------------------------------------

def pair_distance(windows, a_tok, b_toks):
    """Min distance from an a-token to a b-phrase start, within windows."""
    if bp.INTERNED:
        a_tok = km.encode_token(a_tok)
        b_toks = km.encode_tokens(b_toks)
    best = None
    kb = len(b_toks)
    for win in windows:
        apos = [i for i, t in enumerate(win) if t == a_tok]
        if not apos:
            continue
        bpos = [i for i in range(len(win) - kb + 1)
                if tuple(win[i:i + kb]) == b_toks]
        for x in apos:
            j = bisect.bisect_left(bpos, x)
            for jj in (j - 1, j):
                if 0 <= jj < len(bpos):
                    d = abs(bpos[jj] - x)
                    if best is None or d < best:
                        best = d
    return best


def window_sweep(bases, pmi_result, pmi_dists=None):
    out = {}
    pairs_by_basis = defaultdict(set)
    for bname, res in pmi_result.items():
        for cand in res["candidates"]:
            a, b = cand["pair"]
            pairs_by_basis[bname].add((a, (b,)))
    for bname in bases:
        for a, btoks in ANCHOR_PAIRS:
            pairs_by_basis[bname].add((a, btoks))
    for bname, basis in bases.items():
        units, target = basis["units"], basis["target"]
        _, pri = bp.split_basis(units, target)
        rows = []
        for a, btoks in sorted(pairs_by_basis.get(bname, ())):
            sunk = None
            if pmi_dists and len(btoks) == 1:
                # Hoist R4: PMI pairs' pricing-half distances were
                # already computed by the PMI leg (same quantity:
                # min within-window token distance).
                sunk = pmi_dists.get(bname, {}).get(f"{a}|{btoks[0]}")
            if sunk is not None:
                dists = {i: sunk.get(i) for i in pri}
            else:
                dists = {i: pair_distance(units[i]["windows"], a, btoks)
                         for i in pri}
            curve = {}
            for w in SWEEP_WIDTHS:
                flags = {i: (dists[i] is not None and dists[i] <= w)
                         for i in pri}
                curve[w] = bp.price_firings(flags, units, pri, target)
            priced = [(w, c) for w, c in curve.items()
                      if c["precision"] is not None]
            best_w = None
            if priced:
                best_w = max(priced,
                             key=lambda wc: (wc[1]["precision"],
                                             wc[1]["firings"]))[0]
            rows.append({"pair": [a, " ".join(btoks)], "curve": curve,
                         "priced_argmax_width": best_w})
        out[bname] = rows
    return out


# ---------------------------------------------------------------------------
# Non-use basis (lane 11 pass 4, commit ee54599) — the INACTIVE side's
# basis statement, taken into ingestion in its stated form:
#   features = the NU forms as categorical features (lane 11's
#     families, refreshed by lane 11's own scripts) + per-class
#     battery counts and the 20 frame n-grams as numeric features +
#     class absence as a first-class feature (cr INACTIVE median
#     battery 0 vs ACTIVE 45 — the empty window is the spot).
#   support floor: nothing below 3 INACTIVE filings enters the basis.
#   mined grams are candidate vocabulary; reads dispose (the form
#     families unify what exact grams fragment — strongest pure mined
#     feature 6 filings vs the families' 35-92 rows).
#   window scope is not class scope unless the gram's subject is the
#     class (eq's AOCI boilerplate priced as extraction noise).
# This leg prices the pipeline-computable parts of the basis on the
# B bases: per-class absence (fired-leaf count == 0 over the full
# body) and frame n-gram presence, toward INACTIVE, with the support
# floor counted on the full basis. Lane 11's NU-1 candidate rides
# with it: fx "to date we have not [used]" (4 filings / 0 ACTIVE,
# specimen price at lane 11's count frame).
# ---------------------------------------------------------------------------

NONUSE_CANDIDATES = [("to date we have not", "fx")]


def class_battery_counts(units, firing):
    """Per unit: fired-leaf counts by class prefix (full-body eval)."""
    out = []
    for u in units:
        counts = Counter(lid.split(".")[0]
                         for lid in firing.get(u["accession"], []))
        out.append(counts)
    return out


def leg_nonuse(bases, firing, frame_ngrams, bcounts=None):
    out = {}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        basis = bases[f"B-{cls}"]
        units, target = basis["units"], basis["target"]
        _, pri = bp.split_basis(units, target)
        # Hoist R5: battery counts computed once per basis in main.
        counts = (bcounts or {}).get(f"B-{cls}") or \
            class_battery_counts(units, firing)
        entries = []
        # absence of the unit's own class battery — first-class feature
        full_inactive = [i for i, u in enumerate(units)
                         if u["state"] == "INACTIVE"]
        abs_flags_full = {i: counts[i].get(cls, 0) == 0
                          for i in range(len(units))}
        support = sum(1 for i in full_inactive if abs_flags_full[i])
        if support >= 3:
            price = bp.price_firings(
                {i: abs_flags_full[i] for i in pri}, units, pri, target)
            entries.append({"feature": f"absence_{cls}",
                            "kind": "absence",
                            "inactive_support_full_basis": support,
                            "price": price, "survives": bp.survives(price)})
        else:
            entries.append({"feature": f"absence_{cls}", "kind": "absence",
                            "inactive_support_full_basis": support,
                            "excluded": "below the 3-INACTIVE-filing floor"})
        # frame n-grams as numeric/presence features
        for gram in frame_ngrams.get(cls, []):
            toks = tuple(gram.split())
            fires_full = {i: bp.phrase_fires(units[i], toks)
                          for i in range(len(units))}
            support = sum(1 for i in full_inactive if fires_full[i])
            if support < 3:
                continue
            price = bp.price_firings({i: fires_full[i] for i in pri},
                                     units, pri, target)
            entries.append({"feature": gram, "kind": "frame_ngram",
                            "inactive_support_full_basis": support,
                            "price": price, "survives": bp.survives(price)})
        out[f"B-{cls}"] = entries
    # lane 11's NU-1 candidate family, priced as a phrase
    cand = {}
    for phrase, cls in NONUSE_CANDIDATES:
        toks = tuple(phrase.split())
        for bname in (f"A-{cls}", f"B-{cls}"):
            if bname not in bases:
                continue
            units, target = bases[bname]["units"], bases[bname]["target"]
            _, pri = bp.split_basis(units, target)
            flags = {i: bp.phrase_fires(units[i], toks) for i in pri}
            cand[bname] = bp.price_firings(flags, units, pri, target)
    out["nu1_candidates"] = {p: cand for p, _ in NONUSE_CANDIDATES}
    return out


# ---------------------------------------------------------------------------
# Subject-form dimension (register/SELF-REFERENCE.md, lane 13's
# tracked list; coordinator input 2026-11-29). A span's self-reference
# form is extracted alongside its terms: stance and subject
# attribution read through it — a denial or position in "we" form is
# the filer's own; the same words under another subject are not.
# Seed forms are the register's tracked list; the list's growth
# extends this dimension without redesign (forms are data here).
# Lane 02 prices acct-cik's exposure against the list — the exposure
# claim is a hypothesis until that price lands; this leg smoke-tests
# the dimension on the gold bases: per-form presence prices per
# basis, and the bases' top evidence candidates re-priced with
# firing restricted to filer-voice windows (we-family / the Company
# — the two forms with priced register specimens).
# ---------------------------------------------------------------------------

SUBJECT_FORMS = {
    "we": [("we",), ("us",), ("our",)],
    "the_company": [("the", "company")],
    "the_registrant": [("the", "registrant")],
    "the_partnership": [("the", "partnership")],
    "the_bank": [("the", "bank")],
    "the_fund": [("the", "fund")],
    "the_trust": [("the", "trust")],
    "the_corporation": [("the", "corporation")],
}
FILER_VOICE = ("we", "the_company")


_SUBJECT_FORMS_ID = None


def window_forms(window):
    global _SUBJECT_FORMS_ID
    pats_by_name = SUBJECT_FORMS
    if bp.INTERNED:
        if _SUBJECT_FORMS_ID is None:
            _SUBJECT_FORMS_ID = {
                name: [km.encode_tokens(p) for p in pats]
                for name, pats in SUBJECT_FORMS.items()}
        pats_by_name = _SUBJECT_FORMS_ID
    forms = set()
    for name, pats in pats_by_name.items():
        for pat in pats:
            k = len(pat)
            if any(tuple(window[i:i + k]) == pat
                   for i in range(len(window) - k + 1)):
                forms.add(name)
                break
    return forms


def phrase_fires_in(window, toks):
    if bp.INTERNED:
        toks = km.encode_tokens(toks)
    k = len(toks)
    return any(tuple(window[i:i + k]) == toks
               for i in range(len(window) - k + 1))


def unit_form_set(unit, cache):
    """Subject forms present in a unit's windows (hoist R3: one
    scan per unit, shared by the subject-form leg and
    combination-plus feature construction)."""
    key = (unit["accession"], unit["class"])
    if key not in cache:
        fs = set()
        for w in unit["windows"]:
            fs |= window_forms(w)
        cache[key] = fs
    return cache[key]


def leg_subject_forms(bases, ranking, forms_cache=None):
    cache = forms_cache if forms_cache is not None else {}
    out = {}
    for bname, basis in bases.items():
        units, target = basis["units"], basis["target"]
        _, pri = bp.split_basis(units, target)
        unit_forms = [unit_form_set(u, cache) for u in units]
        form_prices = {}
        for name in SUBJECT_FORMS:
            flags = {i: name in unit_forms[i] for i in pri}
            form_prices[name] = bp.price_firings(flags, units, pri, target)
        # top surviving evidence candidates of this basis, re-priced
        # with firing restricted to filer-voice windows
        seen, top = set(), []
        for mres in ranking[bname]["methods"].values():
            for c in mres["candidates"]:
                if c["survives"] and c["term"] not in seen:
                    seen.add(c["term"])
                    top.append(c["term"])
        top = top[:5]
        restricted = []
        for term in top:
            toks = tuple(term.split())
            flags = {}
            for i in pri:
                hit = False
                for w in units[i]["windows"]:
                    if phrase_fires_in(w, toks) and \
                            window_forms(w) & set(FILER_VOICE):
                        hit = True
                        break
                flags[i] = hit
            restricted.append({
                "term": term,
                "unrestricted": next(
                    c["price"] for mres in ranking[bname]["methods"].values()
                    for c in mres["candidates"] if c["term"] == term),
                "filer_voice_restricted": bp.price_firings(
                    flags, units, pri, target)})
        out[bname] = {"form_presence_prices": form_prices,
                      "restricted_candidates": restricted}
    return out


# ---------------------------------------------------------------------------
# Firing-matrix legs over the hit shards
# ---------------------------------------------------------------------------

def build_hit_matrix(hit_globs, cap=60000):
    pairs = set()
    files = []
    for g in hit_globs:
        files.extend(sorted(globmod.glob(g)))
    for path in files:
        with open(path) as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                pairs.add((rec["adsh"], rec["leaf"]))
    docs = sorted({d for d, _ in pairs})
    leaves = sorted({l for _, l in pairs})
    rng = np.random.default_rng(bp.SEED)
    capped = False
    if len(docs) > cap:
        keep = set(rng.choice(len(docs), cap, replace=False).tolist())
        docs = [d for i, d in enumerate(docs) if i in keep]
        capped = True
    didx = {d: i for i, d in enumerate(docs)}
    lidx = {l: j for j, l in enumerate(leaves)}
    from scipy import sparse
    rows, cols = [], []
    for d, l in pairs:
        if d in didx:
            rows.append(didx[d])
            cols.append(lidx[l])
    X = sparse.csr_matrix((np.ones(len(rows)), (rows, cols)),
                          shape=(len(docs), len(leaves)))
    return X, docs, leaves, {"files": files, "pairs": len(pairs),
                              "docs_capped": capped}


def hit_legs(hit_globs, knowns_path):
    from scipy import sparse
    from sklearn.cluster import HDBSCAN
    from sklearn.decomposition import NMF, TruncatedSVD
    from sklearn.ensemble import IsolationForest
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import normalize

    X, docs, leaves, meta = build_hit_matrix(hit_globs)
    out = {"ingest": {**meta, "docs": len(docs), "leaves": len(leaves)}}
    lidx = {l: j for j, l in enumerate(leaves)}

    # leaf-redundancy diagnostic (external-proposal item, adopted as
    # a reported diagnostic): Jaccard clustering of the leaves' hit
    # sets at >= 0.8 — near-duplicate leaves named as groups; the
    # matrix is not pruned (pricing decides what a group is worth).
    csc = X.tocsc()
    doc_sets = [set(csc.indices[csc.indptr[j]:csc.indptr[j + 1]].tolist())
                for j in range(len(leaves))]
    parent = list(range(len(leaves)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a in range(len(leaves)):
        for b in range(a + 1, len(leaves)):
            sa, sb = doc_sets[a], doc_sets[b]
            if not sa or not sb:
                continue
            j = len(sa & sb) / len(sa | sb)
            if j >= 0.8:
                ra, rb = find(a), find(b)
                if ra != rb:
                    parent[ra] = rb
    groups = {}
    for j in range(len(leaves)):
        groups.setdefault(find(j), []).append(leaves[j])
    out["leaf_redundancy"] = {
        "jaccard_threshold": 0.8,
        "groups": [g for g in groups.values() if len(g) >= 2]}

    # NMF topics over the firing matrix
    k = 12
    nmf = NMF(n_components=k, random_state=bp.SEED, init="nndsvda",
              max_iter=300)
    nmf.fit(X)
    topics = []
    for t in range(k):
        top = np.argsort(-nmf.components_[t])[:8]
        topics.append({"topic": t,
                       "top_leaves": [leaves[j] for j in top]})
    out["nmf_topics"] = topics

    # SVD reduction shared by HDBSCAN / isolation forest
    n_comp = min(50, min(X.shape) - 1)
    svd = TruncatedSVD(n_components=n_comp, random_state=bp.SEED)
    Z = svd.fit_transform(X)

    # HDBSCAN on the full capped matrix does not settle (baseline
    # smoke run, 2026-11-29: 60+ CPU-minutes in this leg, killed).
    # Cluster a seeded subsample; the noise share is the subsample's,
    # stated as such.
    hdb_n = min(len(docs), 15000)
    hdb_idx = np.sort(np.random.default_rng(bp.SEED).choice(
        len(docs), hdb_n, replace=False)) if hdb_n < len(docs) \
        else np.arange(len(docs))
    hdb = HDBSCAN(min_cluster_size=30, min_samples=10)
    labels = hdb.fit_predict(Z[hdb_idx])
    noise = int((labels == -1).sum())
    clusters = []
    for lab in sorted(set(labels) - {-1}):
        members = hdb_idx[np.where(labels == lab)[0]]
        rates = np.asarray(X[members].mean(axis=0)).ravel()
        top = np.argsort(-rates)[:5]
        clusters.append({"cluster": int(lab), "docs": int(len(members)),
                         "top_leaves": [leaves[j] for j in top
                                        if rates[j] > 0]})
    clusters.sort(key=lambda c: -c["docs"])
    out["hdbscan"] = {"clusters": clusters[:15], "n_clusters": len(clusters),
                      "clustered_docs": int(hdb_n),
                      "noise_docs": noise,
                      "noise_share": round(noise / hdb_n, 3)}

    # leaf-graph neighbours (PPMI over co-firing)
    co = (X.T @ X).toarray().astype(float)
    docfreq = np.asarray(X.sum(axis=0)).ravel().astype(float)
    n = float(len(docs))
    with np.errstate(divide="ignore", invalid="ignore"):
        ppmi = np.log((co * n) / np.outer(docfreq, docfreq) + 1e-12)
    ppmi[~np.isfinite(ppmi)] = 0.0
    ppmi = np.maximum(ppmi, 0.0)
    np.fill_diagonal(ppmi, 0.0)
    V = normalize(ppmi)
    sims = V @ V.T
    neighbours = {}
    for cls in ("ir", "fx", "cp", "cr", "eq", "crypto"):
        seeds = [l for l in leaves if l.startswith(cls + ".")][:6]
        found = {}
        for s in seeds:
            j = lidx[s]
            order = np.argsort(-sims[j])[:6]
            for o in order:
                if leaves[o] != s and sims[j, o] > 0:
                    found[leaves[o]] = round(float(sims[j, o]), 3)
        neighbours[cls] = [{"leaf": l, "cosine": c}
                           for l, c in sorted(found.items(),
                                              key=lambda kv: -kv[1])[:10]]
    out["leaf_neighbours"] = neighbours

    # PU draw ordering (Elkan-Noto over firing features)
    reg = {}
    for r in csv.DictReader(open(knowns_path)):
        reg.setdefault(r["accession"], set()).add(r["state"])
    pos_docs = [i for i, d in enumerate(docs)
                if "ACTIVE_YE" in reg.get(d, set())]
    rng = np.random.default_rng(bp.SEED)
    pos = np.array(pos_docs)
    rng.shuffle(pos)
    half = max(1, len(pos) // 2)
    train_pos, held_pos = pos[:half], pos[half:]
    pos_set = set(pos_docs)  # hoist R7: was rebuilt per document
    unl = np.array([i for i in range(len(docs)) if i not in pos_set])
    train_unl = rng.choice(unl, size=min(len(unl), 3 * len(train_pos)),
                           replace=False)
    Xtr = sparse.vstack([X[train_pos], X[train_unl]]).toarray()
    ytr = np.array([1] * len(train_pos) + [0] * len(train_unl))
    clf = LogisticRegression(max_iter=1000, C=1.0)
    clf.fit(Xtr, ytr)
    c_hat = float(clf.predict_proba(X[held_pos].toarray())[:, 1].mean()) \
        if len(held_pos) else 1.0
    p_all = clf.predict_proba(X.toarray())[:, 1]
    p_y = np.minimum(1.0, p_all / max(c_hat, 1e-6))

    def doc_row(i):
        fired = [leaves[j] for j in X[i].indices]
        return {"accession": docs[i], "score": round(float(p_y[i]), 3),
                "leaves_fired": fired[:12]}

    unl_mask = np.ones(len(docs), dtype=bool)
    unl_mask[pos_docs] = False
    ranked = np.argsort(-p_y)
    draw = [doc_row(i) for i in ranked if unl_mask[i]][:200]
    uncert = sorted((i for i in range(len(docs)) if unl_mask[i]),
                    key=lambda i: abs(p_y[i] - 0.5))[:100]
    out["pu"] = {"positives_in_store": len(pos_docs), "c_hat": round(c_hat, 3),
                 "draw_order": draw,
                 "uncertainty_draw": [doc_row(i) for i in uncert]}

    # isolation-forest tail
    iso = IsolationForest(n_estimators=200, contamination=0.02,
                          random_state=bp.SEED)
    scores = -iso.fit(Z).decision_function(Z)
    tail = np.argsort(-scores)[:100]
    out["isolation_tail"] = [
        {"accession": docs[i], "score": round(float(scores[i]), 3),
         "leaves_fired": [leaves[j] for j in X[i].indices][:12]}
        for i in tail]
    return out


# ---------------------------------------------------------------------------
# Convergence reconciliation (standing form, owner direction
# 2026-11-29; register/SELF-REFERENCE.md cadence). Structural, not a
# one-off: every pipeline run carries a reconciliation line — the
# inventory date its seed vocabulary was checked against and the
# gaps found or none. Seed vocabulary here = the subject-form list,
# the battery leaves, the anchor pairs, the frame n-grams. When lane
# 02's inventory lands as a machine-readable input (--inventory),
# the diff is computed against it; until then the line carries the
# last checked date and the register's standing gaps, stated as
# carried, never silently fresh.
# ---------------------------------------------------------------------------

def reconciliation_line(inventory_path):
    line = {"checked_against": "lane 02 acct-cik module-list inventory, "
                               "first edition 2026-11-29 "
                               "(harvest/acct-cik-inventory-2026-11-29.md)",
            "inventory_input": inventory_path or None,
            "gaps": [
                "the Bank: no acct-cik subject form; register entry "
                "carried by specimen (owner: lane 02 inventory side)",
                "the Fund: no acct-cik subject form; register entry "
                "carried by specimen (owner: lane 02 inventory side)",
                "our: partial exposure only (DET_OPT); open, owner "
                "lane 13",
                "EQ seeds: acct-cik carries 8 seed forms the programme "
                "does not (conversion option liability, bifurcated "
                "conversion, call/put warrants as instruments, call "
                "spreads, capped calls, accelerated share repurchases, "
                "margin loans, market-index forms) — EQ vocabulary "
                "growth queue, entry loose, priced per term x class "
                "x era (owner: lane 11 / lane 03 extraction)",
                "currency/commodity specifics run programme-side "
                "wider (10 currency + gasoline, heating oil "
                "programme-only) — no gap against the programme",
            ],
            "seed_vocabulary_sets": ["subject forms (register tracked "
                                     "list)", "battery leaves (182)",
                                     "anchor pairs", "frame n-grams "
                                     "(lane 11 basis)"]}
    if inventory_path:
        line["checked_against"] = f"inventory input {inventory_path}"
        line["note"] = ("machine-readable inventory supplied; diff "
                        "against its lists is computed by the "
                        "reconciliation step of the run that carries "
                        "the inventory's own schema")
    return line


# ---------------------------------------------------------------------------
# Derivation by combination (owner principle, 2026-11-29). Single
# features spot and propose; no single feature carries a verdict.
# The combination legs are the centre of gravity of the bake-off:
# single-feature yields (KMeans top terms, ranking survivors,
# subject forms, absence features, frame n-grams) are INPUTS to
# combination pricing. This leg builds the extended feature space
# per basis — leaf firings + the basis's ranking-survivor phrases +
# subject-form presence + class absence + frame n-grams — and runs
# the combination instruments (association rules, depth-limited
# tree) over it, under the shared harness.
# ---------------------------------------------------------------------------

def longitudinal_features(all_units, firing):
    """Firm-year features per unit (external-proposal delta, taken in
    2026-11-29): the firing matrix's filings stop being independent —
    for the same (cik, class), the t-1/t+1 held neighbours contribute
    persist: (leaf fires at t and in a held neighbour), novel: (fires
    at t, held neighbours exist, none fires it), ghost: (a held
    neighbour fires it, the unit does not — the comparative-year
    ghost), the firm's firing-count delta against its own persistent
    baseline (delta:above / delta:below), and era-peer heat (the
    leaf's firing share in the unit's era x class at or above its
    share in the other eras). Features in combination only, priced
    under the shared harness; never panel-derived verdicts. The bar
    they are read against is lane 11's priced EXITED boundary:
    separation only in class-scoped conjunction reads.
    Keyed by (accession, class)."""
    by_key = {}
    by_firm = {}
    for u in all_units:
        by_key[(u["accession"], u["class"])] = u
        by_firm.setdefault((u["cik"], u["class"]), []).append(u)
    era_class_leaf = {}
    era_class_n = Counter()
    for u in all_units:
        era_class_n[(u["era"], u["class"])] += 1
        for lid in firing.get(u["accession"], []):
            era_class_leaf.setdefault((u["era"], u["class"]), Counter())[lid] += 1
    out = {}
    for u in all_units:
        key = (u["accession"], u["class"])
        mine = set(firing.get(u["accession"], []))
        sibs = by_firm.get((u["cik"], u["class"]), [])
        neigh = [s for s in sibs
                 if abs(s["fy"] - u["fy"]) == 1]
        feats = set()
        if neigh:
            nf = set()
            for s in neigh:
                nf |= set(firing.get(s["accession"], []))
            for lid in mine & nf:
                feats.add(f"persist:{lid}")
            for lid in mine - nf:
                feats.add(f"novel:{lid}")
            for lid in nf - mine:
                feats.add(f"ghost:{lid}")
        others = [s for s in sibs if s is not u]
        if others:
            base = sum(len(firing.get(s["accession"], []))
                       for s in others) / len(others)
            if len(mine) > base:
                feats.add("delta:above")
            elif len(mine) < base:
                feats.add("delta:below")
        n_ec = era_class_n[(u["era"], u["class"])]
        for lid in mine:
            share_ec = era_class_leaf[(u["era"], u["class"])][lid] / n_ec
            other = [(e, c) for (e, c) in era_class_n
                     if c == u["class"] and e != u["era"]]
            share_o = (sum(era_class_leaf.get(k, Counter())[lid]
                           for k in other)
                       / max(1, sum(era_class_n[k] for k in other)))
            if share_ec >= share_o:
                feats.add(f"peerhot:{lid}")
        out[key] = feats
    return out


def extended_feature_sets(basis_name, basis, firing, ranking,
                          frame_ngrams, longit=None, bcounts=None,
                          forms_cache=None):
    units = basis["units"]
    phrases = []
    seen = set()
    for mres in ranking[basis_name]["methods"].values():
        for c in mres["candidates"]:
            if c["survives"] and c["term"] not in seen:
                seen.add(c["term"])
                phrases.append(c["term"])
    # Hoists R5/R3: shared battery counts and form sets when given.
    counts = (bcounts or {}).get(basis_name) or \
        class_battery_counts(units, firing)
    cache = forms_cache if forms_cache is not None else {}
    cls = basis_name[2:]
    sets = []
    for i, u in enumerate(units):
        s = set(firing.get(u["accession"], []))
        if longit:
            s |= longit.get((u["accession"], u["class"]), set())
        for ph in phrases:
            if bp.phrase_fires(u, tuple(ph.split())):
                s.add(f"ph:{ph}")
        for f in unit_form_set(u, cache):
            s.add(f"sf:{f}")
        # Manner-of-use dimension (register FEATURES.md; owner
        # ruling 2026-11-29): categorical features over the
        # filing's derivative complex, values from lane 13's
        # reads (load_units carries them on the unit). Features
        # in combination only — never a spotter, never priced
        # alone; the unstated values are the family's third
        # values, not absences.
        manner = u.get("manner") or {}
        s.add("manner:trading="
              + (manner.get("trading_statement") or "silent"))
        s.add("manner:designation="
              + (manner.get("designation") or "not_stated"))
        # Exotic-options mechanism family (register FEATURES.md
        # row 45; owner direction 2026-11-29): mechanism tokens
        # a read found on the filing's options complex, carried
        # on the unit by load_units. Context in combination
        # only — the mechanisms describe the complex; the class
        # evidence does the grounding.
        for mech in u.get("exotic") or []:
            s.add(f"exotic:{mech}")
        if counts[i].get(cls, 0) == 0:
            s.add(f"abs:{cls}")
        for gram in frame_ngrams.get(cls, []):
            if bp.phrase_fires(u, tuple(gram.split())):
                s.add(f"frame:{gram}")
        sets.append(s)
    return sets


CLASS_SUBJECT_TOKENS = {
    "ir": {"interest", "rate", "rates"},
    "fx": {"currency", "currencies", "exchange", "foreign"},
    "cp": {"commodity", "commodities", "gas", "oil", "petroleum",
           "agricultural", "energy", "metal", "metals"},
    "cr": {"credit"},
    "eq": {"equity", "stock", "share", "shares"},
}


def annotate_generic_context(result):
    """Owner rule (2026-11-29): a generic instrument term with no
    class prefix prices only in combination with class context,
    never as a standalone class signal. Provenance: this candidate
    form is inherited from acct-cik's composition form — generic
    bases composed with context, loose forms admitted only with
    context — carried as inheritance, not re-derived lane-side. Single-phrase candidates
    whose phrase carries no class-subject token are generic-form:
    their record must carry the combination they were priced in —
    the surviving combinations on the same basis (leaf rules, tree
    paths, combination-plus rules) that contain the phrase itself
    or a class leaf of the basis's class. A generic candidate with
    no such combination is marked incomplete, not standalone.
    Applied to the assembled output; leg internals are untouched.
    """
    combos_by_basis = {}
    for section in ("combinations", "combination_plus"):
        for bname, res in (result.get(section) or {}).items():
            if not isinstance(res, dict):
                continue
            combos = combos_by_basis.setdefault(bname, [])
            for rule in res.get("assoc_rules", []):
                if rule.get("survives"):
                    price = rule.get("price") or {}
                    combos.append({
                        "items": rule.get("leaves") or rule.get("features"),
                        "precision": price.get("precision"),
                        "fires": price.get("firings"),
                        "source": section})
            for path in res.get("tree_paths", []):
                if path.get("survives"):
                    price = path.get("price") or {}
                    combos.append({
                        "items": [c.get("leaf") or c.get("feature")
                                  for c in path["conditions"]],
                        "precision": price.get("precision"),
                        "fires": price.get("firings"),
                        "source": section})

    def annotate(cand, bname, phrase):
        cls = bname.split("-")[1] if "-" in bname else None
        subjects = CLASS_SUBJECT_TOKENS.get(cls, set())
        toks = set(phrase.split())
        generic = not (toks & subjects)
        cand["generic_form"] = generic
        if not generic:
            cand["context_required"] = False
            cand["complete"] = True
            return
        cand["context_required"] = True
        ctx = []
        for combo in combos_by_basis.get(bname, []):
            items = combo["items"]
            if f"ph:{phrase}" in items or \
                    any(str(it).startswith(f"{cls}.") for it in items):
                ctx.append(combo)
        cand["priced_in_combination"] = ctx[:5]
        cand["complete"] = bool(ctx)

    for bname, res in (result.get("ranking") or {}).items():
        for mres in res["methods"].values():
            for cand in mres["candidates"]:
                annotate(cand, bname, cand["term"])
    for entry in result.get("pass1_candidate_prices") or []:
        for bname, price in entry.get("prices", {}).items():
            if isinstance(price, dict):
                annotate(price, bname, entry["phrase"])
    return result


def longitudinal_exited_readout(all_units, longit):
    """Specimen readout against lane 11's priced EXITED boundary:
    class-scoped conjunctions of longitudinal features, priced toward
    EXITED_YE on the full held class population (no split — EXITED
    counts are specimen-scale; named as such)."""
    forms = {
        "any_ghost": lambda f: any(x.startswith("ghost:") for x in f),
        "any_persist": lambda f: any(x.startswith("persist:") for x in f),
        "any_novel": lambda f: any(x.startswith("novel:") for x in f),
        "ghost_and_persist": lambda f: (
            any(x.startswith("ghost:") for x in f)
            and any(x.startswith("persist:") for x in f)),
        "ghost_and_delta_below": lambda f: (
            any(x.startswith("ghost:") for x in f)
            and "delta:below" in f),
        "persist_and_delta_above": lambda f: (
            any(x.startswith("persist:") for x in f)
            and "delta:above" in f),
    }
    out = {}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        pop = [u for u in all_units if u["class"] == cls]
        n_ex = sum(1 for u in pop if u["state"] == "EXITED_YE")
        rows = {}
        for name, fn in forms.items():
            fired = [u for u in pop
                     if fn(longit.get((u["accession"], cls), set()))]
            hits = sum(1 for u in fired if u["state"] == "EXITED_YE")
            rows[name] = {"firings": len(fired), "exited": hits,
                          "precision_to_exited": round(hits / len(fired), 3)
                          if fired else None}
        out[cls] = {"held_units": len(pop), "exited_units": n_ex,
                    "forms": rows}
    return out


def leg_combination_plus(bases, firing, ranking, frame_ngrams,
                         all_units, bcounts=None, forms_cache=None):
    from sklearn.tree import DecisionTreeClassifier
    longit = longitudinal_features(all_units, firing)
    out = {"longitudinal_exited_readout":
           longitudinal_exited_readout(all_units, longit)}
    for bname, basis in bases.items():
        units, target = basis["units"], basis["target"]
        der, pri = bp.split_basis(units, target)
        sets = extended_feature_sets(bname, basis, firing, ranking,
                                     frame_ngrams, longit, bcounts,
                                     forms_cache)
        y = np.array([1 if u["state"] == target else 0 for u in units])
        der_trans = [sets[i] for i in der]
        min_sup = max(3, int(0.10 * len(der)))
        freq = bp.apriori(der_trans, min_sup)
        base_rate = float(y[der].mean()) if len(der) else 0.0
        rules = []
        for itemset, sup in freq.items():
            if len(itemset) < 2:
                continue
            hits = sum(1 for t, i in zip(der_trans, der)
                       if itemset <= t and units[i]["state"] == target)
            conf = hits / sup if sup else 0.0
            if conf < 0.80:
                continue
            price = bp.price_firings(
                {i: itemset <= sets[i] for i in pri}, units, pri, target)
            rules.append({"features": sorted(itemset),
                          "derivation_support": sup,
                          "derivation_confidence": round(conf, 3),
                          "lift": round(conf / base_rate, 2)
                                  if base_rate else None,
                          "price": price, "survives": bp.survives(price)})
        rules.sort(key=lambda r: (-r["derivation_confidence"],
                                  -r["derivation_support"],
                                  r["features"]))
        feats = sorted({f for s in sets for f in s})
        fidx = {f: j for j, f in enumerate(feats)}
        F = np.zeros((len(units), len(feats)), dtype=np.int8)
        for i, s in enumerate(sets):
            for f in s:
                F[i, fidx[f]] = 1
        tree = DecisionTreeClassifier(max_depth=4, min_samples_leaf=3,
                                      random_state=bp.SEED)
        tree.fit(F[der], y[der])
        paths = []

        def walk(node, conds):
            left = tree.tree_.children_left[node]
            right = tree.tree_.children_right[node]
            if left == -1:
                vals = tree.tree_.value[node][0]
                n_node = int(tree.tree_.n_node_samples[node])
                purity = float(vals[1] / vals.sum()) if vals.sum() else 0.0
                if purity >= 0.80 and n_node >= 3 and conds:
                    flags = {i: all((feats[f] in sets[i]) == want
                                    for f, want in conds) for i in pri}
                    price = bp.price_firings(flags, units, pri, target)
                    paths.append({
                        "conditions": [{"feature": feats[f],
                                        "fires": bool(want)}
                                       for f, want in conds],
                        "derivation_support": n_node,
                        "derivation_purity": round(purity, 3),
                        "price": price, "survives": bp.survives(price)})
                return
            feat = tree.tree_.feature[node]
            walk(left, conds + [(feat, False)])
            walk(right, conds + [(feat, True)])

        walk(0, [])
        paths.sort(key=lambda p: (-p["derivation_purity"],
                                  -p["derivation_support"],
                                  [(c["feature"], c["fires"])
                                   for c in p["conditions"]]))
        out[bname] = {"feature_space": len(feats),
                      "assoc_rules": rules[:15], "tree_paths": paths[:15]}
    return out


# ---------------------------------------------------------------------------
# Tagging corpus — acct-cik's prose capture (owner direction,
# 2026-11-29). The capture is filing-originated text; tagged with the
# module lists it becomes extraction material alongside the gold
# spans — vocabulary discovery and feature derivation at a scale the
# gold alone does not reach, with gold still pricing everything it
# emits. Schema per lane 02's inventory (harvest/acct-cik-inventory-
# 2026-11-29.md, prose-capture section): web_data.db, keyed by url —
#   webpage_result(url, matches)      matched sentence spans
#   report_data(url, cik, year)       the filing keying
#   category(url, categories)         classifier outputs
#   attributes(url, attributes)       classifier outputs
#   discarded_sentences(id, url, sentence, discard_reason)
# Intake form (lane 02's statement): webpage_result joined to
# report_data on url gives (cik, year)-keyed spans; the capture's
# own category/attributes ride as tags; discarded_sentences is the
# negative-side corpus with reason labels. Each span is tagged here
# with the pipeline's dimensions: subject forms, battery leaf
# firings at sentence scale, and its capture tags. Discovery legs
# over the tagged spans (span TF-IDF clustering / NMF — the
# text-span forms the hit shards could not carry) emit candidates
# into the common form; the gold harness prices them.
# State today: the capture is ABSENT from this checkout (lane 02's
# named gap; size not measurable here). The stage therefore runs in
# named-gap form — it states the gap and skips — and runs whole the
# moment a slice is present at --capture-db.
# ---------------------------------------------------------------------------

def tagging_corpus_stage(capture_db, leaves_py):
    import sqlite3
    if not capture_db or not Path(capture_db).exists():
        return {"state": "named gap — capture absent from this "
                         "checkout (lane 02 inventory, 2026-11-29); "
                         "stage runs whole when a slice is present",
                "schema_expected": ["webpage_result(url, matches)",
                                    "report_data(url, cik, year)",
                                    "category(url, categories)",
                                    "attributes(url, attributes)",
                                    "discarded_sentences(id, url, "
                                    "sentence, discard_reason)"]}
    con = sqlite3.connect(f"file:{capture_db}?mode=ro", uri=True)
    tables = {r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    need = {"webpage_result", "report_data", "discarded_sentences"}
    if not need <= tables:
        con.close()
        return {"state": f"schema mismatch — tables present: "
                         f"{sorted(tables)}; expected at least "
                         f"{sorted(need)}"}
    n_spans = con.execute("SELECT COUNT(*) FROM webpage_result").fetchone()[0]
    n_keyed = con.execute(
        "SELECT COUNT(*) FROM webpage_result w JOIN report_data r "
        "ON r.url = w.url").fetchone()[0]
    n_disc = con.execute(
        "SELECT COUNT(*) FROM discarded_sentences").fetchone()[0]
    reasons = con.execute(
        "SELECT discard_reason, COUNT(*) FROM discarded_sentences "
        "GROUP BY discard_reason ORDER BY 2 DESC LIMIT 10").fetchall()
    con.close()
    return {"state": "capture present — tagging ingestion available; "
                     "span tagging + discovery legs run in the "
                     "pipeline's venue form on the named slice",
            "webpage_result_rows": n_spans, "keyed_rows": n_keyed,
            "discarded_rows": n_disc,
            "discard_reasons_top": reasons,
            "leaves_py": leaves_py}


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--hits-glob", action="append", default=[])
    ap.add_argument("--nonuse-data", default="",
                    help="lane 11's nonuse-mlbasis-data.json (counts frame)")
    ap.add_argument("--inventory", default="",
                    help="lane 02's acct-cik module-list inventory, "
                         "when it lands in machine-readable form")
    ap.add_argument("--capture-db", default="",
                    help="acct-cik prose capture (web_data.db slice), "
                         "when a slice is present")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    walls = {}
    walls_mem = {}

    def mark(leg, t0):
        walls[leg] = round(time.time() - t0, 1)
        import resource
        walls_mem[leg] = round(
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
        print("leg done:", leg, walls[leg], "peakRSS_MB", walls_mem[leg],
              flush=True)

    battery = battery_phrases(load_leaves(args.leaves_py))
    units, _cache = bp.load_units(args.knowns, args.db_pre, keep_toks=True, intern=True)
    bases = bp.make_bases(units)

    # Optimization hoists R1/R5/R3 shared artifacts: per-basis
    # n-gram counts counted once (sharded); both TF-IDF matrices
    # (ranking over all rows, KMeans over its clustered rows) derive
    # from them. Battery counts and form sets are built once, after
    # the firing sets exist, and threaded into the legs that use them.
    from kmeans_extract import count_units_par, matrix_from_counts
    workers = os.cpu_count() or 8
    matrices = {}
    for name, b in bases.items():
        bu = b["units"]
        min_df = 2 if b["kind"] == "cell" else 3
        counts = count_units_par(bu, workers)
        ranking_mx = matrix_from_counts(counts, list(range(len(bu))),
                                        min_df)
        if name.startswith("A-"):
            km_rows = [i for i, u in enumerate(bu) if u["windows"]]
        else:
            km_rows = [i for i, u in enumerate(bu)
                       if u["state"] == "INACTIVE" and u["windows"]]
        km_mx = matrix_from_counts(counts, km_rows, min_df) \
            if len(km_rows) >= 12 else None
        matrices[name] = {"ranking": ranking_mx, "kmeans": km_mx}
    forms_cache = {}

    t0 = time.time()
    activation = census_activation(args.knowns, units)
    walls["census"] = round(time.time() - t0, 1)
    result = {"reconciliation": reconciliation_line(args.inventory),
              "tagging_corpus": tagging_corpus_stage(args.capture_db,
                                                     args.leaves_py),
              "activation": activation, "bases": {
        name: {"units": len(b["units"]), "target": b["target"],
               "target_units": sum(1 for u in b["units"]
                                   if u["state"] == b["target"])}
        for name, b in bases.items()}}

    t0 = time.time()
    km = {}
    for cls in ("fx", "cp"):
        km[f"A-{cls}"] = run_basis(
            f"A-{cls}-pre2001-cell", bases[f"A-{cls}"]["units"], min_df=2,
            kmax=8, battery=battery, kind="cell",
            prebuilt=matrices[f"A-{cls}"]["kmeans"])
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        side = [u for u in bases[f"B-{cls}"]["units"]
                if u["state"] == "INACTIVE"]
        km[f"B-{cls}"] = run_basis(
            f"B-{cls}-inactive", side, min_df=3, kmax=14, battery=battery,
            kind="inactive", prebuilt=matrices[f"B-{cls}"]["kmeans"])
    result["kmeans"] = km
    mark("kmeans", t0)

    t0 = time.time()
    result["ranking"] = {n: bp.leg_ranking(n, b, battery,
                                           matrices[n]["ranking"])
                         for n, b in bases.items()}
    mark("ranking", t0)

    t0 = time.time()
    firing = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)
    bcounts = {n: class_battery_counts(b["units"], firing)
               for n, b in bases.items()}
    result["combinations"] = {n: bp.leg_combinations(n, b, firing)
                              for n, b in bases.items()}
    mark("combinations", t0)

    t0 = time.time()
    pmi_sinks = {n: {} for n in bases}
    result["pmi"] = {n: bp.leg_pmi(n, b, pmi_sinks[n])
                     for n, b in bases.items()}
    mark("pmi", t0)

    t0 = time.time()
    result["window_sweep"] = window_sweep(bases, result["pmi"], pmi_sinks)
    mark("window_sweep", t0)

    t0 = time.time()
    result["pass1_candidate_prices"] = bp.price_pass1(bases)
    mark("pass1_pricing", t0)

    t0 = time.time()
    result["subject_forms"] = leg_subject_forms(bases, result["ranking"],
                                                forms_cache)
    mark("subject_forms", t0)

    frame = {}
    if args.nonuse_data:
        t0 = time.time()
        nu = json.loads(Path(args.nonuse_data).read_text())
        frame = {cls: sorted(nu[cls]["ngrams"].keys()) for cls in nu}
        result["nonuse_basis_statement"] = {
            cls: {"class_hit_medians": {
                s: nu[cls]["class_hits"][s]["median_class_hits"]
                for s in nu[cls]["class_hits"]},
                "frame_ngrams": len(frame[cls])} for cls in nu}
        result["nonuse_leg"] = leg_nonuse(bases, firing, frame, bcounts)
        mark("nonuse_leg", t0)

    t0 = time.time()
    result["combination_plus"] = leg_combination_plus(
        bases, firing, result["ranking"], frame, units, bcounts,
        forms_cache)
    mark("combination_plus", t0)

    if args.hits_glob:
        t0 = time.time()
        result["hit_legs"] = hit_legs(args.hits_glob, args.knowns)
        mark("hit_legs", t0)

    result = annotate_generic_context(result)
    result["walls_s"] = walls
    result["walls_mem_mb"] = walls_mem
    Path(args.out_json).write_text(json.dumps(result, indent=1))
    for name, act in activation.items():
        print("activation", name, act)
    print("walls", walls)
    print("DONE")


if __name__ == "__main__":
    main()
