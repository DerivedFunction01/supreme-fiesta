#!/usr/bin/env python3
"""Boilerplate downgrade ablation — Batch 1 half (lane 03).

Substrate: the 18,511 decided spans of Batch 1, assembled from
lane 13's payload cache (span text extracted from each d1.2
payload's state, after its EXCERPT marker) joined on span_key
to the recorded decisions in results-d12.jsonl. The label is
the recorded decision: present_use (1) vs every other decision
type (0) — the sub measures how much input the recorded
decision needs, by fitting the cheap instruments to reproduce
the decisions from rung (a) and pricing the reproduction's
degradation across rungs.

Ladder (per commission): (a) the span as decided, literal;
(b) core boilerplate sentences removed (lane 09's std + policy
families from boil_pass1.FORMS), a sentence carrying a firing
occurrence of the span's class never removed — firing computed
sentence-level with the battery's own operand forms; (b-pslra)
the declined cand_pslra candidate removed under the same
protection, its own rung; (c) phrase-series-only over
normalized tokens (series ± 2, firings re-derived on the
normalized stream). Representation named per rung: (a)/(b)/
(b-pslra) literal, (c) normalized.

Instruments: complement NB + L1 logistic over tfidf (1–2 g),
fit on rung (a), CIK-grouped derivation/pricing split, per
class: flip rate against rung (a) and P/R against the recorded
decisions per rung. The confirmatory rung is lane 13's fire;
nothing here changes a recorded decision or a stage contract.

    ablation_sub_batch1.py --spans S --leaves-py L
                           --boil-py B1 --boil2-py B2
                           --out-json O

Requires: numpy, scikit-learn, scipy. Venue only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import kmeans_extract as km  # noqa: E402
import mine_pre2001 as mp  # noqa: E402
from ablation_sub import sentence_fires  # noqa: E402

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spans", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--boil-py", required=True)
    ap.add_argument("--boil2-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    boil = load_module(args.boil_py, "boil_pass1")
    boil2 = load_module(args.boil2_py, "boil_pass2")
    core_pats = [pat for _, (fam, pat) in boil.FORMS.items()
                 if fam in ("std", "policy")]
    pslra_pat = boil2.CANDIDATES["cand_pslra"]
    leaves_mod = load_module(args.leaves_py, "build_leaves")
    operands_by_class = defaultdict(list)
    for row in leaves_mod.L:
        cls = row[0].split(".")[0]
        if cls in ("cp", "cr", "eq", "fx", "ir"):
            operands_by_class[cls].append(
                (row[0], mp.leaf_operands(row[3])))

    spans = [json.loads(ln) for ln in open(args.spans)]
    for sp in spans:
        sp["label"] = 1 if sp["decision"] == "present_use" else 0
        sents = [s.strip() for s in SENT_SPLIT.split(sp["text"])
                 if 15 <= len(s.strip()) <= 4000]
        sp["sentences"] = sents or [sp["text"]]
        ops = operands_by_class[sp["cls"]]
        sp["firing_local"] = {
            si for si, s in enumerate(sp["sentences"])
            if sentence_fires(km.tokenize(s), ops)}
    print("spans loaded:", len(spans), flush=True)

    def rung_text(sp, rung):
        if rung == "a":
            return sp["text"]
        if rung in ("b", "b-pslra"):
            pats = core_pats if rung == "b" else [pslra_pat]
            kept = [s for si, s in enumerate(sp["sentences"])
                    if si in sp["firing_local"]
                    or not any(p.search(s) for p in pats)]
            return " ".join(kept)
        raise ValueError(rung)

    def rung_c_text(sp):
        out = []
        ops = operands_by_class[sp["cls"]]
        for si, s in enumerate(sp["sentences"]):
            if si not in sp["firing_local"]:
                continue
            ntoks = km.tokenize_normalized(s, sp["fy"])
            keep = set()
            for lid, (kind, val) in ops:
                if kind == "phrase":
                    n = len(val)
                    for i in range(len(ntoks) - n + 1):
                        if tuple(ntoks[i:i + n]) == val:
                            keep.update(range(i - 2, i + n + 2))
                elif kind == "terms":
                    if all(t in ntoks for t in val):
                        for t in val:
                            i = ntoks.index(t)
                            keep.update(range(i - 2, i + 3))
                elif kind == "near":
                    a, b, w = val
                    pa = [i for i, t in enumerate(ntoks) if t in a]
                    pb = [i for i, t in enumerate(ntoks) if t in b]
                    for i in pa:
                        for j in pb:
                            if abs(i - j) - 1 < w:
                                keep.update(range(min(i, j) - 2,
                                                  max(i, j) + 3))
            out.extend(t for i, t in enumerate(ntoks) if i in keep)
        return " ".join(out)

    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import ComplementNB

    by_cls = defaultdict(list)
    for i, sp in enumerate(spans):
        by_cls[sp["cls"]].append(i)
    results = {}
    for cls, idxs in sorted(by_cls.items()):
        ciks = sorted({spans[i]["cik"] for i in idxs})
        der_ciks = set(ciks[:len(ciks) // 2])
        der = [i for i in idxs if spans[i]["cik"] in der_ciks]
        pri = [i for i in idxs if spans[i]["cik"] not in der_ciks]
        texts = {}
        for rung in ("a", "b", "b-pslra"):
            texts[rung] = {i: rung_text(spans[i], rung) for i in idxs}
        texts["c"] = {i: rung_c_text(spans[i]) for i in idxs}
        vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2,
                              sublinear_tf=True)
        X_der = vec.fit_transform([texts["a"][i] for i in der])
        y_der = [spans[i]["label"] for i in der]
        cls_res = {"n": len(idxs), "der": len(der), "pri": len(pri),
                   "positives_pri": sum(spans[i]["label"] for i in pri),
                   "models": {}}
        for name, mdl in (("cnb", ComplementNB()),
                          ("logit", LogisticRegression(
                              penalty="l1", solver="liblinear",
                              C=1.0, max_iter=500))):
            mdl.fit(X_der, y_der)
            base = {}
            mres = {}
            for rung in ("a", "b", "b-pslra", "c"):
                X = vec.transform([texts[rung][i] for i in pri])
                pred = mdl.predict(X)
                if rung == "a":
                    base = {i: int(p) for i, p in zip(pri, pred)}
                tp = sum(1 for i, p in zip(pri, pred)
                         if p == 1 and spans[i]["label"] == 1)
                fp = sum(1 for i, p in zip(pri, pred)
                         if p == 1 and spans[i]["label"] == 0)
                fn = sum(1 for i, p in zip(pri, pred)
                         if p == 0 and spans[i]["label"] == 1)
                mres[rung] = {
                    "precision": round(tp / (tp + fp), 3)
                    if tp + fp else None,
                    "recall": round(tp / (tp + fn), 3)
                    if tp + fn else None,
                    "flips_vs_a": sum(1 for i, p in zip(pri, pred)
                                      if int(p) != base[i]),
                    "n_pri": len(pri)}
            cls_res["models"][name] = mres
        results[cls] = cls_res
        print("class done:", cls, flush=True)

    out = {"form": "boilerplate downgrade ablation, Batch 1 half: "
                   "18,511 decided spans of record, labels the "
                   "recorded d1.2 decisions (present_use vs "
                   "rest), rungs (a)/(b)/(b-pslra)/(c) as the "
                   "pre-2001 sub; flips vs rung (a) and P/R vs "
                   "the recorded decisions per rung per class",
           "classes": results, "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("ablation batch1 done, wall", out["wall_s"])


if __name__ == "__main__":
    main()
