#!/usr/bin/env python3
"""Post-2001 fixture builder (lane 03, commissioned 2026-11-30).

Assembles the post-2001 fixture in the pre-2001 fixture's form
(store/pre2001/fixture.sqlite): a rich-schema cases + body_blobs
store at store/post2001/fixture.sqlite, gold-keyed to the
register's post-2001 rows (fiscal_year >= 2001), plus the
canonical processed companion (texts(accession, body_sha256,
text_zstd)) in lane 09's processed-store shape, the text produced
by the one cleaning path (mine_full.html_to_text).

Sources are accession-keyed raw-body stores: the stream's
shard/seg stores (lean cases schema) and the edgar fixture store
(rich cases schema). Accession matching is dash-normalized (the
register carries both forms). Every body is verified before it
enters: the blob decompresses, sha256(raw) == body_sha256,
len(raw) == byte_size. Shell screen: byte_size below the floor,
or a decompressed head carrying no filing marker, excludes the
body — exclusions are named in the manifest, never silent.
Gold accessions with no verified body in any pool are named as
the missing list (lane 02 capture route).
"""
import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import zstandard  # noqa: E402
from mine_full import html_to_text  # noqa: E402

DCTX = zstandard.ZstdDecompressor()
SHELL_FLOOR = 20000
CAPTURE_ID = "cap_deriv_post2001_20261130"


def norm(a):
    return a.replace("-", "")


def era_of(fy):
    if fy <= 2000:
        return "pre2001"
    if fy <= 2008:
        return "fas133"
    if fy <= 2012:
        return "fas161"
    if fy <= 2018:
        return "offsetting"
    return "asu"


def dashed(a_norm):
    return f"{a_norm[:10]}-{a_norm[10:12]}-{a_norm[12:]}"


