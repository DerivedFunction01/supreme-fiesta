#!/usr/bin/env python3
"""Boilerplate downgrade ablation — the cheap sub (lane 03).

Commission (coordinator, 2026-11-29): no prior experiment ablates
WITHIN spans. Substrate: span-level gold built at this seat from
held pre-2001 bodies — per (accession, class), the span set is
every sentence carrying a firing occurrence of the class's
battery leaves, plus one sentence either side; the label is the
filing-class gold state. Sentence-level firing is computed with
the battery's own operand forms over the sentence's tokens
(NEAR priced within the sentence; cross-sentence NEAR firings
do not seed spans — named, the ±1 context carries part of that
mass).

Treatment ladder per unit:
  (a) full span set as decided (literal text);
  (b) CORE boilerplate removed — sentences matching lane 09's
      priced std + policy families (pricing/boil_pass1.py FORMS,
      imported, filtered by family) are removed, EXCEPT a
      sentence carrying a firing occurrence is never removed;
  (b-pslra) the PSLRA candidate (pricing/boil_pass2.py
      cand_pslra — a declined pass-2 candidate, unpriced
      context at lane 09's seat) removed under the same
      protection, as its OWN rung, never folded into (b);
  (c) phrase-series-only over NORMALIZED tokens: for each
      firing leaf occurrence, the series' tokens ± 2, joined —
      the minimal input.

Cheap sub: complement NB and L1 logistic over tfidf (1–2 g)
fit on rung (a) over the derivation half (CIK-grouped split,
the item-4 lesson), evaluated across rungs on the pricing
half: per class basis (ACTIVE_YE vs rest), decision-flip rate
against rung (a) and P/R per rung. Representation is named,
never silent: rungs (a)/(b)/(b-pslra) are literal text; rung
(c) is the normalized series space — a flip delta across that
boundary is partly a representation delta, and the account
says so wherever it compares them.

The confirmatory rung (a bounded decision-model batch over the
ablated spans) is lane 13's fire on these numbers; nothing here
touches a recorded decision, a span of record, or a stage
contract. The FEATURE reading (lane 09's boil.* deposits) is
untouched — the rungs remove input mass only.

    ablation_sub.py --knowns K --db-pre DB --leaves-py L
                    --boil-py B1 --boil2-py B2 --out-json O

Requires: zstandard, numpy, scikit-learn, scipy. Venue only.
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

import bakeoff_pass2 as bp  # noqa: E402
import kmeans_extract as km  # noqa: E402
import mine_pre2001 as mp  # noqa: E402

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")
WORD_RE = re.compile(r"[a-z0-9]+")


def core_matchers(export_path):
    """The ablation's definitions of record: lane 09's
    boil-families-export.json (derived from the priced modules,
    not transcribed). Core = forms marked core_rung_b (std +
    policy families, 8 forms — seven regex plus boil_std_near,
    a token_near form the FORMS registry does not carry);
    PSLRA from separate_rungs with its declined-candidate
    status. Returns (match_fns, pslra_fn): each takes a sentence
    string and returns bool."""
    d = json.load(open(export_path))

    def regex_fn(pat, flags):
        rx = re.compile(pat, re.I if "i" in flags else 0)
        return lambda s: bool(rx.search(s))

    def near_fn(oa, ob, width, flags):
        ra = re.compile(oa, re.I if "i" in flags else 0)
        rb = re.compile(ob, re.I if "i" in flags else 0)

        def fn(s):
            toks = WORD_RE.findall(s.lower())
            pa = [i for i, t in enumerate(toks) if ra.search(t)]
            pb = [i for i, t in enumerate(toks) if rb.search(t)]
            return any(abs(i - j) - 1 < width
                       for i in pa for j in pb)
        return fn

    core = []
    for f in d["forms"]:
        if f.get("ablation") != "core_rung_b":
            continue
        if f["kind"] == "regex":
            core.append(regex_fn(f["pattern"], f.get("flags", "")))
        elif f["kind"] == "token_near":
            core.append(near_fn(f["operand_a"], f["operand_b"],
                                int(f["width_tokens"]),
                                f.get("flags", "")))
    pslra = None
    for f in d["separate_rungs"]:
        if f["form"] == "cand_pslra":
            pslra = regex_fn(f["pattern"], f.get("flags", ""))
    return core, pslra


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sentence_fires(sent_toks, operands):
    """Leaf ids (of one class) firing inside one sentence."""
    fired = set()
    joined = " " + " ".join(sent_toks) + " "
    for lid, (kind, val) in operands:
        if kind == "phrase":
            if " " + " ".join(val) + " " in joined:
                fired.add(lid)
        elif kind == "terms":
            if all(t in sent_toks for t in val):
                fired.add(lid)
        elif kind == "near":
            a, b, w = val
            pa = [i for i, t in enumerate(sent_toks) if t in a]
            pb = [i for i, t in enumerate(sent_toks) if t in b]
            if any(abs(i - j) - 1 < w for i in pa for j in pb):
                fired.add(lid)
    return fired


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--boil-export", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    core_fns, pslra_fn = core_matchers(args.boil_export)
    leaves_mod = load_module(args.leaves_py, "build_leaves")
    operands_by_class = defaultdict(list)
    for row in leaves_mod.L:
        lid = row[0]
        cls = lid.split(".")[0]
        if cls in ("cp", "cr", "eq", "fx", "ir"):
            operands_by_class[cls].append(
                (lid, mp.leaf_operands(row[3])))

    units, _ = bp.load_units(args.knowns, args.db_pre,
                             keep_toks=True, intern=False)
    cache = {}
    # Per (unit, class): span sentences with firing marks.
    spans = {}  # (unit_idx, cls) -> dict(sentences, firing, label...)
    for ui, u in enumerate(units):
        # load_units emits one unit per register row (accession x
        # class): the unit's class and state are the span's.
        text = bp.body_text(args.db_pre, u["accession"], cache)
        if text is None:
            continue
        cls = u["class"]
        sents = [s.strip() for s in SENT_SPLIT.split(text)
                 if 15 <= len(s.strip()) <= 4000]
        sent_toks = [km.tokenize(s) for s in sents]
        firing = set()
        for si, toks in enumerate(sent_toks):
            if sentence_fires(toks, operands_by_class[cls]):
                firing.add(si)
        if not firing:
            continue
        keep = set()
        for si in firing:
            keep.update((si - 1, si, si + 1))
        keep = sorted(s for s in keep if 0 <= s < len(sents))
        spans[(ui, cls)] = {
            "sentences": [sents[s] for s in keep],
            "firing_local": {keep.index(s) for s in firing},
            "label": 1 if u["state"] == "ACTIVE_YE" else 0,
            "cik": u["cik"], "accession": u["accession"],
            "cls": cls,
        }
    print("spans built:", len(spans), "unit-class pairs", flush=True)

    def rung_text(sp, rung):
        sents = sp["sentences"]
        if rung == "a":
            return " ".join(sents)
        if rung in ("b", "b-pslra"):
            fns = core_fns if rung == "b" else [pslra_fn]
            kept = [s for li, s in enumerate(sents)
                    if li in sp["firing_local"]
                    or not any(fn(s) for fn in fns if fn)]
            return " ".join(kept)
        raise ValueError(rung)

    def rung_c_text(sp, fy):
        """Phrase-series-only over NORMALIZED tokens: firings
        re-derived on the sentence's normalized token stream
        (battery operands are letter forms, untouched by the
        year/amount mapping; NEAR widths shift only where an
        amount collapsed — named in the account), each firing's
        series taken with a ±2 token window, windows merged."""
        out = []
        ops = operands_by_class[sp["cls"]]
        for li, s in enumerate(sp["sentences"]):
            if li not in sp["firing_local"]:
                continue
            ntoks = km.tokenize_normalized(s, fy)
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
                                lo, hi = min(i, j), max(i, j)
                                keep.update(range(lo - 2, hi + 3))
            out.extend(t for i, t in enumerate(ntoks) if i in keep)
        return " ".join(out)

    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import ComplementNB

    results = {}
    by_cls = defaultdict(list)
    for (ui, cls), sp in spans.items():
        by_cls[cls].append((ui, sp))
    for cls, items in sorted(by_cls.items()):
        if len(items) < 12:
            results[cls] = {"n": len(items), "note": "below sub floor"}
            continue
        ciks = sorted({sp["cik"] for _, sp in items})
        half = len(ciks) // 2
        der_ciks = set(ciks[:half])
        der = [(ui, sp) for ui, sp in items if sp["cik"] in der_ciks]
        pri = [(ui, sp) for ui, sp in items if sp["cik"] not in der_ciks]
        if not der or not pri:
            results[cls] = {"n": len(items), "note": "split degenerate"}
            continue
        fy_of = {ui: units[ui]["fy"] for ui, _ in items}
        texts = {}
        for rung in ("a", "b", "b-pslra"):
            texts[rung] = {ui: rung_text(sp, rung) for ui, sp in items}
        texts["c"] = {ui: rung_c_text(sp, fy_of[ui])
                      for ui, sp in items}
        vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2,
                              sublinear_tf=True)
        X_der = vec.fit_transform([texts["a"][ui] for ui, _ in der])
        y_der = [sp["label"] for _, sp in der]
        if len(set(y_der)) < 2:
            results[cls] = {"n": len(items), "note": "one-sided der"}
            continue
        models = {}
        for name, mdl in (("cnb", ComplementNB()),
                          ("logit", LogisticRegression(
                              penalty="l1", solver="liblinear",
                              C=1.0, max_iter=500))):
            mdl.fit(X_der, y_der)
            models[name] = mdl
        cls_res = {"n": len(items), "der": len(der), "pri": len(pri),
                   "models": {}}
        for name, mdl in models.items():
            base_pred = {}
            mres = {}
            for rung in ("a", "b", "b-pslra", "c"):
                X = vec.transform([texts[rung][ui] for ui, _ in pri])
                pred = mdl.predict(X)
                if rung == "a":
                    base_pred = {ui: int(p)
                                 for (ui, _), p in zip(pri, pred)}
                tp = sum(1 for (ui, sp), p in zip(pri, pred)
                         if p == 1 and sp["label"] == 1)
                fp = sum(1 for (ui, sp), p in zip(pri, pred)
                         if p == 1 and sp["label"] == 0)
                fn = sum(1 for (ui, sp), p in zip(pri, pred)
                         if p == 0 and sp["label"] == 1)
                flips = sum(1 for (ui, _), p in zip(pri, pred)
                            if int(p) != base_pred[ui])
                mres[rung] = {
                    "precision": round(tp / (tp + fp), 3)
                    if tp + fp else None,
                    "recall": round(tp / (tp + fn), 3)
                    if tp + fn else None,
                    "flips_vs_a": flips, "n_pri": len(pri)}
            cls_res["models"][name] = mres
        results[cls] = cls_res
        print("class done:", cls, flush=True)

    out = {"form": "boilerplate downgrade ablation, cheap sub: "
                   "span-level gold from held pre-2001 bodies, "
                   "rungs (a) full / (b) std+policy core removed "
                   "(firing sentences protected) / (b-pslra) the "
                   "declined PSLRA candidate as its own rung / "
                   "(c) phrase-series-only over normalized "
                   "tokens; CNB + L1 logit fit on (a), CIK-"
                   "grouped split, flips and P/R per rung; "
                   "representation named per rung",
           "classes": results, "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("ablation sub done, wall", out["wall_s"])


if __name__ == "__main__":
    main()
