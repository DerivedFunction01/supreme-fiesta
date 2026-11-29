"""Pre-2001 fixture capture — venue execution form (lane 02).

Acquires the 10-K family primaries in the draw (CIK x fiscal year,
1996-2000) from SEC archives and stores them in the edgar fixture
shape (cases + body_blobs, zstd) so mining/adjudication tooling reads
both stores identically. Capture form: the filing's raw complete-
submission .txt, NO normalization. A drawn filing with no .txt
envelope is recorded missing-with-reason, never normalized in.

Resolution: data.sec.gov submissions JSON per CIK (+ its archive
index files), form in {10-K, 10-K405}, reportDate inside the fiscal
year window [FY-06-01, FY+1-05-31] (Compustat fyear convention: a
fiscal year ends Jun FY .. May FY+1); earliest filingDate in window
wins. Widened fallback (reportDate year in {FY, FY+1}) is flagged.

Resumable: manifest.csv beside this file is the state — rows with
status captured/missing are never redone; failed rows retry. The
sqlite is rebuilt atomically (tmp + rename) after every batch of 10
so checkpoint pulls always see a complete store.

argv: draw.csv path, mode: slice N | all
Outputs beside this file: pre2001-manifest.csv, fixture.sqlite,
pre2001-progress.json, pre2001-capture-log.txt
"""
import csv
import hashlib
import io
import json
import os
import re
import sqlite3
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

UA = {"User-Agent": "Muse research (derivative-user front-side replication) contact: agent@muse.local"}
HERE = Path(__file__).resolve().parent
DRAW = Path(sys.argv[1])
MODE = sys.argv[2] if len(sys.argv) > 2 else "all"
SLICE_N = int(sys.argv[3]) if len(sys.argv) > 3 else 0
MANIFEST = HERE / "pre2001-manifest.csv"
DB = HERE / "fixture.sqlite"
PROGRESS = HERE / "pre2001-progress.json"
CACHE = HERE / "subs-cache"
CACHE.mkdir(exist_ok=True)
LOG = []
RATE_SLEEP = 0.18

DDL = [
    """CREATE TABLE IF NOT EXISTS fixture_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS captures (capture_id TEXT PRIMARY KEY, target_plan_id TEXT NOT NULL, target_plan_digest TEXT NOT NULL, target_plan_schema_version INTEGER NOT NULL, captured_at_utc TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS body_blobs (body_id INTEGER PRIMARY KEY, body_sha256 TEXT NOT NULL UNIQUE, byte_size INTEGER NOT NULL CHECK (byte_size >= 0), storage_codec TEXT NOT NULL CHECK (storage_codec = 'zstd'), stored_sha256 TEXT NOT NULL, stored_byte_size INTEGER NOT NULL CHECK (stored_byte_size >= 0), compressed_body BLOB NOT NULL, CHECK (length(body_sha256) = 64 AND body_sha256 NOT GLOB '*[^0-9a-f]*'), CHECK (length(stored_sha256) = 64 AND stored_sha256 NOT GLOB '*[^0-9a-f]*'), CHECK (length(compressed_body) = stored_byte_size), UNIQUE (body_sha256, byte_size))""",
    """CREATE TABLE IF NOT EXISTS cases (capture_id TEXT NOT NULL, target_id TEXT NOT NULL, inventory_entry_id TEXT, selection_source TEXT NOT NULL CHECK (selection_source IN ('planned_source', 'inventory_index', 'fixture_lazy_index')), index_sha256 TEXT, accession TEXT NOT NULL, form TEXT NOT NULL, request_id TEXT NOT NULL, target_role TEXT NOT NULL, target_type TEXT NOT NULL, source_origin TEXT NOT NULL CHECK (source_origin IN ('inventory_index', 'catalog_direct')), retrieval_mode TEXT NOT NULL CHECK (retrieval_mode IN ('direct_url', 'bundle_sequence', 'bundle_scan')), target_url TEXT, sequence INTEGER, selected_filename TEXT NOT NULL CHECK (length(selected_filename) > 0), body_sha256 TEXT NOT NULL, byte_size INTEGER NOT NULL CHECK (byte_size >= 0), filing_date TEXT, report_date TEXT, PRIMARY KEY (capture_id, target_id))""",
]
CAPTURE_ID = "cap_deriv_pre2001_20261128"
FIELDS = ["cik", "fiscal_year", "stratum", "panel_user", "panel_ir",
          "panel_fx", "panel_cp", "status", "reason", "accession", "form",
          "filing_date", "report_date", "primary_filename",
          "primary_is_html", "byte_size", "body_sha256", "txt_url"]


