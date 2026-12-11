#!/usr/bin/env python3
"""Lane 11 gap-chain body price (owed item from the verb look).

Combination, per filing x class, over the held register bodies:
  leg 1 (chain): a sentence carrying negation prefix + modifier gap-chain
         + use-verb + class term (acct-cik's denial construction, bound
         to the class in one sentence);
  leg 2 (no position): the filing carries NO position statement for the
         class (no sentence with class term + notional/fair value +
         a digit).
Price: combination presence by the register state of the class row
(INACTIVE vs ACTIVE_YE vs EXITED_YE), per class. Legs priced separately
alongside, per the combination principle.
"""
from __future__ import annotations
import csv, json, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
import zstandard
from nonuse_zero_probe import to_text

HERE = Path(__file__).resolve().parent
DB = HERE / "regbodies.sqlite" if (HERE / "regbodies.sqlite").exists() else HERE.parent / "scratch" / "regbodies.sqlite"
KNOWNS = HERE / "knowns.csv" if (HERE / "knowns.csv").exists() else HERE.parent / "register" / "knowns.csv"
OUT = HERE / "nonuse-gapchain-data.json"

MODS = (r"(?:exchange|rate|currency|interest|foreign|commodity|equity|credit|market|"
        r"forward|futures?|options?|swaps?|purchase|sale|cash|fair|value|material|"
        r"significant|hedging|derivatives?|financial|trading|proprietary|price|"
        r"speculative|notional|amounts?|new|open|active|outstanding|separate|more|"
        r"these|the|an|a|contracts?|instruments?|activities|positions?|agreements?|transactions?)")
NEG = r"(?:does|do|did|is|are|was|were|has|have|had|cannot|can|will|would|should|must)(?:n['’]?t| not)|not|never|no"
VERB = r"(?:use|utili[sz]e|engage|enter(?:ed|s)? into|hold|employ|maintain|participate)"
CLASS_TERMS = {
    "ir": re.compile(r"interest rate", re.I),
    "fx": re.compile(r"foreign| currency|exchange rate", re.I),
    "cp": re.compile(r"commodit|natural gas|crude|fuel", re.I),
    "cr": re.compile(r"credit default|credit deriv|credit-linked|total return", re.I),
    "eq": re.compile(r"equity|share repurchase|own stock|own shares", re.I),
}
STEM = re.compile(r"derivat|hedg|swap", re.I)
POS = re.compile(r"notional|fair value", re.I)

def chain_sentence(s, cls):
    if not CLASS_TERMS[cls].search(s): return False
    pat = rf"\b{NEG}\s+(?:\w+\s+){{0,2}}{MODS}(?:[\s,]+{MODS}){{0,4}}\s+(?:\w+\s+){{0,2}}{VERB}|\b{NEG}\s+(?:\w+\s+){{0,3}}{VERB}"
    return bool(re.search(pat, s, re.I))

def main():
    rows = list(csv.DictReader(open(KNOWNS)))
    last = {}
    for i, r in enumerate(rows): last[(r["cik"], r["fiscal_year"], r["risk_class"])] = i
    states = {}
    for i, r in enumerate(rows):
        if last[(r["cik"], r["fiscal_year"], r["risk_class"])] == i:
            states.setdefault(r["accession"], {})[r["risk_class"]] = r["state"]
    db = sqlite3.connect(DB)
    blobs = {sha: zstandard.ZstdDecompressor().decompress(c, max_output_size=64 * 1024 * 1024)
             for sha, c in db.execute("select body_sha256, compressed_body from body_blobs")}
    agg = defaultdict(Counter); filings = defaultdict(Counter)
    for acc, cik, fy, sha in db.execute("select accession, cik, fiscal_year, body_sha256 from cases"):
        reg = states.get(acc)
        if not reg or sha not in blobs: continue
        text = to_text(blobs[sha]).replace("\n", " ")
        sents = [s for s in re.split(r"(?<=[\.\;])\s+", text) if 20 <= len(s) <= 600]
        for cls in CLASS_TERMS:
            st = reg.get(cls)
            if st not in ("INACTIVE", "ACTIVE_YE", "EXITED_YE"): continue
            filings[cls][st] += 1
            chain = any(chain_sentence(s, cls) for s in sents if STEM.search(s))
            pos = any(CLASS_TERMS[cls].search(s) and POS.search(s) and re.search(r"\d", s) for s in sents)
            agg[cls][(st, "chain")] += chain
            agg[cls][(st, "nopos")] += (not pos)
            agg[cls][(st, "combo")] += (chain and not pos)
    out = {"filings": {c: dict(v) for c, v in filings.items()},
           "prices": {c: {f"{st}|{leg}": n for (st, leg), n in sorted(v.items())} for c, v in agg.items()}}
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    sys.exit(main())
