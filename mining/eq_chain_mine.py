#!/usr/bin/env python3
"""EQ chain mining (lane 03, EQ exploration part 0).

The (c)-leg mining form extended to chain shape: an eq
derivation unit is a CHAIN — an equity-instrument term
(first link) NEAR-linked to a derivative anchor (middle
link) NEAR-linked onward to an accounting-treatment
term (closing link) — not a single anchored phrase.
Over the eq decided cells whose bodies are held in the
named stores (tokenized in the normalized mining form,
kmeans_extract.tokenize_normalized, mining-scoped
only), a chain instance is a 40-token window (the
(c) NEAR window) containing at least one term from
each link set. Candidates are (instrument, anchor,
treatment) triples counted at document frequency per
side, ranked by the (c) leg's smoothed log-odds
separation with its support floors (support >= 8,
active >= 3), per era-cell and pooled. Figures are
body-basis only; adoption prices against gold at
lane 14 — nothing enters the battery from here.
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kmeans_extract as km  # noqa: E402

ERAS = ["pre2001", "fas133", "fas161", "offsetting", "asu"]
RESOLVED = ("ACTIVE_YE", "INACTIVE", "EXITED_YE")
WINDOW = 40

# Link vocabularies, in normalized-token form (lowercase,
# punctuation stripped by the tokenizer; multiword entries
# are token tuples matched as consecutive sequences).
INSTRUMENTS = [
    ("warrant",), ("warrants",),
    ("convertible", "notes"), ("convertible", "debt"),
    ("convertible", "preferred"), ("convertible", "note"),
    ("convertible",),
    ("capped", "call"), ("capped", "calls"),
    ("accelerated", "share", "repurchase"),
    ("asr",),
    ("forward", "sale"), ("equity", "forward"),
    ("own", "equity"), ("equity", "contracts"),
    ("equity", "linked"), ("share", "purchase", "contracts"),
]
ANCHORS = [
    ("asc", "815"), ("815",),
    ("derivative",), ("derivatives",),
    ("embedded",), ("bifurcate",), ("bifurcated",),
    ("bifurcation",), ("hedging",), ("hedge", "accounting"),
]
TREATMENTS = [
    ("fair", "value"),
    ("liability", "classification"),
    ("equity", "classification"),
    ("classified", "as", "a", "liability"),
    ("classified", "in", "equity"),
    ("classified", "as", "equity"),
    ("mark", "to", "market"),
    ("earnings",),
    ("remeasured",), ("remeasurement",),
    ("changes", "in", "fair", "value"),
]


def find_terms(toks, vocab):
    """Set of vocab indices present anywhere in toks."""
    present = set()
    tset = set(toks)
    singles = {v[0]: i for i, v in enumerate(vocab) if len(v) == 1}
    for t in tset:
        if t in singles:
            present.add(singles[t])
    for i, v in enumerate(vocab):
        if len(v) > 1:
            n = len(v)
            for j in range(len(toks) - n + 1):
                if tuple(toks[j:j + n]) == v:
                    present.add(i)
                    break
    return present


def chain_counts(units):
    """Document-frequency triple counts per side."""
    counts = {}
    for u in units:
        side = 0 if u["state"] == "ACTIVE_YE" else 1
        toks = u["toks"]
        triples = set()
        for w0 in range(0, max(1, len(toks) - WINDOW + 1), WINDOW):
            w = toks[w0:w0 + WINDOW]
            ins = find_terms(w, INSTRUMENTS)
            anc = find_terms(w, ANCHORS)
            trt = find_terms(w, TREATMENTS)
            for i in ins:
                for a_ in anc:
                    for t in trt:
                        triples.add((i, a_, t))
        for tr in triples:
            c = counts.setdefault(tr, [0, 0])
            c[side] += 1
    return counts


def emit(counts, n_a, n_i, cell_name):
    out = []
    for (i, a_, t), (ca, ci) in counts.items():
        if ca + ci < 8 or ca < 3:
            continue
        pa = (ca + 0.5) / (n_a + 1.0)
        pi = (ci + 0.5) / (n_i + 1.0)
        ins = " ".join(INSTRUMENTS[i])
        anc = " ".join(ANCHORS[a_])
        trt = " ".join(TREATMENTS[t])
        out.append({
            "chain": {"instrument": ins, "anchor": anc,
                      "treatment": trt},
            "efts_form": (f'"{ins}" NEAR/{WINDOW} "{anc}" '
                          f'NEAR/{WINDOW} "{trt}"'),
            "active": ca, "inactive": ci,
            "separation": round(math.log(pa / pi), 3),
            "source_cell": cell_name})
    out.sort(key=lambda r: (-r["separation"], -r["active"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--stores", required=True)
    ap.add_argument("--out-json", required=True)
    a = ap.parse_args()
    stores = [s.strip() for s in a.stores.split(",") if s.strip()]
    rows = [r for r in csv.DictReader(open(a.knowns))
            if r["risk_class"] == "eq" and r["state"] in RESOLVED]
    caches = {s: {} for s in stores}
    units = []
    no_body = 0
    for r in rows:
        text = None
        for s in stores:
            text = km.body_text(s, r["accession"], caches[s])
            if text is not None:
                break
        fy = int(r["fiscal_year"])
        toks = []
        if text is not None:
            toks = km.tokenize_normalized(text, fy)
        else:
            no_body += 1
        units.append({"state": r["state"], "era": km.era_of(fy),
                      "toks": toks, "no_body": text is None})
    results = []
    pooled_counts = {}
    pooled_na = pooled_ni = 0
    for era in ERAS:
        cell = [u for u in units if u["era"] == era
                and u["state"] in ("ACTIVE_YE", "INACTIVE")
                and not u["no_body"]]
        n_a = sum(1 for u in cell if u["state"] == "ACTIVE_YE")
        n_i = sum(1 for u in cell if u["state"] == "INACTIVE")
        cc = chain_counts(cell)
        for k, v in cc.items():
            pc = pooled_counts.setdefault(k, [0, 0])
            pc[0] += v[0]
            pc[1] += v[1]
        pooled_na += n_a
        pooled_ni += n_i
        cands = emit(cc, n_a, n_i, f"eq/{era}")
        results.append({"era": era, "held_active": n_a,
                        "held_inactive": n_i,
                        "candidates": cands[:60]})
        print(era, "held", n_a, n_i, "chains", len(cands),
              flush=True)
    pooled = emit(pooled_counts, pooled_na, pooled_ni, "eq/all")
    out = {"class": "eq",
           "assembly": {"knowns": Path(a.knowns).name,
                        "stores": [Path(s).name for s in stores],
                        "decided_cells_class": len(rows),
                        "no_body": no_body},
           "instrument": "eq_chain_mine.py — (c)-leg form "
                         "extended to chain shape over "
                         "kmeans_extract tokenize_normalized "
                         "(mining-scoped normalization only)",
           "bar": "body-basis separation only (smoothed "
                  "log-odds, support >= 8, active >= 3); "
                  "adoption prices against gold at lane 14",
           "window": WINDOW,
           "vocabularies": {
               "instruments": [" ".join(v) for v in INSTRUMENTS],
               "anchors": [" ".join(v) for v in ANCHORS],
               "treatments": [" ".join(v) for v in TREATMENTS]},
           "per_era": results,
           "pooled": pooled[:80]}
    Path(a.out_json).write_text(json.dumps(out, indent=1))
    print("pooled chains:", len(pooled), flush=True)


if __name__ == "__main__":
    main()