def read_store(path):
    """Yield (accession_norm, case dict, compressed bytes) per case."""
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    tables = {r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    if "cases" not in tables or "body_blobs" not in tables:
        con.close()
        return
    cols = {r[1] for r in con.execute("PRAGMA table_info(cases)")}
    blob_cols = {r[1] for r in con.execute("PRAGMA table_info(body_blobs)")}
    for c in con.execute("SELECT * FROM cases"):
        case = {k: c[k] for k in c.keys()}
        b = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256=?",
            (case["body_sha256"],)).fetchone()
        if b is None:
            continue
        yield norm(case["accession"]), case, bytes(b[0])
    con.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stores", nargs="+", required=True,
                    help="source stores, in preference order")
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    gold = {}
    for r in csv.DictReader(open(args.knowns)):
        fy = int(r["fiscal_year"])
        if fy < 2001:
            continue
        key = norm(r["accession"])
        g = gold.setdefault(key, {"cik": r["cik"], "fy": fy,
                                  "accession": r["accession"],
                                  "classes": set()})
        g["classes"].add(r["risk_class"])
    print(f"gold post-2001 accessions: {len(gold)}", flush=True)

    chosen = {}   # accession_norm -> [(case, blob, store), ...]
    for store in args.stores:
        name = Path(store).name
        n_new = 0
        for acc, case, blob in read_store(store):
            if acc in gold:
                lst = chosen.setdefault(acc, [])
                if all(c["body_sha256"] != case["body_sha256"]
                       for c, _, _ in lst):
                    lst.append((case, blob, name))
                    n_new += 1
        print(f"store {name}: +{n_new} docs (total "
              f"{sum(len(v) for v in chosen.values())})", flush=True)

    # verify + screen — per DOCUMENT, not per accession: an
    # accession's set may hold exhibits (EX-13) whose heads
    # carry no filing marker while the primary body passes.
    # Selection among passing documents: primary-type head
    # (<TYPE>10-K / 20-F in the SGML header) first, then the
    # largest body.
    kept, excluded = {}, []
    source_of = {}
    for acc, docs in chosen.items():
        passing, reasons = [], []
        for case, blob, name in docs:
            try:
                raw = DCTX.decompress(blob,
                                      max_output_size=64 * 1024 * 1024)
            except Exception as e:
                reasons.append(f"decompress failed: {e}")
                continue
            if hashlib.sha256(raw).hexdigest() != case["body_sha256"]:
                reasons.append("sha mismatch")
                continue
            if len(raw) != int(case["byte_size"]):
                reasons.append("byte_size mismatch")
                continue
            if len(raw) < SHELL_FLOOR:
                reasons.append(
                    f"shell screen: {len(raw)} bytes < floor")
                continue
            # markers searched over the first 1MB, not a 6KB
            # head: full-submission bodies carry the primary
            # document deep in the file (specimen 37808-20:
            # markers at offset 813,051 in an 8.8MB submission)
            head = raw[:1000000].lower()
            if not (b"united states" in head or b"form 10" in head
                    or b"form 20-f" in head
                    or b"securities and exchange" in head):
                reasons.append("shell screen: no filing marker in head")
                continue
            primary = (b"<type>10-k" in head or b"<type>20-f" in head)
            passing.append((primary, len(raw), case, blob, raw, name))
        if not passing:
            excluded.append((acc, reasons[0] if reasons else "no docs"))
            continue
        passing.sort(key=lambda t: (t[0], t[1]), reverse=True)
        _, _, case, blob, raw, name = passing[0]
        kept[acc] = (case, blob, raw)
        source_of[acc] = name
    missing = sorted(set(gold) - set(kept) - {a for a, _ in excluded})
    print(f"kept {len(kept)} | excluded {len(excluded)} | missing "
          f"{len(missing)}", flush=True)

    # fixture store in the pre-2001 store's rich schema — the
    # record's own DDL, verbatim (extracted from
    # store/pre2001/fixture.sqlite's sqlite_master)
    fx = sqlite3.connect(out / "fixture.sqlite")
    fx.execute("CREATE TABLE body_blobs (body_id INTEGER PRIMARY KEY, body_sha256 TEXT NOT NULL UNIQUE, byte_size INTEGER NOT NULL CHECK (byte_size >= 0), storage_codec TEXT NOT NULL CHECK (storage_codec = 'zstd'), stored_sha256 TEXT NOT NULL, stored_byte_size INTEGER NOT NULL CHECK (stored_byte_size >= 0), compressed_body BLOB NOT NULL, CHECK (length(body_sha256) = 64 AND body_sha256 NOT GLOB '*[^0-9a-f]*'), CHECK (length(stored_sha256) = 64 AND stored_sha256 NOT GLOB '*[^0-9a-f]*'), CHECK (length(compressed_body) = stored_byte_size), UNIQUE (body_sha256, byte_size))")
    fx.execute("CREATE TABLE cases (capture_id TEXT NOT NULL, target_id TEXT NOT NULL, inventory_entry_id TEXT, selection_source TEXT NOT NULL CHECK (selection_source IN ('planned_source', 'inventory_index', 'fixture_lazy_index')), index_sha256 TEXT, accession TEXT NOT NULL, form TEXT NOT NULL, request_id TEXT NOT NULL, target_role TEXT NOT NULL, target_type TEXT NOT NULL, source_origin TEXT NOT NULL CHECK (source_origin IN ('inventory_index', 'catalog_direct')), retrieval_mode TEXT NOT NULL CHECK (retrieval_mode IN ('direct_url', 'bundle_sequence', 'bundle_scan')), target_url TEXT, sequence INTEGER, selected_filename TEXT NOT NULL CHECK (length(selected_filename) > 0), body_sha256 TEXT NOT NULL, byte_size INTEGER NOT NULL CHECK (byte_size >= 0), filing_date TEXT, report_date TEXT, PRIMARY KEY (capture_id, target_id))")
    pc = sqlite3.connect(out / "processed.sqlite")
    pc.execute("CREATE TABLE texts (accession TEXT PRIMARY KEY, "
               "body_sha256 TEXT NOT NULL, text_zstd BLOB NOT NULL)")
    cctx = zstandard.ZstdCompressor(level=9)

    manifest = []
    blob_ids = {}
    for acc in sorted(kept):
        case, blob, raw = kept[acc]
        g = gold[acc]
        sha = case["body_sha256"]
        if sha not in blob_ids:
            fx.execute(
                "INSERT INTO body_blobs (body_sha256, byte_size, "
                "storage_codec, stored_sha256, stored_byte_size, "
                "compressed_body) VALUES (?,?,?,?,?,?)",
                (sha, len(raw), "zstd",
                 hashlib.sha256(blob).hexdigest(), len(blob), blob))
            blob_ids[sha] = fx.execute("SELECT last_insert_rowid()").fetchone()[0]
        acc_d = dashed(acc)
        url = (f"https://www.sec.gov/Archives/edgar/data/"
               f"{int(g['cik'])}/{acc}/{case.get('selected_filename') or ''}")
        fx.execute(
            "INSERT INTO cases (capture_id, target_id, "
            "inventory_entry_id, selection_source, index_sha256, "
            "accession, form, request_id, target_role, target_type, "
            "source_origin, retrieval_mode, target_url, sequence, "
            "selected_filename, body_sha256, byte_size, filing_date, "
            "report_date) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (CAPTURE_ID, f"post2001:{g['cik']}:{g['fy']}", None,
             "planned_source", None, acc_d, case.get("form") or "10-K",
             "primary:primary", "primary", "primary", "catalog_direct",
             "bundle_sequence", url, None, case.get("selected_filename"),
             sha, len(raw), case.get("filing_date"),
             case.get("report_date")))
        text = html_to_text(raw)
        pc.execute("INSERT INTO texts VALUES (?,?,?)",
                   (acc_d, sha, cctx.compress(text.encode("utf-8"))))
        manifest.append({
            "accession": acc_d, "cik": g["cik"], "fiscal_year": g["fy"],
            "era": era_of(g["fy"]), "classes": sorted(g["classes"]),
            "body_sha256": sha, "byte_size": len(raw),
            "source_store": source_of[acc],
            "selected_filename": case.get("selected_filename"),
            "form": case.get("form"), "filing_date": case.get("filing_date"),
            "report_date": case.get("report_date")})
    fx.commit()
    pc.commit()
    fx.close()
    pc.close()

    account = {
        "gold_post2001_accessions": len(gold),
        "fixture_bodies": len(kept),
        "excluded": [{"accession": dashed(a), "reason": r}
                     for a, r in sorted(excluded)],
        "missing_routed_to_lane02_capture": [dashed(a) for a in missing],
        "by_era": dict(Counter(era_of(gold[a]["fy"]) for a in kept)),
        "by_era_x_class_rows": dict(Counter(
            f"{era_of(gold[a]['fy'])}/{c}" for a in kept
            for c in gold[a]["classes"])),
        "by_source_store": dict(Counter(source_of[a] for a in kept)),
        "fixture_store_sha256": hashlib.sha256(
            (out / "fixture.sqlite").read_bytes()).hexdigest(),
        "processed_store_sha256": hashlib.sha256(
            (out / "processed.sqlite").read_bytes()).hexdigest(),
    }
    (out / "post2001-fixture-manifest.json").write_text(
        json.dumps(manifest, indent=1))
    (out / "post2001-fixture-account.json").write_text(
        json.dumps(account, indent=1))
    print(json.dumps(account, indent=1), flush=True)
    print("FIXTURE_OK", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