def log(msg):
    LOG.append(msg)
    print(msg, flush=True)


def fetch(url, binary=False, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            time.sleep(RATE_SLEEP)
            return data if binary else data.decode("utf-8", "replace")
        except Exception as exc:
            last = exc
            time.sleep(2 * (i + 1))
    raise last


def submissions(cik):
    cache = CACHE / f"{cik:010d}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    data = fetch(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    cache.write_text(data)
    return json.loads(data)


def all_filings(cik, fy):
    """Yield (form, accession, filing_date, report_date, primary_doc)
    across the recent block + archive index files whose filing-date
    range can contain a 10-K for fiscal year fy (a FY filing is filed
    from mid-FY to ~FY+2 for late filers). Blocks outside the span
    are never fetched — the unfiltered walk cost minutes per CIK."""
    subs = submissions(cik)
    filings = subs.get("filings", {})
    blocks = [filings.get("recent", {})]
    span_lo, span_hi = f"{fy}-01-01", f"{fy + 2}-12-31"
    for f in filings.get("files", []):
        name = f.get("name")
        if not name:
            continue
        ffrom, fto = f.get("filingFrom", ""), f.get("filingTo", "")
        if ffrom and fto and (fto < span_lo or ffrom > span_hi):
            continue
        cache = CACHE / name
        try:
            if cache.exists():
                blocks.append(json.loads(cache.read_text()))
            else:
                data = fetch(f"https://data.sec.gov/submissions/{name}")
                cache.write_text(data)
                blocks.append(json.loads(data))
        except Exception as exc:
            log(f"cik {cik}: index {name} unreadable: {exc}")
    for b in blocks:
        n = len(b.get("accessionNumber", []))
        for i in range(n):
            yield (
                b["form"][i],
                b["accessionNumber"][i],
                b.get("filingDate", [""])[i],
                b.get("reportDate", [""])[i],
                b.get("primaryDocument", [""])[i],
            )


def resolve(cik, fy, claimed):
    lo = date(fy, 6, 1)
    hi = date(fy + 1, 5, 31)
    in_window, widened = [], []
    for form, acc, fdate, rdate, pdoc in all_filings(cik, fy):
        if form not in ("10-K", "10-K405") or not rdate:
            continue
        try:
            rd = date.fromisoformat(rdate)
        except ValueError:
            continue
        if lo <= rd <= hi:
            in_window.append((fdate, acc, form, rdate, pdoc))
        elif rd.year in (fy, fy + 1):
            widened.append((fdate, acc, form, rdate, pdoc))
    if in_window:
        in_window.sort()
        fdate, acc, form, rdate, pdoc = in_window[0]
        return acc, form, fdate, rdate, pdoc, ""
    # Widened fallback may not claim an accession an in-window row
    # already holds (FYE-transition overlap: one filing legitimately
    # in-window for FY, grabbed widened for FY+1 — the FY+1 row then
    # records the absence instead of duplicating the body).
    widened = [w for w in widened if w[1] not in claimed]
    if widened:
        widened.sort()
        fdate, acc, form, rdate, pdoc = widened[0]
        return acc, form, fdate, rdate, pdoc, "window_widened"
    return None, None, None, None, None, "no_10k_in_window"


def primary_of(txt_head):
    m = re.search(r"<TYPE>([^\n<]+)</DOCUMENT>\s*<SEQUENCE>[^\n]*\n(?:<ACT>.*\n)?<FILENAME>([^\n<]+)", txt_head)
    if m:
        return m.group(2).strip()
    m = re.search(r"<FILENAME>([^\n<]+)", txt_head)
    return m.group(1).strip() if m else ""


def load_manifest():
    rows = {}
    if MANIFEST.exists():
        for r in csv.DictReader(MANIFEST.open()):
            rows[(int(r["cik"]), int(r["fiscal_year"]))] = r
    return rows


def save_manifest(rows):
    tmp = MANIFEST.with_suffix(".tmp")
    with tmp.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for k in sorted(rows):
            w.writerow({f: rows[k].get(f, "") for f in FIELDS})
    tmp.replace(MANIFEST)


def store_body(con, zstd, raw):
    sha = hashlib.sha256(raw).hexdigest()
    comp = zstd.compress(raw)
    con.execute(
        "INSERT OR IGNORE INTO body_blobs (body_sha256, byte_size, storage_codec, stored_sha256, stored_byte_size, compressed_body) VALUES (?,?,?,?,?,?)",
        (sha, len(raw), "zstd", hashlib.sha256(comp).hexdigest(), len(comp), comp),
    )
    return sha


def rebuild_db(done_rows):
    """Rebuild fixture.sqlite from manifest rows + cached raw bodies."""
    import zstandard
    bodies = HERE / "bodies"
    tmp = HERE / "fixture.sqlite.tmp"
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(tmp)
    for stmt in DDL:
        con.execute(stmt)
    con.execute(
        "INSERT OR REPLACE INTO captures VALUES (?,?,?,?,datetime('now'))",
        (CAPTURE_ID, "dplan_deriv_pre2001", hashlib.sha256(
            (HERE / "pre2001-draw.csv").read_bytes() if (HERE / "pre2001-draw.csv").exists() else b"").hexdigest(), 2),
    )
    con.execute("INSERT OR REPLACE INTO fixture_meta VALUES ('store', 'derivative-user pre2001 capture')")
    n = 0
    for r in done_rows:
        raw_path = bodies / f"{r['body_sha256']}.txt"
        if not raw_path.exists():
            continue
        raw = raw_path.read_bytes()
        store_body(con, zstandard.ZstdCompressor(), raw)
        con.execute(
            "INSERT OR REPLACE INTO cases (capture_id, target_id, inventory_entry_id, selection_source, index_sha256, accession, form, request_id, target_role, target_type, source_origin, retrieval_mode, target_url, sequence, selected_filename, body_sha256, byte_size, filing_date, report_date) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (CAPTURE_ID, f"pre2001:{r['cik']}:{r['fiscal_year']}", None,
             "planned_source", None, r["accession"], r["form"],
             "primary:primary", "primary", "primary", "catalog_direct",
             "direct_url", r["txt_url"], None, r["accession"] + ".txt",
             r["body_sha256"], len(raw), r["filing_date"], r["report_date"]),
        )
        n += 1
    con.commit()
    con.close()
    tmp.replace(DB)
    return n


