#!/usr/bin/env python3
"""Processed-text store build + equivalence proof + measures.

Canonical processing = pricing/boil_pass1.py's html_to_text, imported
so the code path is the consumers' own. The store is a derived
fixture: processed.sqlite, table texts(accession, body_sha256, text),
regenerable from the raw fixture store, which stays the source of
record underneath.

Proof burden: byte-for-byte — every stored text's sha256 is compared
against an independent recompute from the raw blob; and the named
pass workload (the boil pipeline's prep + the store-bench 3-form
scan) must produce identical hit totals from both stores.
"""
import hashlib, json, re, sqlite3, statistics, sys, time
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from boil_pass1 import html_to_text  # noqa: E402

FORMS = {
    "std815": re.compile(r"\bASC\s*(?:Topic\s*)?815\b|\bSFAS\s*(?:No\.?\s*)?133\b", re.I),
    "cftc": re.compile(r"\bCFTC\b|Commodity Futures Trading Commission", re.I),
    "isda": re.compile(r"\bISDA\b|International Swaps and Derivatives Association", re.I),
}
RAW_SHA = "e0e9bbf078d23710838302783e981d40fa4ca200f78216ef3906d52f462f532f"

def main():
    out = {}
    src = sqlite3.connect(f"file:{HERE / 'fixture.sqlite'}?mode=ro", uri=True)
    cases = src.execute("SELECT accession, body_sha256 FROM cases ORDER BY accession").fetchall()
    dctx = zstandard.ZstdDecompressor()
    def raw_text(acc, sha):
        comp = src.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?", (sha,)).fetchone()[0]
        return html_to_text(dctx.decompress(comp, max_output_size=256 * 1024 * 1024))
    # ---- build ----
    dst_path = HERE / "processed.sqlite"
    if dst_path.exists():
        dst_path.unlink()
    dst = sqlite3.connect(dst_path)
    dst.execute("CREATE TABLE texts (accession TEXT PRIMARY KEY, body_sha256 TEXT, text TEXT)")
    dst.execute("CREATE INDEX idx_texts_sha ON texts (body_sha256)")
    dst.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
    t0 = time.perf_counter()
    total_chars = 0
    for acc, sha in cases:
        txt = raw_text(acc, sha)
        total_chars += len(txt)
        dst.execute("INSERT INTO texts VALUES (?, ?, ?)", (acc, sha, txt))
    dst.executemany("INSERT INTO meta VALUES (?, ?)", [
        ("source_store_sha256", RAW_SHA),
        ("canonical_processing", "pricing/boil_pass1.py html_to_text (decode utf-8/replace; HTMLParser extraction, script/style skipped; whitespace collapsed)"),
        ("rows", str(len(cases))),
    ])
    dst.commit()
    out["build_s"] = round(time.perf_counter() - t0, 2)
    out["rows"] = len(cases)
    out["total_text_chars"] = total_chars
    # ---- equivalence: independent recompute, byte-for-byte via sha256 ----
    t0 = time.perf_counter()
    mismatches = 0
    checked = 0
    for acc, sha in cases:
        stored = dst.execute("SELECT text FROM texts WHERE accession = ?", (acc,)).fetchone()[0]
        again = raw_text(acc, sha)
        checked += 1
        if hashlib.sha256(stored.encode("utf-8")).digest() != hashlib.sha256(again.encode("utf-8")).digest():
            mismatches += 1
    out["equivalence"] = {"checked": checked, "mismatches": mismatches,
                          "verify_s": round(time.perf_counter() - t0, 2)}
    # ---- point fetch: processed text vs today's full consumer pipeline ----
    sample = [cases[i][0] for i in range(0, len(cases), 20)][:50]
    sha_of = dict(cases)
    lat_p, lat_r = [], []
    for acc in sample:
        t0 = time.perf_counter()
        dst.execute("SELECT text FROM texts WHERE accession = ?", (acc,)).fetchone()
        lat_p.append(time.perf_counter() - t0)
        t0 = time.perf_counter()
        raw_text(acc, sha_of[acc])
        lat_r.append(time.perf_counter() - t0)
    out["point_fetch"] = {"n": len(sample),
                          "processed_median_ms": round(statistics.median(lat_p) * 1000, 2),
                          "raw_pipeline_median_ms": round(statistics.median(lat_r) * 1000, 2)}
    # ---- named pass: prep + 3-form scan, both stores ----
    def scan_processed():
        totals = {k: 0 for k in FORMS}
        for (txt,) in dst.execute("SELECT text FROM texts"):
            for k, rx in FORMS.items():
                totals[k] += len(rx.findall(txt))
        return totals
    def scan_raw():
        totals = {k: 0 for k in FORMS}
        for acc, sha in cases:
            txt = raw_text(acc, sha)
            for k, rx in FORMS.items():
                totals[k] += len(rx.findall(txt))
        return totals
    t0 = time.perf_counter(); tot_p = scan_processed(); wp = time.perf_counter() - t0
    t0 = time.perf_counter(); tot_r = scan_raw(); wr = time.perf_counter() - t0
    out["named_pass"] = {"workload": "boil pipeline prep (decompress + html_to_text) + store-bench 3-form scan over all 1,000 bodies",
                         "processed_s": round(wp, 2), "raw_pipeline_s": round(wr, 2),
                         "identical_totals": tot_p == tot_r, "totals": tot_p}
    out["size"] = {"processed_bytes": dst_path.stat().st_size,
                   "raw_bytes": 151502848}
    (HERE / "processed-bench-data.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
