"""Lane 03 — extraction bake-off pass 2: the gold legs.

One pricing harness, three instruments, on the identical bases as
pass 1 (KMeans), plus the shared held-out pricing of pass 1's emitted
candidates. Plan of record: mining/extraction-bakeoff-plan.md.

Bases (gold population identical to pass 1; target framing stated):
  A-fx / A-cp : the at-floor cells (pre-2001 fx / cp register rows),
                target ACTIVE_YE.
  B-<class>   : all held pre-2001 register rows of the class,
                target INACTIVE (the plan's separation price).
Post-2001 rows have no reachable body today (EQ fixture copy behind
local-main's down transport) and are counted as drops, as in pass 1.

Legs:
  1. Necessity ranking — L1 logistic regression, complement Naive
     Bayes, chi-square / mutual information (baseline) on the same
     TF-IDF n-gram space as pass 1. Ranked terms per basis; top
     content-edged phrases not already in the battery are candidates.
  2. Combination discovery — the 182 leaves evaluated per gold unit;
     FP-Growth-style association rules (Apriori to size 3) and a
     depth-limited decision tree (depth <= 4) over the firing sets.
  3. Window derivation — PMI collocations over the gold spans by
     distance band; a pair peaking in a band is a NEAR candidate at
     that band's width.

Shared price: per basis, a stratified derivation/pricing split
(seed 20261129, 50/50). Candidates derive on the derivation half and
price on the pricing half: precision toward the basis target with
firing support. Survival cut: pricing-half precision >= .80 with
>= 3 firings. Pass-1 candidates carry a derivation-overlap note
(they were derived on the full basis in pass 1); they are priced on
the same pricing halves for comparability.

Requires: zstandard, numpy, scikit-learn. Venue execution only.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import itertools
import json
import math
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import kmeans_extract as km
import mine_pre2001
from kmeans_extract import body_text, era_of, load_battery_phrases, span_windows
from mine_full import STOPWORDS, TOKEN_RE, html_to_text

RESOLVED = ("ACTIVE_YE", "INACTIVE", "EXITED_YE")

# Token interning (item 6): set by load_units(intern=True); the
# kmeans_extract module holds the vocabulary. Consumers in this
# module translate at their boundary and decode at emission, so
# every emitted value is the string form either way.
INTERNED = False
SEED = 20261129
SURVIVE_PREC = 0.80
SURVIVE_SUP = 3

# Pass-1 emitted candidates (mining/kmeans-pass1.md S5) with the basis
# they were emitted from; priced here under the shared harness.
PASS1_CANDIDATES = [
    ("rate swaps", "A-cp", "evidence"),
    ("fair values", "A-cp", "evidence"),
    ("exchange rates", "B-eq", "evidence"),
    ("forward contracts", "A-cp", "confirmation"),
    ("stock option", "B-fx", "context"),
    ("non-qualified stock option", "B-cp", "context"),
    ("preferred stock", "B-cr", "context"),
    ("employee stock ownership", "B-cr", "context"),
    ("income per common", "B-cr", "context"),
    ("cash dividends", "B-cr", "context"),
    ("outstanding common shares", "B-eq", "context"),
    ("private securities litigation", "B-fx", "context"),
    ("litigation reform act", "B-fx", "context"),
    ("securities litigation reform", "B-fx", "context"),
    ("private securities", "B-fx", "context"),
    ("consolidated results", "B-fx", "context"),
    ("future events", "B-fx", "context"),
    ("reference to exhibit", "A-fx", "context"),
    ("filed as exhibit", "B-ir", "context"),
    ("incorporated herein", "B-fx", "context"),
    ("herein by reference", "B-fx", "context"),
    ("fiscal year ended", "A-fx", "context"),
    ("projected benefit obligation", "B-eq", "context"),
    ("projected benefit", "B-eq", "context"),
    ("benefit obligation", "B-eq", "context"),
    ("regulatory assets", "B-cr", "context"),
]


# ---------------------------------------------------------------------------
# Units and bases
# ---------------------------------------------------------------------------

def load_units(knowns_path, db_pre, keep_toks=False, intern=False,
               normalize_years=False, normalize_amounts=False):
    # Normalization scope (owner, 2026-11-29, narrowed): the
    # normalized stream is the NEAR / n-gram phrase-space path's
    # input (ranking, PMI, suffix legs, the coverage census, the
    # ablation's phrase-series rung). Form-(a) feature spaces —
    # the leaf-firing matrix, tfidf — load literal unless a leg
    # prices the normalized variant explicitly and reports both
    # forms; leaf-firing consumers load without these flags.
    from kmeans_extract import (tokenize, tokenize_normalized,
                                tokenize_years, windows_from_toks)
    rows = [r for r in csv.DictReader(open(knowns_path)) if r["state"] in RESOLVED]
    cache = {}
    units = []
    for r in rows:
        fy = int(r["fiscal_year"])
        # No fiscal-year cut: body reachability is the
        # store's own fact — body_text returns None for a
        # body the store does not hold, and the None filter
        # below excludes it. (The former fy>2000 cut was a
        # reachability assumption from before the post-2001
        # fixture; over that fixture it emptied every basis.)
        text = body_text(db_pre, r["accession"], cache)
        if text is None:
            continue
        unit = {
            "cik": r["cik"], "fy": fy, "accession": r["accession"],
            "class": r["risk_class"], "state": r["state"], "era": era_of(fy),
        }
        # Manner-of-use dimension (register FEATURES.md, owner
        # ruling 2026-11-29): filing-level categorical values
        # carried in the row's features JSON under "manner",
        # taken from lane 13's reads — never detected here.
        # Absent keys take the family's unstated values.
        manner = {}
        try:
            feats = json.loads(r.get("features") or "{}")
            if isinstance(feats, dict):
                manner = feats.get("manner") or {}
        except (ValueError, TypeError):
            manner = {}
        unit["manner"] = {
            "trading_statement": manner.get("trading_statement")
            or "silent",
            "designation": manner.get("designation") or "not_stated",
        }
        # Exotic-options mechanism family (register FEATURES.md
        # row 45, owner direction 2026-11-29): context carried
        # in the class row's features JSON under "exotic" —
        # mechanism tokens a read found (strike, barrier,
        # knock_in, knock_out, averaging, asian, lookback, …),
        # taken from lane 13's reads, never detected here.
        # Consumed as combination-plus context only.
        exotic = []
        try:
            feats = json.loads(r.get("features") or "{}")
            if isinstance(feats, dict):
                raw = (feats.get("exotic") or {}).get("mechanism") or []
                if isinstance(raw, str):
                    raw = [raw]
                exotic = sorted({str(v).strip().lower()
                                 .replace(" ", "_").replace("-", "_")
                                 for v in raw if str(v).strip()})
        except (ValueError, TypeError):
            exotic = []
        unit["exotic"] = exotic
        if keep_toks or normalize_years or normalize_amounts:
            # Optimization hoist R6: tokenize once — the windows and
            # the leaf-firing evaluation share the token list.
            if normalize_amounts:
                toks = tokenize_normalized(text, fy)
            elif normalize_years:
                toks = tokenize_years(text, fy)
            else:
                toks = tokenize(text)
            unit["toks"] = toks
            unit["windows"] = windows_from_toks(toks)
        else:
            unit["windows"] = span_windows(text)
        units.append(unit)
    if intern:
        global INTERNED
        from kmeans_extract import tokenize
        for u in units:
            if "toks" not in u:
                text = body_text(db_pre, u["accession"], cache)
                u["toks"] = tokenize(text) if text is not None else []
        km.intern_units(units)
        INTERNED = True
    return units, cache


def make_bases(units):
    bases = {}
    for cls in ("fx", "cp"):
        cell = [u for u in units if u["class"] == cls]
        bases[f"A-{cls}"] = {"units": cell, "target": "ACTIVE_YE", "kind": "cell"}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        side = [u for u in units if u["class"] == cls]
        bases[f"B-{cls}"] = {"units": side, "target": "INACTIVE", "kind": "inactive"}
    return bases


_SPLIT_CACHE = {}
_PHRASE_CACHE = {}


def split_basis(units, target):
    """Stratified 50/50 derivation/pricing split on the binary target.

    Memoized on the unit-list object (optimization hoist R8: every
    leg recomputed the identical split; the lists are run-lived).
    """
    key = (id(units), target)
    if key in _SPLIT_CACHE:
        return _SPLIT_CACHE[key]
    rng = np.random.default_rng(SEED)
    pos = [i for i, u in enumerate(units) if u["state"] == target]
    neg = [i for i, u in enumerate(units) if u["state"] != target]
    rng.shuffle(pos)
    rng.shuffle(neg)
    der = sorted(pos[: len(pos) // 2] + neg[: len(neg) // 2])
    pri = sorted(set(range(len(units))) - set(der))
    _SPLIT_CACHE[key] = (der, pri)
    return der, pri


# ---------------------------------------------------------------------------
# Firing primitives (pricing half evaluation)
# ---------------------------------------------------------------------------

def phrase_fires(unit, phrase_tokens):
    """Memoized (optimization hoist R2): the same (unit, phrase)
    pairs are queried by the ranking legs, pass-1 pricing, the
    non-use leg, the subject-form restriction and combination-plus.
    Keyed by (accession, class, phrase); run-bounded."""
    key = (unit["accession"], unit["class"], phrase_tokens)
    hit = _PHRASE_CACHE.get(key)
    if hit is not None:
        return hit
    toks = km.encode_tokens(phrase_tokens) if INTERNED else phrase_tokens
    k = len(toks)
    res = False
    for win in unit["windows"]:
        for i in range(len(win) - k + 1):
            if tuple(win[i:i + k]) == toks:
                res = True
                break
        if res:
            break
    _PHRASE_CACHE[key] = res
    return res


def price_firings(fire_flags, units, idxs, target):
    """fire_flags: dict unit-index -> bool over the basis unit list."""
    fired = [i for i in idxs if fire_flags.get(i)]
    if not fired:
        return {"firings": 0, "precision": None, "recall_share": None}
    hits = sum(1 for i in fired if units[i]["state"] == target)
    total_target = sum(1 for i in idxs if units[i]["state"] == target)
    return {"firings": len(fired),
            "precision": round(hits / len(fired), 3),
            "recall_share": round(hits / total_target, 3) if total_target else None}


def survives(price):
    return (price["precision"] is not None and price["precision"] >= SURVIVE_PREC
            and price["firings"] >= SURVIVE_SUP)


def content_edged(term):
    words = term.split()
    return words[0] not in STOPWORDS and words[-1] not in STOPWORDS


# ---------------------------------------------------------------------------
# Leg 1 — necessity ranking
# ---------------------------------------------------------------------------

def leg_ranking(basis_name, basis, battery, prebuilt=None):
    from kmeans_extract import build_matrix
    from sklearn.feature_selection import chi2, mutual_info_classif
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import ComplementNB

    units, target = basis["units"], basis["target"]
    min_df = 2 if basis["kind"] == "cell" else 3
    if prebuilt is not None:
        X, vocab = prebuilt
    else:
        X, vocab = build_matrix(units, min_df)
    y = np.array([1 if u["state"] == target else 0 for u in units])
    der, pri = split_basis(units, target)
    out = {"basis": basis_name, "methods": {}}
    rankings = {}

    # sklearn >= 1.8: penalty= is deprecated; l1_ratio=1.0 is the L1
    # form. (The pass-2 run of record used penalty="l1" under a
    # deprecation warning; the pipeline carries this cured form.)
    lr = LogisticRegression(solver="saga", l1_ratio=1.0, C=1.0,
                            max_iter=1000, random_state=SEED)
    lr.fit(X[der], y[der])
    coef = lr.coef_[0]
    rankings["l1_logreg"] = sorted(range(len(vocab)), key=lambda j: -coef[j])

    nb = ComplementNB()
    nb.fit(X[der], y[der])
    if nb.classes_.tolist() == [0, 1]:
        score = nb.feature_log_prob_[1] - nb.feature_log_prob_[0]
    else:
        score = np.zeros(len(vocab))
    rankings["complement_nb"] = sorted(range(len(vocab)), key=lambda j: -score[j])

    chi, _ = chi2(X[der], y[der])
    chi = np.nan_to_num(chi)
    rankings["chi2"] = sorted(range(len(vocab)), key=lambda j: -chi[j])
    mi = mutual_info_classif(X[der], y[der], random_state=SEED)
    rankings["mutual_info"] = sorted(range(len(vocab)), key=lambda j: -mi[j])

    for method, order in rankings.items():
        top_terms = [{"term": km.decode_gram(vocab[j]) if INTERNED else " ".join(vocab[j]),
                      "rank": r + 1, "ngram": len(vocab[j])}
                     for r, j in enumerate(order[:25])]
        cands = []
        for j in order:
            term = km.decode_gram(vocab[j]) if INTERNED else " ".join(vocab[j])
            if len(vocab[j]) < 2 or term in battery or not content_edged(term):
                continue
            # phrase_fires takes string tokens; vocab[j] is passed
            # via the decoded term so the interned path encodes
            # exactly what the string path compares (passing the
            # vocab entry itself would double-encode under
            # interning — ids are not tokens).
            flags = {i: phrase_fires(units[i], tuple(term.split()))
                     for i in pri}
            price = price_firings(flags, units, pri, target)
            cands.append({"term": term, "price": price,
                          "survives": survives(price)})
            if len(cands) >= 10:
                break
        out["methods"][method] = {"top_terms": top_terms, "candidates": cands}
    return out


# ---------------------------------------------------------------------------
# Leg 2 — combinations over the 182 leaf firings
# ---------------------------------------------------------------------------

_LEAF_PARSED = []
_LEAF_IDS = []
_DB_PATH = ""
_TOKS = {}


def _init_leaf_globals(ids, parsed, db_path):
    global _LEAF_PARSED, _LEAF_IDS, _DB_PATH
    _LEAF_IDS, _LEAF_PARSED, _DB_PATH = ids, parsed, db_path


def _leaf_worker(accession):
    if accession in _TOKS:
        # Hoist R6: tokens supplied by the caller's single
        # tokenization; no decompress/linearize/tokenize here.
        toks = _TOKS[accession]
        cache = {}
        return accession, [lid for lid, parsed
                           in zip(_LEAF_IDS, _LEAF_PARSED)
                           if mine_pre2001.leaf_fires(toks, parsed, cache)]
    import sqlite3
    import zstandard
    con = sqlite3.connect(f"file:{_DB_PATH}?mode=ro", uri=True)
    row = con.execute("SELECT body_sha256 FROM cases WHERE accession = ?",
                      (accession,)).fetchone()
    if not row:
        con.close()
        return accession, []
    blob = con.execute("SELECT compressed_body FROM body_blobs "
                       "WHERE body_sha256 = ?", (row[0],)).fetchone()
    con.close()
    if not blob:
        return accession, []
    raw = zstandard.ZstdDecompressor().decompress(
        blob[0], max_output_size=256 * 1024 * 1024)
    toks = TOKEN_RE.findall(html_to_text(raw).lower())
    cache = {}
    fired = [lid for lid, parsed in zip(_LEAF_IDS, _LEAF_PARSED)
             if mine_pre2001.leaf_fires(toks, parsed, cache)]
    return accession, fired


def leaf_firing_sets(units, db_path, leaves_py, workers=8):
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_leaves", leaves_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ids = [row[0] for row in mod.L]
    parsed = [mine_pre2001.leaf_operands(row[3]) for row in mod.L]
    if INTERNED:
        def _tr_op(op):
            kind, val = op
            if kind == "phrase":
                return ("phrase", km.encode_tokens(val))
            return ("terms", {km.encode_token(t) for t in val})

        def _tr(parsed_op):
            if parsed_op[0] == "simple":
                return ("simple", _tr_op(parsed_op[1]))
            return ("near", _tr_op(parsed_op[1]), parsed_op[2],
                    _tr_op(parsed_op[3]))

        parsed = [_tr(p) for p in parsed]
    global _TOKS
    _TOKS = {u["accession"]: u["toks"] for u in units if "toks" in u}
    accessions = sorted({u["accession"] for u in units})
    with Pool(workers, initializer=_init_leaf_globals,
              initargs=(ids, parsed, db_path)) as pool:
        results = dict(pool.map(_leaf_worker, accessions))
    return results


def apriori(transactions, min_sup, max_size=3):
    """Frequent itemsets to size 3 with support counts."""
    item_counts = Counter()
    for t in transactions:
        for it in t:
            item_counts[it] += 1
    freq = {frozenset([it]): c for it, c in item_counts.items() if c >= min_sup}
    all_freq = dict(freq)
    size = 2
    while size <= max_size and freq:
        prev = list(freq)
        cand = set()
        for a, b in itertools.combinations(prev, 2):
            u = a | b
            if len(u) == size:
                cand.add(u)
        nxt = {}
        for c in cand:
            n = sum(1 for t in transactions if c <= t)
            if n >= min_sup:
                nxt[c] = n
        all_freq.update(nxt)
        freq = nxt
        size += 1
    return all_freq


def leg_combinations(basis_name, basis, firing_by_accession):
    from sklearn.tree import DecisionTreeClassifier

    units, target = basis["units"], basis["target"]
    der, pri = split_basis(units, target)
    unit_fires = [set(firing_by_accession.get(u["accession"], [])) for u in units]
    y = np.array([1 if u["state"] == target else 0 for u in units])
    out = {"basis": basis_name}

    # association rules: itemset (size>=2) -> target, on derivation half
    der_trans = [unit_fires[i] for i in der]
    min_sup = max(3, int(0.10 * len(der)))
    freq = apriori(der_trans, min_sup)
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
        flags = {i: itemset <= unit_fires[i] for i in pri}
        price = price_firings(flags, units, pri, target)
        rules.append({"leaves": sorted(itemset), "derivation_support": sup,
                      "derivation_confidence": round(conf, 3),
                      "lift": round(conf / base_rate, 2) if base_rate else None,
                      "price": price, "survives": survives(price)})
    # Determinism cure: the sort carries the itemset as final
    # tiebreak — tied (confidence, support) rules previously kept
    # apriori's hash-dependent enumeration order, so the top-15 cut
    # differed run to run.
    rules.sort(key=lambda r: (-r["derivation_confidence"],
                              -r["derivation_support"], r["leaves"]))
    out["assoc_rules"] = rules[:15]

    # decision tree over firing features
    leaf_ids = sorted({lid for s in unit_fires for lid in s})
    lidx = {lid: j for j, lid in enumerate(leaf_ids)}
    F = np.zeros((len(units), len(leaf_ids)), dtype=np.int8)
    for i, s in enumerate(unit_fires):
        for lid in s:
            F[i, lidx[lid]] = 1
    tree = DecisionTreeClassifier(max_depth=4, min_samples_leaf=3,
                                  random_state=SEED)
    tree.fit(F[der], y[der])
    paths = []

    def walk(node, conds):
        left, right = tree.tree_.children_left[node], tree.tree_.children_right[node]
        if left == -1:
            vals = tree.tree_.value[node][0]
            n_node = int(tree.tree_.n_node_samples[node])
            purity = float(vals[1] / vals.sum()) if vals.sum() else 0.0
            if purity >= 0.80 and n_node >= 3 and conds:
                flags = {}
                for i in pri:
                    ok = all((leaf_ids[f] in unit_fires[i]) == want
                             for f, want in conds)
                    flags[i] = ok
                price = price_firings(flags, units, pri, target)
                paths.append({
                    "conditions": [{"leaf": leaf_ids[f], "fires": bool(want)}
                                   for f, want in conds],
                    "derivation_support": n_node,
                    "derivation_purity": round(purity, 3),
                    "price": price, "survives": survives(price)})
            return
        feat = tree.tree_.feature[node]
        walk(left, conds + [(feat, False)])
        walk(right, conds + [(feat, True)])

    walk(0, [])
    paths.sort(key=lambda p: (-p["derivation_purity"],
                              -p["derivation_support"],
                              [(c["leaf"], c["fires"])
                               for c in p["conditions"]]))
    out["tree_paths"] = paths[:15]
    return out


# ---------------------------------------------------------------------------
# Leg 3 — PMI collocations by distance band
# ---------------------------------------------------------------------------

BANDS = [5, 10, 20, 40, 80]


def pair_min_distances(windows, vocab_set):
    """Min within-window distance per co-occurring vocab pair."""
    out = {}
    for win in windows:
        pos = defaultdict(list)
        for i, t in enumerate(win):
            if t in vocab_set:
                pos[t].append(i)
        for a, b in itertools.combinations(sorted(pos), 2):
            pa, pb = pos[a], pos[b]
            best = None
            for x in pa:
                j = bisect.bisect_left(pb, x)
                for jj in (j - 1, j):
                    if 0 <= jj < len(pb):
                        d = abs(pb[jj] - x)
                        if best is None or d < best:
                            best = d
            if best is not None and ((a, b) not in out or best < out[(a, b)]):
                out[(a, b)] = best
    return out


def leg_pmi(basis_name, basis, dist_sink=None):
    units, target = basis["units"], basis["target"]
    der, pri = split_basis(units, target)
    # vocab: top content unigrams by span document frequency (derivation)
    if INTERNED:
        keep = {j for j, tok in enumerate(km.ID_TOKENS)
                if tok not in STOPWORDS and len(tok) > 2}
        keep_tok = keep.__contains__
    else:
        def keep_tok(t):
            return t not in STOPWORDS and len(t) > 2
    df = Counter()
    for i in der:
        seen = set()
        for win in units[i]["windows"]:
            if INTERNED:
                # The vocab cut (most_common ties at rank 600) breaks
                # by df insertion order, which follows the per-unit
                # seen-set's iteration order — string-set order in
                # the string path, value order for int sets. Building
                # the seen set over decoded strings, in window order,
                # reproduces the string path's insertion sequence
                # exactly, so the cut selects the same vocab; the
                # pair stages below run on ids via vset.
                seen.update(km.ID_TOKENS[t] for t in win if keep_tok(t))
            else:
                seen.update(t for t in win if keep_tok(t))
        for t in seen:
            df[t] += 1
    vocab = [t for t, _ in df.most_common(600)]
    vset = ({km.encode_token(t) for t in vocab} if INTERNED
            else set(vocab))
    der_pairs = defaultdict(Counter)   # pair -> band -> unit count
    der_presence = Counter()
    for i in der:
        for t in {t for win in units[i]["windows"] for t in win} & vset:
            der_presence[t] += 1
        for pair, d in pair_min_distances(units[i]["windows"], vset).items():
            for band in BANDS:
                if d <= band:
                    der_pairs[pair][band] += 1
                    break
    n_der = len(der)
    # Round-2 cure (exact): pricing-half pair distances are computed
    # once per unit over the full vocab instead of once per candidate
    # pair over a two-word vocab — the per-pair minima are the same
    # numbers (pair_min_distances aggregates the same per-window
    # minima for any superset vocab), at one scan per unit.
    pri_dists = {i: pair_min_distances(units[i]["windows"], vset)
                 for i in pri}
    cands = []
    max_co, max_pmi = 0, None
    for (a, b), band_counts in der_pairs.items():
        total = sum(band_counts.values())
        max_co = max(max_co, total)
        if total < 3:
            continue
        pa = der_presence[a] / n_der
        pb = der_presence[b] / n_der
        best_band, best_pmi = None, -1e9
        cum = 0
        for band in BANDS:
            cum += band_counts.get(band, 0)
            if cum == 0:
                continue
            pmi = math.log((cum / n_der) / (pa * pb))
            if pmi > best_pmi:
                best_pmi, best_band = pmi, band
        if best_band is None:
            continue
        max_pmi = best_pmi if max_pmi is None else max(max_pmi, best_pmi)
        flags = {}
        for i in pri:
            d = pri_dists[i].get((a, b))
            flags[i] = d is not None and d <= best_band
            if dist_sink is not None:
                # Hoist R4: raw pricing-half distances, side channel
                # (the return value — and its JSON — is unchanged);
                # the pipeline's window sweep reuses them.
                skey = (f"{km.decode_token(a)}|{km.decode_token(b)}"
                        if INTERNED else f"{a}|{b}")
                dist_sink.setdefault(skey, {})[i] = d
        price = price_firings(flags, units, pri, target)
        pair_out = ([km.decode_token(a), km.decode_token(b)]
                    if INTERNED else [a, b])
        cands.append({"pair": pair_out, "width": best_band,
                      "pmi": round(best_pmi, 3), "derivation_units": total,
                      "gate_pass": bool(best_pmi >= 1.0 and total >= 5),
                      "price": price, "survives": survives(price)})
    # Emission is unconditional (top pairs by PMI then support, priced);
    # the pass-2 run of record gated emission at PMI >= 1.0 with >= 5
    # co-occurring units and emitted zero on every basis — the gate is
    # kept as a flag, not a filter, and the window sweep prices widths
    # independently of it.
    cands.sort(key=lambda c: (-c["pmi"], -c["derivation_units"],
                              c["pair"]))
    out = {"basis": basis_name, "candidates": cands[:15],
           "pairs_considered": len(der_pairs),
           "max_cooccurrence_units": max_co,
           "max_pmi": round(max_pmi, 3) if max_pmi is not None else None}
    return out


# ---------------------------------------------------------------------------
# Pass-1 candidate pricing
# ---------------------------------------------------------------------------

def price_pass1(bases):
    out = []
    for phrase, home, kind in PASS1_CANDIDATES:
        toks = tuple(phrase.split())
        entry = {"phrase": phrase, "emitted_from": home, "kind": kind,
                 "note": "derived on the full basis in pass 1; priced "
                         "here on the pass-2 pricing half",
                 "prices": {}}
        for bname, basis in bases.items():
            if bname != home and bname[2:] != home[2:]:
                continue
            units, target = basis["units"], basis["target"]
            _, pri = split_basis(units, target)
            flags = {i: phrase_fires(units[i], toks) for i in pri}
            entry["prices"][bname] = price_firings(flags, units, pri, target)
        out.append(entry)
    return out


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", default="")
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    battery = load_battery_phrases(args.leaves_py)
    units, cache = load_units(args.knowns, args.db_pre)
    bases = make_bases(units)
    result = {"bases": {}, "form": "pass 2 gold legs; shared pricing per "
                                   "mining/extraction-bakeoff-plan.md"}
    for name, basis in bases.items():
        result["bases"][name] = {
            "units": len(basis["units"]), "target": basis["target"],
            "target_units": sum(1 for u in basis["units"]
                                if u["state"] == basis["target"])}

    walls = {}

    t0 = time.time()
    ranking = {}
    for name, basis in bases.items():
        ranking[name] = leg_ranking(name, basis, battery)
    walls["necessity_ranking"] = round(time.time() - t0, 1)
    result["ranking"] = ranking

    t0 = time.time()
    firing = leaf_firing_sets(units, args.db_pre, args.leaves_py)
    combos = {}
    for name, basis in bases.items():
        combos[name] = leg_combinations(name, basis, firing)
    walls["combination_discovery"] = round(time.time() - t0, 1)
    result["combinations"] = combos

    t0 = time.time()
    pmi = {}
    for name, basis in bases.items():
        pmi[name] = leg_pmi(name, basis)
    walls["pmi_windows"] = round(time.time() - t0, 1)
    result["pmi"] = pmi

    t0 = time.time()
    result["pass1_candidate_prices"] = price_pass1(bases)
    walls["pass1_pricing"] = round(time.time() - t0, 1)
    result["walls_s"] = walls

    Path(args.out_json).write_text(json.dumps(result, indent=1))
    # compact stdout summary for the run record
    def count_surv(cands):
        return (len(cands), sum(1 for c in cands if c.get("survives")))
    for name in bases:
        for m, mres in ranking[name]["methods"].items():
            e, s = count_surv(mres["candidates"])
            print(f"rank {name} {m}: emitted {e} surviving {s}")
        e, s = count_surv(combos[name]["assoc_rules"])
        print(f"assoc {name}: emitted {e} surviving {s}")
        e, s = count_surv(combos[name]["tree_paths"])
        print(f"tree {name}: emitted {e} surviving {s}")
        e, s = count_surv(pmi[name]["candidates"])
        print(f"pmi {name}: emitted {e} surviving {s}")
    print("walls", walls)
    print("DONE")


if __name__ == "__main__":
    main()
