#!/usr/bin/env python3
"""Prose corpus build — the body-side form (owner direction,
2026-11-29: 'We have the gold set, we need the prose.').

The corpus the normalized gap mining enumerates over: for every
gold accession whose body is held, the canonical cleaned text
(the store's processed form, one cleaning path) tokenized ONCE
under the year/amount normalization WITH the light inflection
layer (owner GO, 2026-11-29: tokenize_normalized at the filing's
own fiscal year as reference, then inflect_light per token),
indexed token-to-positions, persisted as one SQLite artifact:

  docs(accession, cik, fy, era, n_tokens)
  postings(token, accession, positions)  -- array('I') blob

The corpus index is the artifact of record, so it carries the
full vocabulary's postings; per-run mining indexes stay
vocabulary-filtered as the optimization form rules. Stored text
in the source stores is untouched; the corpus carries tokens
and positions only, never a second copy of prose, and no
decision instrument reads it — it is the ML route's substrate.

Coverage is the first output: per era, gold accessions, bodies
found per source store, tokens, vocabulary — the gap between
the gold set and the prose set stated on the artifact's face.

    prose_corpus.py --knowns K --db DB [--db DB ...]
                    --out-db O --out-json J

Requires: zstandard. Venue only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
import sys
import time
from array import array
from collections import Counter
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import bakeoff_pass2 as bp  # noqa: E402
import kmeans_extract as km  # noqa: E402

import sqlite3 as _sq  # noqa: E402
import zstandard as _zstd  # noqa: E402

_DCTX = _zstd.ZstdDecompressor()


def body_text_processed(db_path, accession, cache):
    """Lane 09's processed store shape: texts(accession,
    body_sha256, text_zstd) — canonical cleaned text, compressed
    per row. Read verbatim (no second cleaning pass): decompress
    and decode. The corpus build consumes the store in this
    per-row form directly, per lane 09's coordination."""
    if accession in cache:
        return cache[accession]
    text = None
    if db_path and Path(db_path).exists():
        con = _sq.connect(f"file:{db_path}?mode=ro", uri=True)
        row = con.execute(
            "SELECT text_zstd FROM texts WHERE accession = ?",
            (accession,)).fetchone()
        if row:
            try:
                text = _DCTX.decompress(
                    row[0], max_output_size=256 * 1024 * 1024
                ).decode("utf-8", errors="replace")
            except Exception:  # noqa: BLE001
                text = None
        con.close()
    cache[accession] = text
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db", action="append", default=[])
    ap.add_argument("--db-zstd", action="append", default=[],
                    help="lane 09 processed-store shape (texts / "
                         "text_zstd); tried after the raw stores")
    ap.add_argument("--out-db", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    gold = {}
    gold_classes = {}
    for r in csv.DictReader(open(args.knowns)):
        gold.setdefault(r["accession"], {
            "cik": r["cik"], "fy": int(r["fiscal_year"]),
            "era": km.era_of(int(r["fiscal_year"]))})
        gold_classes.setdefault(r["accession"], set()).add(
            r["risk_class"])
    caches = {db: {} for db in args.db}
    zcaches = {db: {} for db in args.db_zstd}
    found_by_source = Counter()
    out = sqlite3.connect(args.out_db)
    out.execute("CREATE TABLE docs (accession TEXT PRIMARY KEY, "
                "cik TEXT, fy INTEGER, era TEXT, n_tokens INTEGER)")
    out.execute("CREATE TABLE postings (token TEXT, accession TEXT, "
                "positions BLOB, PRIMARY KEY (token, accession))")
    coverage = {}
    class_coverage = {}
    vocab = Counter()
    missing = []
    for acc, meta in sorted(gold.items()):
        for cls in gold_classes[acc]:
            cc = class_coverage.setdefault(
                f"{meta['era']}/{cls}",
                {"gold_cells": 0, "bodies_found": 0})
            cc["gold_cells"] += 1
        text = None
        for db in args.db:
            text = bp.body_text(db, acc, caches[db])
            if text is not None:
                found_by_source["raw:" + Path(db).name] += 1
                break
        if text is None:
            for db in args.db_zstd:
                text = body_text_processed(db, acc, zcaches[db])
                if text is not None:
                    found_by_source["processed:" + Path(db).name] += 1
                    break
        cov = coverage.setdefault(meta["era"], {
            "gold_accessions": 0, "bodies_found": 0, "tokens": 0})
        cov["gold_accessions"] += 1
        if text is None:
            missing.append({"accession": acc, "cik": meta["cik"],
                            "fy": meta["fy"], "era": meta["era"],
                            "classes": sorted(gold_classes[acc])})
            continue
        for cls in gold_classes[acc]:
            class_coverage[f"{meta['era']}/{cls}"]["bodies_found"] += 1
        toks = [km.inflect_light(t)
                for t in km.tokenize_normalized(text, meta["fy"])]
        index = {}
        for i, t in enumerate(toks):
            index.setdefault(t, []).append(i)
        out.execute("INSERT INTO docs VALUES (?,?,?,?,?)",
                    (acc, meta["cik"], meta["fy"], meta["era"],
                     len(toks)))
        out.executemany(
            "INSERT INTO postings VALUES (?,?,?)",
            [(t, acc, array("I", pos).tobytes())
             for t, pos in index.items()])
        cov["bodies_found"] += 1
        cov["tokens"] += len(toks)
        vocab.update(index.keys())
    out.commit()
    out.execute("CREATE INDEX idx_postings_token ON postings(token)")
    out.commit()
    out.close()
    sha = hashlib.sha256(open(args.out_db, "rb").read()).hexdigest()
    report = {
        "form": "prose corpus: gold accessions x held bodies, "
                "canonical cleaned text tokenized once under "
                "year/amount normalization, full token-to-"
                "positions postings; coverage per era on its face",
        "gold_accessions_total": len(gold),
        "bodies_by_source": dict(found_by_source),
        "coverage_by_era": coverage,
        "coverage_by_era_class": class_coverage,
        "tokenization": "year/amount normalization + light "
                        "inflection (owner GO 2026-11-29)",
        "missing_accessions": missing,
        "vocabulary": len(vocab),
        "corpus_sha256": sha,
        "wall_s": round(time.time() - t0, 1),
    }
    json.dump(report, open(args.out_json, "w"), indent=1)
    print("prose corpus done:", json.dumps(
        {e: (c["bodies_found"], c["gold_accessions"])
         for e, c in coverage.items()}),
        "vocab", len(vocab), "missing", len(missing),
        "wall", report["wall_s"])


if __name__ == "__main__":
    main()
