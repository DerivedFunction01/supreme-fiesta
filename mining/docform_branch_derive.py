#!/usr/bin/env python3
"""A5 derivation pass — docform.branch flags (lane 03 machinery).

Populates the register's `docform.branch` context field
(register/FEATURES.md, v2.8 A5 / R-05) over the standing
decided stock from banked bodies — never by inference
from the register's own heads. Per filing:

- combined leg: the filing's registrant set carries
  more than one registrant — distinct CIKs across the
  SGML header's FILER blocks >= 2, or the textual form
  ("combined financial statements" in the body AND >= 2
  distinct CIK mentions in the first 60 KB);
- first-person leg: voice — >= 20 first-person plural
  tokens (we / our / us) in the normalized body text;
- position-evidence leg: the filing's position surface —
  any anchored position phrase fires (notional amount,
  aggregate notional, fair value of derivative
  instruments, derivative contracts outstanding,
  outstanding swap/forward/option/futures contracts).

branch = B1 if combined and first_person; B2 if
first_person and position_evidence; value one of
B1 / B2 / B1+B2 / none, per FEATURES.md.

Body sources: --store SQLITE (repeatable; fixture-store
schema: cases.accession joined to body_blobs, zstd) and
--filings-root DIR (repeatable; <cik>-fy<year> subdirs
with index-manifest.json naming the accession and the
primary document file). Scope: --knowns CSV decided
accessions. Output: JSONL, one row per decided accession
with a body found, plus a summary line count of decided
accessions with no banked body (named in the output's
companion list file --missing-out).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

import zstandard

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from mine_full import html_to_text  # noqa: E402

FILER_CIK = re.compile(r"CENTRAL INDEX KEY:\s*(\d+)", re.I)
CIK_MENTION = re.compile(r"\bCIK[:#\s]*?(\d{4,10})\b", re.I)
FIRST_PERSON = re.compile(r"\b(we|our|us)\b", re.I)
POSITION_RES = [
    re.compile(r"notional amounts?", re.I),
    re.compile(r"aggregate notional", re.I),
    re.compile(r"fair value of (the )?[a-z ]{0,30}derivative", re.I),
    re.compile(r"derivative[a-z ]{0,40}outstanding", re.I),
    re.compile(
        r"outstanding[a-z ]{0,40}(swap|forward|option|futures|cap|floor|collar)"
        r" contracts?", re.I),
]
FP_FLOOR = 20


def norm_accession(raw: str) -> str:
    return (raw or "").replace("-", "").strip()


def derive(body: bytes) -> dict:
    raw = body.decode("utf-8", errors="replace")
    head = raw[:200_000]
    filer_ciks = set(FILER_CIK.findall(head))
    combined_header = len(filer_ciks) >= 2
    text = html_to_text(raw)
    low = text.lower()
    head_text = low[:60_000]
    combined_text = (
        "combined financial statements" in low
        and len(set(CIK_MENTION.findall(raw[:60_000]))) >= 2
    )
    fp_count = len(FIRST_PERSON.findall(low))
    pos_fired = [i for i, rx in enumerate(POSITION_RES) if rx.search(low)]
    legs = {
        "combined": bool(combined_header or combined_text),
        "combined_header": bool(combined_header),
        "combined_text": bool(combined_text),
        "filer_ciks": len(filer_ciks),
        "first_person": fp_count >= FP_FLOOR,
        "first_person_tokens": fp_count,
        "position_evidence": bool(pos_fired),
        "position_patterns": pos_fired,
    }
    b1 = legs["combined"] and legs["first_person"]
    b2 = legs["first_person"] and legs["position_evidence"]
    legs["branch"] = (
        "B1+B2" if b1 and b2 else "B1" if b1 else "B2" if b2 else "none"
    )
    return legs


def bodies_from_store(path):
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    dctx = zstandard.ZstdDecompressor()
    seen = {}
    for acc, blob in con.execute(
        "SELECT c.accession, b.compressed_body FROM cases c "
        "JOIN body_blobs b ON b.body_sha256 = c.body_sha256"
    ):
        key = norm_accession(acc)
        if key and key not in seen:
            try:
                seen[key] = dctx.decompress(blob, max_output_size=1 << 28)
            except Exception:
                continue
    con.close()
    return seen


def bodies_from_filings_root(root):
    seen = {}
    for sub in sorted(Path(root).iterdir()):
        if not sub.is_dir():
            continue
        manifest_path = sub / "index-manifest.json"
        if not manifest_path.exists():
            continue
        try:
            manifest = json.loads(manifest_path.read_text())
        except Exception:
            continue
        acc = norm_accession(
            (manifest.get("resolved") or {}).get("accession") or ""
        )
        if not acc or acc in seen:
            continue
        primary = None
        for doc in manifest.get("docs") or []:
            if doc.get("role") == "primary" and doc.get("filename"):
                primary = sub / doc["filename"]
                break
        if primary is None or not primary.exists():
            files = [p for p in sub.iterdir()
                     if p.is_file() and p.name != "index-manifest.json"]
            if not files:
                continue
            primary = max(files, key=lambda p: p.stat().st_size)
        try:
            seen[acc] = primary.read_bytes()
        except Exception:
            continue
    return seen


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--store", action="append", default=[])
    ap.add_argument("--filings-root", action="append", default=[])
    ap.add_argument("--out-jsonl", required=True)
    ap.add_argument("--missing-out", required=True)
    args = ap.parse_args()

    decided = {}
    with open(args.knowns, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            acc = norm_accession(row["accession"])
            if acc:
                decided[acc] = {
                    "cik": row["cik"],
                    "fiscal_year": int(row["fiscal_year"]),
                }
    bodies = {}
    for store in args.store:
        for acc, body in bodies_from_store(store).items():
            bodies.setdefault(acc, body)
    for root in args.filings_root:
        for acc, body in bodies_from_filings_root(root).items():
            bodies.setdefault(acc, body)

    rows = []
    missing = []
    for acc in sorted(decided):
        body = bodies.get(acc)
        if body is None:
            missing.append(acc)
            continue
        legs = derive(body)
        rows.append({
            "accession": acc,
            "cik": decided[acc]["cik"],
            "fiscal_year": decided[acc]["fiscal_year"],
            "body_bytes": len(body),
            **legs,
        })
    with open(args.out_jsonl, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    Path(args.missing_out).write_text(
        json.dumps({"missing": missing, "count": len(missing)}, indent=1),
        encoding="utf-8")
    from collections import Counter
    print(json.dumps({
        "decided": len(decided),
        "derived": len(rows),
        "missing": len(missing),
        "branch_counts": dict(Counter(r["branch"] for r in rows)),
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
