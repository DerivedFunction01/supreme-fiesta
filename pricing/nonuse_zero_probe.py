#!/usr/bin/env python3
"""Lane 11 pass-2: ZERO fixture probe (venue form).

Searches the held register bodies (regbodies.sqlite: the adjudicated
filings' own bodies, accession-keyed) for FILER-STATED zero compounds —
a derivative amount slot or position count stated as zero by the filer —
and prices each form against the register states for the same accession.

Forms:
  Z-A  amount-slot zero: one sentence carrying a derivative subject AND
       an amount noun (notional / fair value / aggregate amount) AND a
       zero token (0, zero, none, nil, $-, $—).
  Z-B  table-line zero: one linearized table line (cell/row boundaries
       preserved as newlines) carrying an instrument/derivative term AND
       a zero token AND an amount/position context word.
  Z-C  count zero: one sentence stating a number/count of contracts or
       positions as zero/none, or "contracts outstanding: 0"-shaped text.

Guards (priced exclusions, counted separately): zero-cost (collar/option),
zero-coupon, "not zero", "non-zero/nonzero", zero as a year/rate digit
string. A hit is a candidate only; grounding is priced by hand from the
returned snippets against the register row for that class.

Run venue-side only (local-main via venue-run, caller
derivative-user:lane-11). Staged copies beside the script win over repo
paths, per the programme's venue form.
"""
from __future__ import annotations

import csv
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
DB = HERE / "regbodies.sqlite" if (HERE / "regbodies.sqlite").exists() else HERE.parent / "scratch" / "regbodies.sqlite"
KNOWNS = HERE / "knowns.csv" if (HERE / "knowns.csv").exists() else HERE.parent / "register" / "knowns.csv"
OUT = HERE / "nonuse-zero-probe-data.json"

class TextExtractor(HTMLParser):
    """Linearize: block/table boundaries to newlines (R-S2 form)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self._skip = [], 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"): self._skip += 1
        if tag in ("p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th"):
            self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip: self._skip -= 1
        if tag in ("tr", "td", "th"): self.parts.append("\n")
    def handle_data(self, data):
        if not self._skip: self.parts.append(data)

def to_text(raw: bytes) -> str:
    p = TextExtractor()
    p.feed(raw.decode("utf-8", errors="replace"))
    return "".join(p.parts)

SUBJ = re.compile(r"derivat|hedg|swap|forward contract|futures contract|option contract|interest rate cap|interest rate floor|collar", re.I)
AMOUNT = re.compile(r"notional|fair value|aggregate.{0,20}amount|carrying (amount|value)", re.I)
ZERO = re.compile(r"(?<![\d,\.])0(?![\d,\.%])|\bzero\b|\bnone\b|\bnil\b|\$ ?—|\$ ?-(?!\d)", re.I)
GUARD = re.compile(r"zero-cost|zero cost|zero-coupon|not zero|non-?zero", re.I)
COUNTCTX = re.compile(r"(number|count) of (contracts|positions)|contracts? outstanding|positions? (held|outstanding)", re.I)
INSTR_LINE = re.compile(r"derivat|swap|forward|futures|option|collar|cap\b|floor\b|hedg", re.I)
LINECTX = re.compile(r"notional|fair value|contract|position|outstanding|amount", re.I)

def sentences(text: str):
    for s in re.split(r"(?<=[\.\;])\s+", text.replace("\n", " ")):
        s = s.strip()
        if 20 <= len(s) <= 600:
            yield s

def main():
    # register states per accession x class (chain heads: last row wins is
    # wrong; use rows not named in any supersedes pointer, keyed as pass-1)
    rows = list(csv.DictReader(open(KNOWNS)))
    sup = set()
    for r in rows:
        m = re.match(r"(\d+)/(\d+)/(\w+)", r["supersedes"] or "")
        if m: sup.add((m.group(1), m.group(2), m.group(3)))
    states = {}
    for r in rows:
        if (r["cik"], r["fiscal_year"], r["risk_class"]) in sup: continue
        states.setdefault(r["accession"], {})[r["risk_class"]] = r["state"]

    db = sqlite3.connect(DB)
    cases = db.execute("select accession, cik, fiscal_year, body_sha256 from cases").fetchall()
    blobs = {sha: zstandard.ZstdDecompressor().decompress(comp, max_output_size=64 * 1024 * 1024)
             for sha, comp in db.execute("select body_sha256, compressed_body from body_blobs")}

    hits, guards = [], Counter()
    searched = 0
    for acc, cik, fy, sha in cases:
        if sha not in blobs: continue
        searched += 1
        text = to_text(blobs[sha])
        reg = states.get(acc, {})
        for s in sentences(text):
            if not ZERO.search(s) or not SUBJ.search(s): continue
            if GUARD.search(s):
                guards["guarded_sentence"] += 1; continue
            if AMOUNT.search(s):
                hits.append({"accession": acc, "cik": cik, "fiscal_year": fy, "form": "Z-A",
                             "register": reg, "snippet": s[:300]})
            elif COUNTCTX.search(s):
                hits.append({"accession": acc, "cik": cik, "fiscal_year": fy, "form": "Z-C",
                             "register": reg, "snippet": s[:300]})
        for line in text.split("\n"):
            line = line.strip()
            if not (20 <= len(line) <= 300): continue
            if ZERO.search(line) and INSTR_LINE.search(line) and LINECTX.search(line):
                if GUARD.search(line):
                    guards["guarded_line"] += 1; continue
                # sentence forms already cover prose; table lines are the
                # short, cell-shaped residue: keep lines with a $ or digit
                if "$" in line or re.search(r"\d", line):
                    hits.append({"accession": acc, "cik": cik, "fiscal_year": fy, "form": "Z-B",
                                 "register": reg, "snippet": line[:300]})
    summary = {
        "bodies_searched": searched,
        "accessions_with_register_states": sum(1 for a, *_ in cases if a in states),
        "hits_by_form": dict(Counter(h["form"] for h in hits)),
        "filings_by_form": {f: len({h["accession"] for h in hits if h["form"] == f})
                            for f in ("Z-A", "Z-B", "Z-C")},
        "hits_in_inactive_filings": dict(Counter(h["form"] for h in hits
                            if any(v == "INACTIVE" for v in h["register"].values()))),
        "guards": dict(guards),
    }
    json.dump({"summary": summary, "hits": hits}, open(OUT, "w"), indent=1)
    print(json.dumps(summary, indent=1))
    print("HITS", len(hits))

if __name__ == "__main__":
    sys.exit(main())
