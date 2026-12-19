#!/usr/bin/env python3
"""Broker, fetch, and text primitives for the staging extractor.

Also carries the census and subject-resolution legs, whose
resolution machinery rides the supplier repo's acquisition
record leg; stage_extract.py carries the document legs.
"""

import html
import json
import os
import re
import time
import urllib.error
from pathlib import Path

from edgar_sec.domain.identity import AccessionNumber
from edgar_sec.domain.sec_urls import (
    historical_submissions_url,
    submissions_url,
)
from edgar_sec.engine.submissions.filings import (
    dedupe_filings,
    normalize_submission_files,
    zip_filing_arrays,
)

BROKER_SOCKET = os.environ.get(
    "EFTS_BROKER_SOCKET", str(Path.home() / "venue-broker" / "broker.sock")
)

_SCRIPT_STYLE_RE = re.compile(r"(?is)<(script|style)[^>]*>.*?</\1>")
_TAG_RE = re.compile(r"(?s)<[^>]+>")
_WS_RE = re.compile(r"[ \t]+")
_FILER_CIK_RE = re.compile(r"\(Filer\).{0,800}?CIK:\s*(?:<[^>]+>\s*)*0*(\d+)", re.S)
_CIK_RE = re.compile(r"CIK:\s*(?:<[^>]+>\s*)*0*(\d+)")
_CENTRAL_INDEX_KEY_RE = re.compile(r"CENTRAL INDEX KEY:\s*(\d+)")

_BROKER_CLIENT = None


def _broker():
    global _BROKER_CLIENT
    if _BROKER_CLIENT is None:
        from edgar_sec.infra.broker.broker_client import SecBrokerClient

        _BROKER_CLIENT = SecBrokerClient(BROKER_SOCKET)
    return _BROKER_CLIENT


def fetch(url, binary=False):
    """One fetch through the broker. The broker's client retries
    throttles, 5xx and network errors internally; a 403/429 that
    survives is a wall event, retried here to the bound of 10."""
    wall_tries = 0
    tries = 0
    while True:
        res = _broker().fetch(url)
        if res.get("status") == "ok":
            data = res["payload"]
            return data if binary else data.decode("utf-8", "replace")
        code = res.get("status_code")
        if code in (403, 429):
            wall_tries += 1
            if wall_tries > 10:
                raise urllib.error.HTTPError(
                    url, code, res.get("error") or "broker fetch failed", None, None
                )
            continue
        if code is not None:
            raise urllib.error.HTTPError(
                url, code, res.get("error") or "broker fetch failed", None, None
            )
        tries += 1
        if tries >= 4:
            raise RuntimeError(f"broker fetch failed: {res.get('error')}")
        time.sleep(1)


def fetch_json(url):
    return json.loads(fetch(url))


def to_text(raw):
    t = _SCRIPT_STYLE_RE.sub(" ", raw)
    t = _TAG_RE.sub(" ", t)
    t = html.unescape(t)
    return _WS_RE.sub(" ", t)


def patterns(battery):
    pats = []

    def walk(x):
        if isinstance(x, str):
            pats.append(x)
        elif isinstance(x, list):
            for i in x:
                walk(i)
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)

    for key in ("context_terms", "instrument_patterns", "named_lists"):
        if key in battery:
            walk(battery[key])
    out = []
    for p in pats:
        if len(p) > 1500 or len(p) < 2:
            continue
        try:
            out.append(re.compile(p, re.I))
        except re.error:
            out.append(re.compile(re.escape(p), re.I))
    return out


def dashed(acc):
    """The hyphenated accession, through the vendored identity type."""
    return AccessionNumber.from_any(str(acc)).raw


def census_rows(cik):
    """The filer's own submissions record entire, through the
    acquisition record leg: canonical filing records deduplicated
    first-wins on the accession. Returns (rows, anomalies)."""
    cik_padded = f"{int(cik):010d}"
    anomalies = []
    url = submissions_url(cik_padded)
    payload = fetch_json(url)
    filings = payload.get("filings", {})
    records = zip_filing_arrays(
        filings.get("recent", {}), "recent", url, anomalies, cik_padded
    )
    for desc in normalize_submission_files(filings.get("files"), anomalies):
        name = desc.get("name")
        if not name:
            continue
        hist = fetch_json(historical_submissions_url(name))
        records += zip_filing_arrays(hist, "historical", name, anomalies, cik_padded)
    records, _dups = dedupe_filings(records, anomalies, cik_padded)
    rows = []
    for r in records:
        raw_acc = (r.get("accession_number") or "").strip()
        try:
            acc_d = AccessionNumber.from_any(raw_acc).raw
        except Exception:
            acc_d = raw_acc
        rows.append(
            {
                "accessionNumber": acc_d,
                "primaryDocument": r.get("primary_document") or "",
                "form": r.get("form") or "",
                "filingDate": r.get("filing_date") or "",
                "reportDate": r.get("report_date") or "",
                "_archive_url": r.get("archive_url"),
            }
        )
    return rows, anomalies