def pick_slice(draw_rows, n):
    by_year = {}
    for r in draw_rows:
        by_year.setdefault(int(r["fiscal_year"]), []).append(r)
    picked = []
    per = max(1, n // max(1, len(by_year)))
    for y in sorted(by_year):
        rows = sorted(by_year[y], key=lambda r: (r["stratum"], int(r["cik"])))
        seen, out = set(), []
        for r in rows:  # one per stratum first
            if r["stratum"] not in seen:
                out.append(r)
                seen.add(r["stratum"])
            if len(out) >= per:
                break
        for r in rows:  # fill by cik order
            if len(out) >= per:
                break
            if r not in out:
                out.append(r)
        picked.extend(out[:per])
    return picked[:n]


def main():
    try:
        import zstandard  # noqa: F401
    except ImportError:
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "zstandard"], check=False)
        try:
            import zstandard  # noqa: F401
        except ImportError:
            log("FATAL: zstandard unavailable on session and pip install failed")
            (HERE / "pre2001-progress.json").write_text(json.dumps({"fatal": "zstandard unavailable"}))
            return 1
    draw = list(csv.DictReader(DRAW.open()))
    targets = pick_slice(draw, SLICE_N) if MODE == "slice" else draw
    log(f"targets: {len(targets)} (mode={MODE}) of draw {len(draw)}")
    rows = load_manifest()
    bodies = HERE / "bodies"
    bodies.mkdir(exist_ok=True)
    # Cross-fire resume: if a prior fire's store was re-uploaded, restore
    # the raw bodies from it so rebuild_db keeps every captured case.
    if DB.exists() and not any(bodies.iterdir()):
        import zstandard
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        dctx = zstandard.ZstdDecompressor()
        n = 0
        for sha, comp in con.execute("SELECT body_sha256, compressed_body FROM body_blobs"):
            (bodies / f"{sha}.txt").write_bytes(dctx.decompress(comp))
            n += 1
        con.close()
        log(f"restored {n} bodies from re-uploaded store")
    done = 0
    claimed = {r["accession"] for r in rows.values()
               if r.get("status") == "captured" and r.get("accession")}
    for t in targets:
        cik, fy = int(t["cik"]), int(t["fiscal_year"])
        key = (cik, fy)
        prev = rows.get(key)
        if prev and prev.get("status") in ("captured", "missing"):
            continue
        row = {f: t.get(f, "") for f in FIELDS}
        try:
            acc, form, fdate, rdate, pdoc, note = resolve(cik, fy, claimed)
        except Exception as exc:
            row.update(status="failed", reason=f"resolve: {type(exc).__name__}: {exc}")
            rows[key] = row
            save_manifest(rows)
            continue
        if acc is None:
            row.update(status="missing", reason=note)
            rows[key] = row
            save_manifest(rows)
            log(f"{cik} FY{fy}: MISSING {note}")
            continue
        acc_nodash = acc.replace("-", "")
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc_nodash}/{acc}.txt"
        try:
            raw = fetch(url, binary=True)
        except Exception as exc:
            row.update(status="missing", reason=f"no_txt_envelope: {type(exc).__name__}: {exc}",
                       accession=acc, form=form, filing_date=fdate, report_date=rdate, txt_url=url)
            rows[key] = row
            save_manifest(rows)
            log(f"{cik} FY{fy}: MISSING no_txt_envelope ({acc})")
            continue
        head = raw[:6000].decode("utf-8", "replace")
        if acc not in head and "<SEC-DOCUMENT>" not in head:
            row.update(status="failed", reason="txt_envelope_unverified",
                       accession=acc, form=form, filing_date=fdate, report_date=rdate, txt_url=url)
            rows[key] = row
            save_manifest(rows)
            log(f"{cik} FY{fy}: FAILED envelope unverified ({acc})")
            continue
        claimed.add(acc)
        sha = hashlib.sha256(raw).hexdigest()
        (bodies / f"{sha}.txt").write_bytes(raw)
        prim = primary_of(head) or pdoc or ""
        row.update(status="captured", reason=note, accession=acc, form=form,
                   filing_date=fdate, report_date=rdate, primary_filename=prim,
                   primary_is_html="1" if prim.lower().endswith((".htm", ".html")) else "0",
                   byte_size=len(raw), body_sha256=sha, txt_url=url)
        rows[key] = row
        save_manifest(rows)
        done += 1
        log(f"{cik} FY{fy}: captured {acc} {len(raw)} bytes")
        if done % 10 == 0:
            captured = [r for r in rows.values() if r.get("status") == "captured"]
            nstored = rebuild_db(captured)
            PROGRESS.write_text(json.dumps({"stored_cases": nstored, "manifest_rows": len(rows)}, indent=1))
    captured = [r for r in rows.values() if r.get("status") == "captured"]
    nstored = rebuild_db(captured)
    counts = {}
    for r in rows.values():
        counts[r.get("status", "?")] = counts.get(r.get("status", "?"), 0) + 1
    PROGRESS.write_text(json.dumps({"stored_cases": nstored, "manifest_rows": len(rows), "status_counts": counts}, indent=1))
    (HERE / "pre2001-capture-log.txt").write_text("\n".join(LOG))
    log(f"DONE stored={nstored} counts={counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
