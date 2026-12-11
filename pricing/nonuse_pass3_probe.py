#!/usr/bin/env python3
"""Lane 11 pass-3 venue probe: termination/settlement vocabulary
co-occurrence over the held bodies of the boundary population
(EXITED_YE filings vs NU-2 INACTIVE filings, accession-keyed).

Per filing, sentence-scope counts:
  closure_sents   — closure verb + derivative subject in one sentence
  inyear_sents    — in-year transaction/use phrase + derivative subject
  both_sents      — both in one sentence (class-scope conjunction proxy)
Venue form as pass-2 (staged copies win; store SHA-verified in run.sh).
"""
from __future__ import annotations
import json, re, sqlite3, sys
from pathlib import Path
import zstandard
from nonuse_zero_probe import to_text

HERE = Path(__file__).resolve().parent
DB = HERE / "regbodies.sqlite" if (HERE / "regbodies.sqlite").exists() else HERE.parent / "scratch" / "regbodies.sqlite"
POP = json.loads((HERE / "pass3-pop.json").read_text()) if (HERE / "pass3-pop.json").exists() else None
OUT = HERE / "nonuse-pass3-probe-data.json"

SUBJ = re.compile(r"derivat|hedg|swap|forward contract|futures contract|option contract|collar|interest rate cap", re.I)
CLOSURE = re.compile(r"\b(settled|settlement|terminated|termination|matured|expired|expir|cancelled|canceled|discontinued|unwound|wound up)\b", re.I)
INYEAR = re.compile(r"entered into|during (the|fiscal)|in (19|20)\d\d,? the (company|firm)|transactions? (were|in)|gains? and losses? .{0,30}(recogn|realiz)|realized .{0,30}(gain|loss)|outstanding at times|held during|in place through|used .{0,30}through", re.I)

def main():
    db = sqlite3.connect(DB)
    blobs = {sha: zstandard.ZstdDecompressor().decompress(c, max_output_size=64 * 1024 * 1024)
             for sha, c in db.execute("select body_sha256, compressed_body from body_blobs")}
    out = []
    for acc, cik, fy, sha in db.execute("select accession, cik, fiscal_year, body_sha256 from cases"):
        if POP is not None and acc not in POP: continue
        if sha not in blobs: continue
        text = to_text(blobs[sha]).replace("\n", " ")
        cl = iy = bo = 0
        for s in re.split(r"(?<=[\.\;])\s+", text):
            if not (20 <= len(s) <= 600) or not SUBJ.search(s): continue
            c, i = bool(CLOSURE.search(s)), bool(INYEAR.search(s))
            cl += c; iy += i; bo += (c and i)
        out.append({"accession": acc, "cik": cik, "fiscal_year": fy,
                    "population": (POP or {}).get(acc, "?"),
                    "closure_sents": cl, "inyear_sents": iy, "both_sents": bo})
    json.dump(out, open(OUT, "w"), indent=1)
    from collections import Counter
    print(json.dumps({"filings": len(out),
                      "by_population": dict(Counter(o["population"] for o in out)),
                      "any_both": dict(Counter(o["population"] for o in out if o["both_sents"] > 0)),
                      "any_closure": dict(Counter(o["population"] for o in out if o["closure_sents"] > 0)),
                      "any_inyear": dict(Counter(o["population"] for o in out if o["inyear_sents"] > 0))}, indent=1))

if __name__ == "__main__":
    sys.exit(main())
