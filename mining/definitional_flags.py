#!/usr/bin/env python3
"""Definitional-frame flags over both fixture stores (lane 03).

Runs acct-cik's DEFINITION_INDICATORS (database_filter/defs/
refer.py, build_definition_regex) UNMODIFIED over every held
body in both fixture stores, and emits, per (accession, class):

  flags.jsonl — n_instrument_sentences, n_definitional_sentences,
                definitional_share (null at zero), definition_only
  spans.jsonl — one row per instrument sentence: accession, class,
                sent_start/sent_end (character offsets into the
                store body_text), is_definitional, instrument_term

Classes and instrument terms: the battery anchor sets,
long_phrase_miner.class_anchor_tokens(harvest/build_leaves.py) —
the same anchor source as the slidex passes. A sentence is an
instrument sentence for a class iff its token stream (mine_full
TOKEN_RE over the lowercased sentence) carries an anchor token.

Body text is kmeans_extract.body_text — the one cleaning path
(mine_full.html_to_text over the decompressed blob: UTF-8 decode
errors=replace, HTML tag strip with entity decode, whitespace
collapsed to single spaces). Offsets index that string.

Sentence splitting is this run's stated basis: split at
[.!?] (+ closing quotes/brackets) followed by whitespace and a
capital/digit/quote start, or at end of text. Decimals are
protected (no whitespace inside 1.5); abbreviation splits
(U.S. GAAP) are the known coarseness, stated in the account.

The detector is imported, never copied or edited: --defs-root
points at the acct-cik database_filter directory; refer.py's
sha256 is recorded in the summary.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import kmeans_extract as km  # noqa: E402
import mine_full  # noqa: E402
from long_phrase_miner import class_anchor_tokens  # noqa: E402

CLASSES = ["ir", "fx", "cp", "cr", "eq"]

# Sentence separator: terminal punctuation (+ closers) + whitespace
# + a capital/digit/opening-quote start. Offsets derived from the
# separator matches so spans index the body_text string exactly.
SEP_RE = re.compile(r"[.!?]+[\"'”’)\]]*\s+(?=[A-Z0-9\"'“‘\(])")


def sentences(text: str):
    """Yield (start, end, sentence_text) spans over body text."""
    start = 0
    for m in SEP_RE.finditer(text):
        end = m.start()
        # extend end over the terminal punctuation + closers
        e = m.start()
        while e < len(text) and text[e] in ".!?\"'”’)]":
            e += 1
        seg = text[start:e]
        if seg.strip():
            off = len(seg) - len(seg.lstrip())
            yield start + off, e, seg.strip()
        start = m.end()
    seg = text[start:]
    if seg.strip():
        off = len(seg) - len(seg.lstrip())
        yield start + off, len(text), seg.strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pre", required=True)
    ap.add_argument("--post", required=True)
    ap.add_argument("--leaves", required=True)
    ap.add_argument("--defs-root", required=True,
                    help="acct-cik database_filter directory")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    sys.path.insert(0, args.defs_root)
    from defs.refer import DEFINITION_INDICATORS  # noqa: E402

    refer_path = Path(args.defs_root) / "defs" / "refer.py"
    refer_sha = hashlib.sha256(refer_path.read_bytes()).hexdigest()

    anchors = class_anchor_tokens(args.leaves)
    anchors = {c: sorted(anchors[c]) for c in CLASSES}
    anchor_sets = {c: set(v) for c, v in anchors.items()}

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    summary = {
        "detector": "acct-cik database_filter/defs/refer.py "
                    "build_definition_regex (DEFINITION_INDICATORS), "
                    "unmodified",
        "refer_py_sha256": refer_sha,
        "anchors": anchors,
        "stores": {},
    }
    with open(out / "flags.jsonl", "w") as ff, \
            open(out / "spans.jsonl", "w") as fs:
        for label, db_path in (("pre2001", args.pre),
                               ("post2001", args.post)):
            con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
            accs = [r[0] for r in con.execute(
                "SELECT accession FROM cases ORDER BY accession")]
            con.close()
            db_sha = hashlib.sha256(Path(db_path).read_bytes()).hexdigest()
            n_def_only = {c: 0 for c in CLASSES}
            n_inst = {c: 0 for c in CLASSES}
            cache: dict = {}
            for acc in accs:
                text = km.body_text(db_path, acc, cache)
                if text is None:
                    text = ""
                per = {c: [0, 0] for c in CLASSES}  # [inst, def]
                for s0, s1, sent in sentences(text):
                    toks = mine_full.TOKEN_RE.findall(sent.lower())
                    if not toks:
                        continue
                    tokset = set(toks)
                    hit_classes = [c for c in CLASSES
                                   if tokset & anchor_sets[c]]
                    if not hit_classes:
                        continue
                    is_def = bool(DEFINITION_INDICATORS.search(sent))
                    for c in hit_classes:
                        term = next(t for t in toks
                                    if t in anchor_sets[c])
                        per[c][0] += 1
                        if is_def:
                            per[c][1] += 1
                        fs.write(json.dumps({
                            "store": label, "accession": acc,
                            "risk_class": c, "sent_start": s0,
                            "sent_end": s1, "is_definitional": is_def,
                            "instrument_term": term}) + "\n")
                for c in CLASSES:
                    ni, nd = per[c]
                    n_inst[c] += ni
                    def_only = ni > 0 and nd == ni
                    if def_only:
                        n_def_only[c] += 1
                    ff.write(json.dumps({
                        "store": label, "accession": acc,
                        "risk_class": c,
                        "n_instrument_sentences": ni,
                        "n_definitional_sentences": nd,
                        "definitional_share":
                            (nd / ni) if ni else None,
                        "definition_only": def_only}) + "\n")
            summary["stores"][label] = {
                "db_sha256": db_sha, "accessions": len(accs),
                "instrument_sentences": n_inst,
                "definition_only_accessions": n_def_only}
    summary["wall_s"] = round(time.time() - t0, 1)
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
