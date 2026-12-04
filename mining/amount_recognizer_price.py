#!/usr/bin/env python3
"""Amount recognizer price — over the held pre-2001 bodies.

The owner rule prices the recognizer, not assumes it: per body,
which surface forms fire, what numeric tokens remain literal
after tokenize_normalized (classified: out-of-window years by
design vs anything else, a miss), and the word-form miss
estimate — scale words (million/billion/...) whose local context
carries no normalized amount token, i.e. amounts stated in words
or vague quantities the digit recognizer cannot claim
('several million', 'hundreds of millions').

    amount_recognizer_price.py --knowns K --db-pre DB --out-json O

Requires: zstandard. Venue only.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import bakeoff_pass2 as bp  # noqa: E402
import kmeans_extract as km  # noqa: E402

_FORM_RES = [
    ("parens", re.compile(r"^\(\s*\$?\s*\d", re.IGNORECASE)),
    ("currency", re.compile(r"\$", re.IGNORECASE)),
    ("scale_digit", re.compile(r"\d.*(?:thousand|million|billion|trillion)$",
                               re.IGNORECASE)),
    ("scale_word", re.compile(r"^(?:" + km._WORD_NUM + r")\s",
                              re.IGNORECASE)),
]
_SCALE_WORD_RE = re.compile(r"\b(?:thousand|million|billion|trillion)\b",
                            re.IGNORECASE)


def form_of(span: str) -> str:
    for name, rx in _FORM_RES:
        if rx.search(span):
            return name
    return "other"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    rows = {}
    for r in csv.DictReader(open(args.knowns)):
        if int(r["fiscal_year"]) <= 2000:
            rows[r["accession"]] = int(r["fiscal_year"])
    cache = {}
    forms = Counter()
    zero_forms = 0
    residual = Counter()
    residual_examples = {}
    scale_contexts = 0
    scale_unclaimed = 0
    toks_total = 0
    amt_toks = 0
    zero_toks = 0
    bodies = 0
    for acc, fy in rows.items():
        text = bp.body_text(args.db_pre, acc, cache)
        if text is None:
            continue
        bodies += 1
        for m in km.AMOUNT_RE.finditer(text):
            forms[form_of(m.group(0))] += 1
        zero_forms += len(km.ZERO_AMOUNT_RE.findall(text))
        toks = km.tokenize_normalized(text, fy)
        toks_total += len(toks)
        for t in toks:
            if t == km.AMOUNT_TOKEN:
                amt_toks += 1
            elif t == "0":
                zero_toks += 1
            elif t[0].isdigit():
                residual[t] += 1
                residual_examples.setdefault(t, acc)
        # word-form miss estimate: scale words in the amount-
        # substituted text NOT adjacent to an amount token
        subbed = km.AMOUNT_RE.sub(" amt0000 ", text)
        subbed = km.ZERO_AMOUNT_RE.sub(" 0 ", subbed)
        low = subbed.lower()
        for m in _SCALE_WORD_RE.finditer(low):
            scale_contexts += 1
            before = low[max(0, m.start() - 12):m.start()]
            if "amt0000" not in before and not before.rstrip().endswith("0"):
                scale_unclaimed += 1
    out = {
        "bodies": bodies,
        "amount_spans_by_form": dict(forms),
        "zero_amount_spans": zero_forms,
        "tokens_total": toks_total,
        "amt0000_tokens": amt_toks,
        "zero_tokens": zero_toks,
        "residual_numeric_tokens": {
            "distinct": len(residual),
            "total": sum(residual.values()),
            "top": residual.most_common(25),
            "examples": {t: residual_examples[t]
                         for t, _ in residual.most_common(10)},
        },
        "scale_word_contexts": scale_contexts,
        "scale_word_unclaimed": scale_unclaimed,
        "wall_s": round(time.time() - t0, 1),
    }
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("amount price done:", json.dumps(
        {k: out[k] for k in ("bodies", "amount_spans_by_form",
                             "zero_amount_spans", "amt0000_tokens",
                             "zero_tokens", "scale_word_contexts",
                             "scale_word_unclaimed")}))
    print("residual:", out["residual_numeric_tokens"]["distinct"],
          "distinct,", out["residual_numeric_tokens"]["total"], "total")


if __name__ == "__main__":
    main()
