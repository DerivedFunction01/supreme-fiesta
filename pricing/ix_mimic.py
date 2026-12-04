#!/usr/bin/env python3
"""Lane 09 — local corroboration of the EFTS mimic test (coordinator's
commission, 2026-11-29). The hit store carries no positions, so hit
positions are re-derived: for each post-2011 held 10-K body, the
cleaned text is rebuilt word-by-word with a per-word in-ix:header
flag (the word stream is asserted identical to the canonical
cleaner's output on every body), each collected leaf's occurrences
are located in that text and classified in-header / out / mixed,
and the result is joined to lane 02's stored hits (primary-document
10-K/10-K/A, post-2011, filtered to the 11 collected gen.* leaves).

Cells per (accession x leaf):
  A  hit stored, occurrences in-header only  -> the hit is
     header-grounded: EFTS indexed the header text.
  B  hit stored, occurrences also outside    -> uninformative.
  C  no hit, occurrences in-header only      -> header-only phrase
     EFTS did not return: evidence against indexing (subject to
     the collection's coverage, stated in the account).
  D  hit stored, no local occurrence found   -> instrument limit
     (local phrase form failed to reproduce the hit).
Leaf forms are lane 02's own (harvest/build_leaves.py): term leaves
search their token(s); phrase leaves search the exact token phrase,
case-insensitive, over the cleaned text.
"""
import gzip, json, re, sqlite3, sys
from html.parser import HTMLParser
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from boil_pass1 import html_to_text  # noqa: E402

BLOCK = ("p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th")
LEAVES = {
    "gen.hedging": r"\bhedging\b",
    "gen.hedge": r"\bhedges?\b",
    "gen.forward": r"\bforwards?\b",
    "gen.futures": r"\bfutures?\b",
    "gen.deriv_contracts": r"\bderivative\s+contracts\b",
    "gen.deriv_fin_instruments": r"\bderivative\s+financial\s+instruments\b",
    "gen.cash_flow_hedge": r"\bcash\s+flow\s+hedge\b",
    "gen.risk_management": r"\brisk\s+management\b",
    "gen.fair_value": r"\bfair\s+value\b",
    "gen.designated": r"\bdesignated\b",
    "gen.outstanding": r"\boutstanding\b",
}
LEAF_RX = {k: re.compile(v, re.I) for k, v in LEAVES.items()}

class WordParser(HTMLParser):
    """Canonical extractor mechanics, with a per-part in-header flag.
    Parts are appended verbatim exactly as _TextExtractor appends
    them, so the concatenated string is the canonical pre-collapse
    text character-for-character; flags ride in parallel (True =
    the part's data sat inside ix:header). The collapse then maps
    each canonical word to the flags of its source span."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []        # (text, in_header)
        self._skip = 0
        self._stack = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        self._stack.append(tag)
        if tag in BLOCK:
            self.parts.append(("\n", False))

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag in self._stack:
            while self._stack and self._stack[-1] != tag:
                self._stack.pop()
            if self._stack:
                self._stack.pop()

    def handle_data(self, data):
        if not self._skip:
            self.parts.append((data, "ix:header" in self._stack))

def main():
    db = sqlite3.connect(f"file:{HERE / 'fixture.sqlite'}?mode=ro", uri=True)
    cases = db.execute("SELECT accession, form, filing_date, report_date, body_sha256 FROM cases").fetchall()
    blobs = {s: c for s, c in db.execute("SELECT body_sha256, compressed_body FROM body_blobs")}
    hits = set()
    with gzip.open(HERE / "ix-mimic-hits.jsonl.gz", "rt") as fh:
        for line in fh:
            h = json.loads(line)
            hits.add((h["adsh"], h["leaf"]))
    dctx = zstandard.ZstdDecompressor()
    cells = {leaf: {"A": 0, "B": 0, "C": 0, "D": 0, "mixed_occurrences": 0,
                    "in_any": 0, "in_and_out": 0, "pairs_with_hit": 0,
                    "A_specimens": [], "C_specimens": [], "D_specimens": []} for leaf in LEAVES}
    mismatches = 0
    bodies = 0
    for acc, form, fdate, rdate, sha in cases:
        year = int((rdate or fdate or "0")[:4] or 0)
        if year < 2012 or not (form or "").startswith("10-K"):
            continue
        bodies += 1
        raw = dctx.decompress(blobs[sha], max_output_size=256 * 1024 * 1024)
        p = WordParser()
        p.feed(raw.decode("utf-8", errors="replace"))
        p.close()
        concat = "".join(t for t, _ in p.parts)
        charflag = []
        for t, f in p.parts:
            charflag.extend([f] * len(t))
        words, flags = [], []
        for m in re.finditer(r"\S+", concat):
            words.append(m.group())
            fl = charflag[m.start():m.end()]
            flags.append(all(fl) if fl else False)
        text = " ".join(words)
        if text != html_to_text(raw):
            mismatches += 1
            continue
        # char offset of each word in the joined text
        offsets = []
        pos = 0
        for w in words:
            offsets.append((pos, pos + len(w)))
            pos += len(w) + 1
        import bisect
        starts = [a for a, _ in offsets]
        def in_header(span):
            s, e = span
            lo = max(0, bisect.bisect_right(starts, s) - 1)
            hi = bisect.bisect_left(starts, e)
            fl = flags[lo:hi]
            if not fl:
                return "mixed"
            if all(fl):
                return "in"
            if not any(fl):
                return "out"
            return "mixed"
        for leaf, rx in LEAF_RX.items():
            occ = [in_header(m.span()) for m in rx.finditer(text)]
            n_in, n_out = occ.count("in"), occ.count("out")
            cells[leaf]["mixed_occurrences"] += occ.count("mixed")
            if n_in > 0:
                cells[leaf]["in_any"] += 1
                if n_out > 0:
                    cells[leaf]["in_and_out"] += 1
            has_hit = (acc, leaf) in hits
            if has_hit:
                cells[leaf]["pairs_with_hit"] += 1
            cell = None
            if has_hit and n_in > 0 and n_out == 0:
                cell = "A"
            elif has_hit and n_out > 0:
                cell = "B"
            elif has_hit and n_in == 0 and n_out == 0:
                cell = "D"
            elif not has_hit and n_in > 0 and n_out == 0:
                cell = "C"
            if cell:
                cells[leaf][cell] += 1
                key = f"{cell}_specimens"
                if key in cells[leaf] and len(cells[leaf][key]) < 5:
                    cells[leaf][key].append({"accession": acc, "form": form, "year": year,
                                             "occ_in": n_in, "occ_out": n_out})
    out = {"bodies": bodies, "wordstream_mismatches": mismatches, "cells": cells}
    (HERE / "ix-mimic-data.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"bodies": bodies, "mismatches": mismatches,
                      "per_leaf": {k: {c: v[c] for c in "ABCD"} for k, v in cells.items()}}, indent=1))

if __name__ == "__main__":
    main()
