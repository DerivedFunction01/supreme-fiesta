#!/usr/bin/env python3
"""Lane 11 pass-4b venue probe: mined n-gram extraction basis.

Over the held register bodies, for each filing x class, collect the
sentences carrying a derivative stem; mine word n-grams (2-5) from those
sentences; price each n-gram at CLASS scope: filings where it appears in
the class's stem-sentences, split by the register state of that class
row (INACTIVE vs ACTIVE_YE). Output per class: n-grams with INACTIVE
support >= 3 filings, ranked by INACTIVE share, plus the strongest
non-separators (present in both at similar rates) as the priced noise
floor. This is an extraction basis for later ML/EFTS set derivation —
features are kept as data here, not adopted as forms.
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
OUT = HERE / "nonuse-ngram-probe-data.json"

STEM = re.compile(r"derivat|hedg|swap", re.I)
CLASS_TERMS = {
    "ir": re.compile(r"interest rate|swap|cap\b|floor\b|collar|libor|sofr", re.I),
    "fx": re.compile(r"foreign| currency|exchange rate|forward contract", re.I),
    "cp": re.compile(r"commodit|natural gas|oil|fuel|forward contract", re.I),
    "cr": re.compile(r"credit default|credit deriv|credit-linked|total return|cds\b|cmbx|cdx", re.I),
    "eq": re.compile(r"equity|share repurchase|stock purchas|warrant|own stock|own shares", re.I),
}
WORD = re.compile(r"[a-z][a-z\-']+")

def ngrams(tokens, lo=2, hi=5):
    for n in range(lo, hi + 1):
        for i in range(len(tokens) - n + 1):
            yield " ".join(tokens[i:i + n])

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
    # presence[(class, ngram)][state] = set of accessions
    presence = defaultdict(lambda: defaultdict(set))
    class_filings = defaultdict(Counter)
    for acc, cik, fy, sha in db.execute("select accession, cik, fiscal_year, body_sha256 from cases"):
        reg = states.get(acc)
        if not reg or sha not in blobs: continue
        text = to_text(blobs[sha]).replace("\n", " ")
        sents = [s for s in re.split(r"(?<=[\.\;])\s+", text) if 20 <= len(s) <= 600 and STEM.search(s)]
        for cls, pat in CLASS_TERMS.items():
            st = reg.get(cls)
            if st not in ("INACTIVE", "ACTIVE_YE"): continue
            class_filings[cls][st] += 1
            seen = set()
            for s in sents:
                if not pat.search(s): continue
                for ng in ngrams(WORD.findall(s.lower())):
                    seen.add(ng)
            for ng in seen:
                presence[(cls, ng)][st].add(acc)
    out = {"class_filings": {c: dict(v) for c, v in class_filings.items()}, "classes": {}}
    for cls in CLASS_TERMS:
        cand = []
        for (c, ng), byst in presence.items():
            if c != cls: continue
            ni, na = len(byst.get("INACTIVE", ())), len(byst.get("ACTIVE_YE", ()))
            if ni >= 3:
                cand.append({"ngram": ng, "inactive_filings": ni, "active_filings": na,
                             "inactive_share": round(ni / (ni + na), 3)})
        cand.sort(key=lambda d: (-d["inactive_share"], -d["inactive_filings"]))
        out["classes"][cls] = {"top_inactive": cand[:25],
                               "strongest_mixed": sorted([d for d in cand if d["active_filings"] >= 3],
                                                         key=lambda d: -d["active_filings"])[:10]}
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps({c: (d["class_filings"], len([1 for (cc, _) in presence if cc == c]))
                      for c, d in ((c, out) for c in out["classes"])}, indent=1))
    print("class filings:", json.dumps(out["class_filings"]))

if __name__ == "__main__":
    sys.exit(main())
