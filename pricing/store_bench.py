#!/usr/bin/env python3
"""Result-preserving comparison: fixture body store, SQLite vs
Parquet + DuckDB. Identical output is the proof burden: the same
extraction (per-form hit totals over every body, plus point-fetch
byte equality) must agree exactly across both stores.

Parquet layout (design of record for this comparison):
- cases.parquet: cases columns as-is, sorted by accession.
- blobs.parquet: (body_sha256, body_raw) — the RAW body bytes (the
  zstd blob decompressed once at conversion), sorted by body_sha256,
  Parquet zstd compression. No partitioning: 1,000 rows is below any
  useful partition grain; sort order follows the join/fetch keys.
"""
import json, re, sqlite3, statistics, time
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import zstandard

HERE = Path(__file__).resolve().parent
FORMS = {
    "std815": re.compile(r"\bASC\s*(?:Topic\s*)?815\b|\bSFAS\s*(?:No\.?\s*)?133\b", re.I),
    "cftc": re.compile(r"\bCFTC\b|Commodity Futures Trading Commission", re.I),
    "isda": re.compile(r"\bISDA\b|International Swaps and Derivatives Association", re.I),
}

def t(fn, reps=1):
    best = None
    for _ in range(reps):
        t0 = time.perf_counter()
        r = fn()
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    return best, r

def main():
    out = {"layout": "cases.parquet sorted by accession; blobs.parquet (body_sha256, body_raw) sorted by body_sha256, zstd; no partitioning (1,000 rows)"}
    con = sqlite3.connect(f"file:{HERE / 'fixture.sqlite'}?mode=ro", uri=True)
    cases = con.execute("SELECT accession, form, filing_date, report_date, body_sha256 FROM cases ORDER BY accession").fetchall()
    blobs = con.execute("SELECT body_sha256, compressed_body FROM body_blobs").fetchall()
    dctx = zstandard.ZstdDecompressor()
    raw = {}
    for sha, comp in blobs:
        raw[sha] = dctx.decompress(comp, max_output_size=256 * 1024 * 1024)
    # ---- convert ----
    ct, _ = t(lambda: pq.write_table(pa.table({
        "accession": [c[0] for c in cases], "form": [c[1] for c in cases],
        "filing_date": [c[2] for c in cases], "report_date": [c[3] for c in cases],
        "body_sha256": [c[4] for c in cases]}), HERE / "cases.parquet", compression="zstd"))
    bt, _ = t(lambda: pq.write_table(pa.table({
        "body_sha256": sorted(raw), "body_raw": [raw[s] for s in sorted(raw)]}),
        HERE / "blobs.parquet", compression="zstd"))
    out["convert_s"] = {"cases": round(ct, 3), "blobs": round(bt, 3)}
    sz_sqlite = (HERE / "fixture.sqlite").stat().st_size
    sz_pq = (HERE / "cases.parquet").stat().st_size + (HERE / "blobs.parquet").stat().st_size
    out["size"] = {"sqlite_bytes": sz_sqlite, "parquet_bytes": sz_pq,
                   "sqlite_parts_8mib": -(-sz_sqlite // (8 * 1024 * 1024)),
                   "parquet_parts_8mib": -(-sz_pq // (8 * 1024 * 1024))}
    ddb = duckdb.connect()
    ddb.execute(f"CREATE VIEW cases_pq AS SELECT * FROM '{HERE / 'cases.parquet'}'")
    ddb.execute(f"CREATE VIEW blobs_pq AS SELECT * FROM '{HERE / 'blobs.parquet'}'")
    # ---- pattern 1: single-body fetch by accession (50 fixed accessions) ----
    sample = [cases[i][0] for i in range(0, len(cases), 20)][:50]
    def fetch_sqlite(acc):
        row = con.execute("SELECT body_sha256 FROM cases WHERE accession = ?", (acc,)).fetchone()
        comp = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?", (row[0],)).fetchone()[0]
        return dctx.decompress(comp, max_output_size=256 * 1024 * 1024)
    def fetch_pq(acc):
        row = ddb.execute("SELECT b.body_raw FROM cases_pq c JOIN blobs_pq b ON c.body_sha256 = b.body_sha256 WHERE c.accession = ?", [acc]).fetchone()
        return row[0]
    lat_s, lat_p = [], []
    identical_fetch = True
    for acc in sample:
        t0 = time.perf_counter(); a = fetch_sqlite(acc); lat_s.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); b = fetch_pq(acc); lat_p.append(time.perf_counter() - t0)
        if a != b:
            identical_fetch = False
    out["point_fetch"] = {"n": len(sample), "identical_bytes": identical_fetch,
                          "sqlite_median_ms": round(statistics.median(lat_s) * 1000, 2),
                          "parquet_median_ms": round(statistics.median(lat_p) * 1000, 2),
                          "sqlite_p95_ms": round(sorted(lat_s)[int(.95 * len(lat_s))] * 1000, 2),
                          "parquet_p95_ms": round(sorted(lat_p)[int(.95 * len(lat_p))] * 1000, 2)}
    # ---- pattern 2: full-corpus scan (the passes' living pattern) ----
    def scan_sqlite():
        totals = {k: 0 for k in FORMS}
        for sha, comp in blobs:
            text = dctx.decompress(comp, max_output_size=256 * 1024 * 1024).decode("utf-8", "replace")
            for k, rx in FORMS.items():
                totals[k] += len(rx.findall(text))
        return totals
    def scan_pq():
        totals = {k: 0 for k in FORMS}
        rows = ddb.execute("SELECT body_raw FROM blobs_pq").fetchall()
        for (blob,) in rows:
            text = bytes(blob).decode("utf-8", "replace")
            for k, rx in FORMS.items():
                totals[k] += len(rx.findall(text))
        return totals
    ts, tot_s = t(scan_sqlite, reps=2)
    tp, tot_p = t(scan_pq, reps=2)
    out["full_scan"] = {"sqlite_s": round(ts, 2), "parquet_s": round(tp, 2),
                        "identical_hit_totals": tot_s == tot_p, "hit_totals": tot_s}
    # ---- pattern 3: filter scan over cases (metadata only) ----
    def filt_sqlite():
        return con.execute("SELECT form, COUNT(*) FROM cases GROUP BY form ORDER BY form").fetchall()
    def filt_pq():
        return ddb.execute("SELECT form, COUNT(*) FROM cases_pq GROUP BY form ORDER BY form").fetchall()
    fs, fr_s = t(filt_sqlite, reps=5)
    fp, fr_p = t(filt_pq, reps=5)
    out["filter_scan"] = {"sqlite_s": round(fs, 4), "parquet_s": round(fp, 4),
                          "identical": [tuple(r) for r in fr_s] == [tuple(r) for r in fr_p]}
    (HERE / "store-bench-data.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
