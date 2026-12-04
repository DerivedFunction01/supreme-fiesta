#!/usr/bin/env python3
"""Follow-up pricing for the processed-text store:
(1) Where does the raw pipeline's prep time actually go? Split
    decompress vs decode+parse over the whole corpus.
(2) Can the processed store be smaller? A compressed-text variant
    (per-row zstd BLOBs in the same SQLite form) priced on size,
    point fetch, and the named-pass scan, against the plain store.
(3) Transport-only compression of the plain store file (zstd -19
    and gzip -9 over the file bytes) for comparison.
Equivalence: every compressed text decompresses to the plain
store's text, byte-for-byte via sha256.
"""
import gzip, hashlib, io, json, re, sqlite3, statistics, sys, time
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

def main():
    out = {}
    src = sqlite3.connect(f"file:{HERE / 'fixture.sqlite'}?mode=ro", uri=True)
    plain = sqlite3.connect(f"file:{HERE / 'processed.sqlite'}?mode=ro", uri=True)
    cases = src.execute("SELECT accession, body_sha256 FROM cases ORDER BY accession").fetchall()
    blobs = {sha: comp for sha, comp in src.execute("SELECT body_sha256, compressed_body FROM body_blobs")}
    dctx = zstandard.ZstdDecompressor()
    # ---- (1) stage split ----
    t_dec = t_clean = 0.0
    for acc, sha in cases:
        t0 = time.perf_counter()
        raw = dctx.decompress(blobs[sha], max_output_size=256 * 1024 * 1024)
        t_dec += time.perf_counter() - t0
        t0 = time.perf_counter()
        html_to_text(raw)
        t_clean += time.perf_counter() - t0
    out["stage_split_s"] = {"zstd_decompress_all": round(t_dec, 2),
                            "decode_parse_collapse_all": round(t_clean, 2)}
    # ---- (2) compressed-text variant ----
    texts = {acc: txt for acc, txt in plain.execute("SELECT accession, text FROM texts")}
    sha_of = dict(cases)
    for level in (3, 9):
        cctx = zstandard.ZstdCompressor(level=level)
        vp = HERE / f"processed_z{level}.sqlite"
        if vp.exists():
            vp.unlink()
        v = sqlite3.connect(vp)
        v.execute("CREATE TABLE texts (accession TEXT PRIMARY KEY, body_sha256 TEXT, text_zstd BLOB)")
        v.execute("CREATE INDEX idx_texts_sha ON texts (body_sha256)")
        t0 = time.perf_counter()
        for acc, txt in texts.items():
            v.execute("INSERT INTO texts VALUES (?, ?, ?)", (acc, sha_of[acc], cctx.compress(txt.encode("utf-8"))))
        v.commit()
        build_s = time.perf_counter() - t0
        # equivalence + point fetch
        mism = 0
        lat = []
        sample = [cases[i][0] for i in range(0, len(cases), 20)][:50]
        dctx2 = zstandard.ZstdDecompressor()
        for acc in sample:
            t0 = time.perf_counter()
            blob = v.execute("SELECT text_zstd FROM texts WHERE accession = ?", (acc,)).fetchone()[0]
            got = dctx2.decompress(blob, max_output_size=64 * 1024 * 1024).decode("utf-8")
            lat.append(time.perf_counter() - t0)
            if hashlib.sha256(got.encode()).digest() != hashlib.sha256(texts[acc].encode()).digest():
                mism += 1
        for acc, blob in v.execute("SELECT accession, text_zstd FROM texts"):
            got = dctx2.decompress(blob, max_output_size=64 * 1024 * 1024)
            if hashlib.sha256(got).digest() != hashlib.sha256(texts[acc].encode("utf-8")).digest():
                mism += 1
        # named-pass scan over the variant
        t0 = time.perf_counter()
        totals = {k: 0 for k in FORMS}
        for (blob,) in v.execute("SELECT text_zstd FROM texts"):
            txt = dctx2.decompress(blob, max_output_size=64 * 1024 * 1024).decode("utf-8")
            for k, rx in FORMS.items():
                totals[k] += len(rx.findall(txt))
        scan_s = time.perf_counter() - t0
        out[f"variant_z{level}"] = {"size_bytes": vp.stat().st_size, "build_s": round(build_s, 2),
                                    "equivalence_mismatches_all_rows": mism,
                                    "point_fetch_median_ms": round(statistics.median(lat) * 1000, 2),
                                    "named_pass_s": round(scan_s, 2), "totals": totals}
        v.close()
    # ---- (3) transport-only compression of the plain file ----
    raw_file = (HERE / "processed.sqlite").read_bytes()
    t0 = time.perf_counter()
    z19 = zstandard.ZstdCompressor(level=19).compress(raw_file)
    out["transport_only"] = {"zstd19_bytes": len(z19), "zstd19_s": round(time.perf_counter() - t0, 2),
                             "gzip9_bytes": len(gzip.compress(raw_file, compresslevel=9))}
    (HERE / "processed-zip-data.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