def _anomaly_face(anomalies):
    if not anomalies:
        return None
    codes = {}
    for a in anomalies:
        codes[a["code"]] = codes.get(a["code"], 0) + 1
    return (
        f"acquisition census anomalies: {len(anomalies)} "
        f"({', '.join(f'{k} x{v}' for k, v in sorted(codes.items()))})"
    )


def census(cik, acc_dashed):
    """The record row carrying the dashed accession, or None, with
    the census's anomaly face."""
    rows, anomalies = census_rows(cik)
    for row in rows:
        if row["accessionNumber"] == acc_dashed:
            return row, anomalies
    return None, anomalies


def subject_via_header(key_cik, acc_nodash, detail):
    """Resolve the registrant CIK through the filing's own generated
    faces under the key CIK (the filing-agent-prefix case). Route B
    first (index Filer block), then Route A (submission header)."""
    base = f"https://www.sec.gov/Archives/edgar/data/{int(key_cik)}/{acc_nodash}"
    try:
        idx = fetch_json(f"{base}/index.json")
    except Exception as e:
        detail.append(f"index.json under key CIK failed: {str(e)[:100]}")
        return None
    names = [it["name"] for it in idx["directory"]["item"]]
    acc_d = dashed(acc_nodash)
    page_names = [f"{acc_d}-index.html", f"{acc_d}-index.htm"]
    page_names += [
        nm
        for nm in names
        if nm.endswith(("-index.html", "-index.htm")) and nm not in page_names
    ]
    for nm in page_names:
        if nm not in names:
            continue
        try:
            page = fetch(f"{base}/{nm}")
        except Exception as e:
            detail.append(f"index page {nm}: {str(e)[:80]}")
            continue
        m = _FILER_CIK_RE.search(page)
        if m is None:
            m = _CIK_RE.search(page)
        if m is not None:
            detail.append(f"subject from index page {nm} Filer block")
            return m.group(1)
        detail.append(f"index page {nm}: no CIK parsed")
    cands = [f"{acc_d}.txt", f"{acc_d}.txt"]
    cands = [f"{acc_d}.txt", f"{acc_nodash}.txt"]
    cands += [
        nm
        for nm in names
        if nm.endswith(".txt") and acc_nodash in nm.replace("-", "") and nm not in cands
    ]
    for nm in cands:
        if nm not in names:
            continue
        try:
            head = fetch(f"{base}/{nm}")[:200000]
        except Exception as e:
            detail.append(f"submission text {nm}: {str(e)[:80]}")
            continue
        m = _CENTRAL_INDEX_KEY_RE.search(head)
        if m is not None:
            detail.append(f"subject from submission text {nm} header")
            return m.group(1)
        detail.append(f"submission text {nm}: no CENTRAL INDEX KEY parsed")
    return None


def resolve(cik, acc_nodash):
    """Accession resolution leg: returns (subject_cik, record_row,
    route, detail). The census on both the key CIK's and the resolved
    subject's record is the acquisition record leg."""
    acc_d = dashed(acc_nodash)
    detail = []
    row, anomalies = census(cik, acc_d)
    face = _anomaly_face(anomalies)
    if face:
        detail.append(face)
    if row is not None:
        return str(int(cik)), row, "own-record", detail
    detail.append("accession in no row of the key CIK's submissions record")
    subject = subject_via_header(cik, acc_nodash, detail)
    if subject is not None:
        row, anomalies = census(subject, acc_d)
        face = _anomaly_face(anomalies)
        if face:
            detail.append(face)
        if row is not None:
            return (
                str(int(subject)),
                row,
                "subject-record via filing index/header",
                detail,
            )
        detail.append(f"accession in no row of resolved subject {subject}'s record")
    return None, None, "unresolved", detail
