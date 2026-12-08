#!/usr/bin/env python3
"""Lane13 gold staging extraction — acquisition re-route form (2026-12-06).

Owner ruling (2026-12-06, relayed through the coordinator seat): the
resolution leg rides the edgar acquisition system — the machinery in
edgar-sec that resolves a filer and period to the filing and its
documents — instead of a bespoke submissions-record walk. The
hand-rolled legs rediscovered acquisition's edge cases one batch at a
time (the reportDate-year pairing; the filing-index fallback 404s on
the 1996/1997 filings). The period-of-report acceptance rule stands
as ruled (it is the selection semantics); what changes is the
machinery the resolution leg rides.

The acquisition surfaces consumed, all vendored verbatim from the
edgar-sec tree into the job's pkg.tar.gz (fingerprints in
pkg-manifest.json; the capture legs' exposure form):

- Record leg: edgar_sec.engine.submissions.filings —
  zip_filing_arrays / normalize_submission_files / dedupe_filings,
  the normalization core the metadata_sync pipeline runs to build
  submission_metadata. The filer's own record entire (recent + every
  historical file) is zipped into canonical filing records and
  deduplicated first-wins on the accession, disagreements reported
  as anomalies, never silently dropped.
- Document leg: the document_acquisition pipeline's pinned selection
  policy. A usable record primaryDocument is the submitted_primary
  pin (direct fetch). A placeholder primary (the PLACEHOLDER_PRIMARY_
  FILENAMES set) takes the record leg's constructed accession-
  qualified direct URL (build_archive_url, inside zip_filing_arrays'
  archive_url). No usable primary on a pre-2000 filing takes
  bundle_scan — the complete submission text fetched once, the one
  sub-document whose SGML <TYPE> matches the form selected by
  edgar_sec.engine.document.unpacking.streaming — no index page is
  fetched, because pre-2000 indexes carry no further selection
  evidence; this is the route that closes the era index-fallback
  404s. Otherwise exact_form_with_lazy_index: the accession's
  -index.html parsed by edgar_sec.engine.index_pages.parser and the
  primary selected by edgar_sec.pipelines.document_acquisition.
  execution.index_selection.select_index_entry; a bundle_sequence
  selection is extracted from the bundle by sequence with the same
  streaming machinery.
- Exhibit leg: EX-13 documents enumerated by
  edgar_sec.engine.index_pages.enumeration.enumerate_index_targets
  over the parsed index page.
- Identity: edgar_sec.domain.identity.AccessionNumber is the one
  accession form; URLs are edgar_sec.domain.sec_urls'.

Named residual: the subject route for a filing-agent-prefix accession
(the filing's documents stand only under the registrant's directory)
still reads the registrant CIK from the filing's own faces (index
Filer block; complete-submission header CENTRAL INDEX KEY). No
acquisition surface names a registrant CIK from an accession — edgar
resolves subjects through its catalog dataset, which the staging job
does not carry. The route's output feeds the acquisition census on
the subject's own record, which is where its resolution lands.

The derivation leg (the period-of-report cure, with the accession-route
cure of 2026-12-07): for a key carrying only (cik, fiscal_year), the
acceptance rule keys on the PERIOD OF REPORT — the fiscal period the
filing covers — not on calendar-year equality with the reportDate. The
cured leg censuses the filer's own record entire through the
acquisition record leg, takes the annual family as filed, and selects
in tiers: (A) the period of report ends in the keyed fiscal year; (B)
the period field stands blank on the record, with filingDate in the
fiscal year or the year after; (C) the period pairing stands shifted a
year either side, with filingDate in the fiscal year or the year
after. Within a tier, originals stand before amendments and the first
candidate whose body carries a financial-statements surface governs
(the t111 rule: an amendment shell yields to the original annual).
Tiers B and C are verified on the candidate's own cover: the
fiscal-year-ended year read from the cover must equal the keyed fiscal
year — a candidate whose cover year cannot be read is not accepted on
surface alone (the cover-unverified acceptance form is struck). A
tier-A candidate whose document leg fails steps only within tier A —
same period of report, period-safe; when every tier-A candidate's
document leg has failed the key fails with a named error: the walk
never steps from a failed governing candidate to a different-period
candidate. Year validation is reference-year-relative
only: candidate rows anchor within [fiscal year - 15, fiscal year +
20]; no fixed calendar lock and no century-form filtering enters the
derivation.

Every fetch routes through the host-local SecBroker. Counting form
(unchanged): every battery term regex from the class JSONs
(context_terms + instrument_patterns + named_lists, flattened),
patterns longer than 1500 chars excluded, case-insensitive;
total_hits = deriv-stem + hedg-stem occurrences. Outputs land in
$VENUE_OUTPUT_DIR (default: cwd): per-key .txt, counts.json,
stage-report.json.
"""

import html
import json
import os
import re
import time
import urllib.error
from pathlib import Path

from edgar_sec.domain.document.path_facts import (
    PLACEHOLDER_PRIMARY_FILENAMES,
)
from edgar_sec.domain.document_inventory.models import (
    IndexPageInput,
    ParsedIndexPage,
)
from edgar_sec.domain.identity import AccessionNumber
from edgar_sec.domain.sec_urls import (
    archives_url,
    historical_submissions_url,
    submissions_url,
)
from edgar_sec.engine.document.unpacking.streaming import (
    BundleExtraction,
    extract_bundle_document_by_type,
    extract_bundle_sequence,
)
from edgar_sec.engine.index_pages.enumeration import (
    TargetIntent,
    enumerate_index_targets,
)
from edgar_sec.engine.index_pages.parser import parse_html_index
from edgar_sec.engine.submissions.filings import (
    dedupe_filings,
    normalize_submission_files,
    zip_filing_arrays,
)
from edgar_sec.pipelines.document_acquisition.execution.index_selection import (
    select_index_entry,
)

HERE = Path(__file__).resolve().parent
BROKER_SOCKET = os.environ.get(
    "EFTS_BROKER_SOCKET", "/home/agent/venue-broker/broker.sock"
)
OUT = os.environ.get("VENUE_OUTPUT_DIR", ".")
BATTERY_VERSION = "2026-11-28 (excl. >1500-char patterns)"
NGRAMS = [
    "deriv",
    "hedg",
    "swap",
    "fair value",
    "notional",
    "credit default",
    "credit derivative",
    "credit-linked",
    "total return swap",
    "equity swap",
    "equity forward",
    "capped call",
    "accelerated share repurchase",
    "warrant",
    "convertible",
    "forward contract",
    "option contract",
    "does not use derivative",
    "no derivative",
    "not designated as hedging",
]
SURFACE_TERMS = (
    "balance sheet",
    "statements of operations",
    "statement of operations",
    "statements of income",
    "statement of income",
    "statements of cash flows",
    "statement of cash flows",
    "financial statements",
)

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
    survives is a wall event — retried here to the converted form's
    bound of 10, counted, with no in-job sleeps (the broker's rate
    limiter is the only pacing point)."""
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
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = html.unescape(t)
    return re.sub(r"[ \t]+", " ", t)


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
    """The hyphenated accession, through edgar's identity type."""
    return AccessionNumber.from_any(str(acc)).raw


def census_rows(cik):
    """The filer's own submissions record entire, through the
    acquisition record leg (engine.submissions): the recent block
    plus every historical file the record names, zipped into
    canonical filing records and deduplicated first-wins on the
    accession. Returns (rows, anomalies); rows carry the extractor's
    field shape over the canonical record, plus the record leg's own
    derived archive_url for the primary document."""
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
    faces under the key CIK (the filing-agent-prefix case: the index
    faces are served under the key CIK while the filing's documents
    stand only under the subject's directory). Route B first: the
    filing index page's Filer block names the registrant CIK. Route
    A: the complete submission text's header (CENTRAL INDEX KEY),
    trying every listed .txt candidate — a candidate that does not
    stand under the key path is skipped, never fatal. Every attempt
    is recorded in detail. Named residual of the acquisition
    re-route: no acquisition surface names a registrant CIK from an
    accession (edgar resolves subjects through its catalog dataset,
    which the staging job does not carry); this route's output feeds
    the acquisition census on the subject's own record."""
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
        m = re.search(r"\(Filer\).{0,800}?CIK:\s*(?:<[^>]+>\s*)*0*(\d+)", page, re.S)
        if m is None:
            m = re.search(r"CIK:\s*(?:<[^>]+>\s*)*0*(\d+)", page)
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
        m = re.search(r"CENTRAL INDEX KEY:\s*(\d+)", head)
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


def _year(datestr):
    if datestr and len(datestr) >= 4 and datestr[:4].isdigit():
        return int(datestr[:4])
    return None


def is_annual(form):
    f = (form or "").upper()
    return f.startswith("10-K") or f.startswith("10KSB")


def is_amendment(form):
    return (form or "").upper().endswith("/A")


def cover_year(text, fy):
    """The fiscal-year-ended year read from the document's own cover,
    or None. Candidate years are validated reference-year-relative:
    only a year inside [fy - 15, fy + 20] can be read as the cover's
    year."""
    head = text[:9000]
    for pat in (
        r"fiscal year ended[^0-9]{0,80}?(\d{4})",
        r"for the year ended[^0-9]{0,40}?(\d{4})",
        r"year ended[^0-9]{0,40}?(\d{4})",
    ):
        m = re.search(pat, head, re.I)
        if m:
            y = int(m.group(1))
            if fy - 15 <= y <= fy + 20:
                return y
    return None


def has_surface(text):
    low = text.lower()
    return any(t in low for t in SURFACE_TERMS)


def _bundle_text(subject, row, detail, sequence=None):
    """Fetch the filing's complete submission text once and select
    the primary document inside it with the acquisition streaming
    machinery: by SGML <TYPE> matching the record form (bundle_scan),
    or by the lazy-index selection's sequence (bundle_sequence).
    Returns the selected document's text."""
    acc_d = row["accessionNumber"]
    acc = acc_d.replace("-", "")
    raw = fetch(archives_url(subject, acc, f"{acc_d}.txt"), binary=True)
    src = Path(OUT) / f".bundle-{acc}.txt"
    dst = Path(OUT) / f".bundle-{acc}.sel"
    src.write_bytes(raw)
    try:
        if sequence is not None:
            res = extract_bundle_sequence(src, sequence, dst)
        else:
            res = extract_bundle_document_by_type(src, row["form"], dst)
        if not isinstance(res, BundleExtraction):
            raise RuntimeError(
                f"bundle selection failed for {acc_d}: {res.code} "
                f"(matching sequences: {res.matching_sequences})"
            )
        detail.append(
            f"bundle selection: {res.selected.filename} "
            f"(type {res.selected.document_type}, sequence "
            f"{res.selected.sequence}) of {res.document_count} documents"
        )
        return to_text(dst.read_bytes().decode("utf-8", "replace"))
    finally:
        src.unlink(missing_ok=True)
        dst.unlink(missing_ok=True)


def fetch_primary(subject, row, detail):
    """Acquire the candidate row's primary document text through the
    document_acquisition pipeline's pinned selection policy. Returns
    (doc_name, pin_source, text); every route taken is recorded in
    detail. The routes, in the policy's order: submitted_primary (a
    usable record primaryDocument, fetched direct); the record leg's
    constructed accession-qualified direct URL for a placeholder
    primary; bundle_scan for a pre-2000 filing with no usable primary
    (no index page is fetched — era indexes carry no further
    selection evidence, and the generated index faces are the 404
    face this route closes); exact_form_with_lazy_index otherwise
    (the -index.html parsed by the repo's index parser, the primary
    selected by select_index_entry, a bundle_sequence selection
    extracted from the complete submission text by sequence)."""
    acc_d = row["accessionNumber"]
    acc = acc_d.replace("-", "")
    form = row["form"]
    doc = (row["primaryDocument"] or "").strip()
    stub = doc[1:] if doc.startswith("/") else doc
    base = f"https://www.sec.gov/Archives/edgar/data/{int(subject)}/{acc}"
    if doc and stub not in PLACEHOLDER_PRIMARY_FILENAMES:
        return (
            doc,
            "acquisition submitted_primary: record primaryDocument pin",
            to_text(fetch(archives_url(subject, acc, doc))),
        )
    if doc and row.get("_archive_url"):
        try:
            body = fetch(row["_archive_url"])
            detail.append(
                f"placeholder primary {doc}: the record leg's "
                f"constructed accession-qualified URL stands"
            )
            return (
                stub,
                "acquisition constructed direct_url: placeholder "
                "primary, accession-qualified (record leg)",
                to_text(body),
            )
        except Exception as e:
            detail.append(
                f"placeholder primary {doc}: constructed URL failed "
                f"({str(e)[:80]}); the selection route follows"
            )
    filing_year = _year(row["filingDate"]) or _year(row["reportDate"])
    if filing_year is not None and filing_year < 2000:
        return (
            f"{acc_d}.txt",
            "acquisition bundle_scan: pre-2000 SGML type selection "
            "(no index page fetched)",
            _bundle_text(subject, row, detail),
        )
    index_url = f"{base}/{acc_d}-index.html"
    acc_obj = AccessionNumber.from_any(acc_d)
    outcome = parse_html_index(
        IndexPageInput(acc_obj, index_url, fetch(index_url, binary=True))
    )
    if not isinstance(outcome, ParsedIndexPage):
        raise RuntimeError(
            f"index page for {acc_d} not a parsed index page ({type(outcome).__name__})"
        )
    sel = select_index_entry(
        outcome, accession=acc_obj, expected_form=form, optional=False
    )
    detail.append(
        f"lazy-index selection for {acc_d}: result={sel.result}, "
        f"retrieval_mode={sel.retrieval_mode}, "
        f"error_code={sel.error_code}"
    )
    if sel.result != "selected" or sel.entry is None:
        raise RuntimeError(
            f"lazy-index selection {sel.result} ({sel.error_code}) "
            f"for {acc_d} form {form}"
        )
    if sel.retrieval_mode == "bundle_sequence":
        return (
            f"{acc_d}.txt",
            "acquisition bundle_sequence: lazy-index selection "
            "inside the complete submission text",
            _bundle_text(subject, row, detail, sequence=sel.entry.sequence),
        )
    return (
        sel.entry.filename,
        "acquisition exact_form_with_lazy_index: index selection",
        to_text(fetch(sel.selected_url)),
    )


def derive_annual(cik, fy, detail):
    """The year-derivation leg for accession-less keys. Returns
    (subject_cik, row, route, doc, pin_source, text) or raises.
    Selection order and verification are as documented in the module
    docstring; the record basis is the acquisition census entire;
    every attempt is recorded in detail."""
    rows, anomalies = census_rows(cik)
    face = _anomaly_face(anomalies)
    if face:
        detail.append(face)
    annual = []
    for r in rows:
        if not is_annual(r["form"]):
            continue
        years = {
            y for y in (_year(r["reportDate"]), _year(r["filingDate"])) if y is not None
        }
        if years and not any(fy - 15 <= y <= fy + 20 for y in years):
            continue
        annual.append(r)
    detail.append(
        f"census: {len(rows)} rows, {len(annual)} annual-family "
        f"rows inside the reference-year window"
    )

    def tier_of(r):
        rd, fd = _year(r["reportDate"]), _year(r["filingDate"])
        if rd == fy:
            return 0
        if rd is None and fd in (fy, fy + 1):
            return 1
        if rd in (fy - 1, fy + 1) and fd in (fy, fy + 1):
            return 2
        return None

    tiers = {0: [], 1: [], 2: []}
    for r in annual:
        t = tier_of(r)
        if t is not None:
            tiers[t].append(r)
    for t in tiers:
        tiers[t].sort(
            key=lambda r: (
                is_amendment(r["form"]),
                r["filingDate"],
                r["accessionNumber"],
            )
        )
    subject = str(int(cik))
    for t in (0, 1, 2):
        first_of_tier = None
        for r in tiers[t]:
            acc_d = r["accessionNumber"]
            try:
                doc, pin_source, text = fetch_primary(subject, r, detail)
            except Exception as e:
                detail.append(
                    f"candidate {acc_d} ({r['form']}): fetch failed: {str(e)[:80]}"
                )
                continue
            cy = cover_year(text, fy)
            surf = has_surface(text)
            detail.append(
                f"candidate {acc_d} ({r['form']}, period of report "
                f"{r['reportDate'] or 'blank'}, filed {r['filingDate']}): "
                f"cover_period_year={cy}, statements_surface={surf}"
            )
            if first_of_tier is None:
                first_of_tier = (r, doc, pin_source, text, cy, surf)
            if t == 0:
                if surf:
                    return (
                        subject,
                        r,
                        "derived: period of report ends in the keyed fiscal year",
                        doc,
                        pin_source,
                        text,
                        cy,
                    )
            else:
                if cy is not None and cy != fy:
                    detail.append(
                        f"candidate {acc_d}: cover period year "
                        f"{cy} != keyed fiscal year {fy}; "
                        f"rejected"
                    )
                    continue
                if surf and cy == fy:
                    return (
                        subject,
                        r,
                        "derived: period pairing "
                        "established on the cover (record period "
                        "field blank or shifted)",
                        doc,
                        pin_source,
                        text,
                        cy,
                    )
                if cy is None:
                    detail.append(
                        f"candidate {acc_d}: cover period year "
                        f"unreadable; rejected — a candidate "
                        f"whose cover year cannot be read is "
                        f"not accepted on surface alone"
                    )
        if t == 0 and first_of_tier is not None:
            r, doc, pin_source, text, cy, surf = first_of_tier
            detail.append(
                "period tier: no candidate carried a statements "
                "surface; the first annual whose period of "
                "report ends in the keyed fiscal year governs, "
                "surface absence named"
            )
            return (
                subject,
                r,
                "derived: period of report ends in the "
                "keyed fiscal year (surface absent, named)",
                doc,
                pin_source,
                text,
                cy,
            )
        if t == 0 and tiers[0]:
            raise RuntimeError(
                "every governing (period-tier) candidate's document leg "
                "failed; the key fails — the walk does not step from a "
                "failed governing candidate to a different-period "
                "candidate"
            )
    detail.append(
        "no annual candidate on the key CIK's own record inside the period tiers"
    )
    raise RuntimeError(
        "no annual filing whose period of report falls in the keyed "
        "fiscal year derivable on the filer's own submissions record "
        "(census entire; period tiers exhausted)"
    )


def _read_battery(cls):
    """The class battery extracts ride as flat Parquet datasets
    (object documents: key/value rows, containers as JSON text in
    the value column). The canonical dataset home is
    families/dataset.py; this script is staged standalone with the
    edgar package, so the read stands here in the same form."""
    import pyarrow.parquet as pq

    def restore(cell):
        if isinstance(cell, str) and cell[:1] in "[{":
            try:
                value = json.loads(cell)
            except ValueError:
                return cell
            if isinstance(value, (dict, list)):
                return value
        return cell

    rows = pq.read_table(HERE / f"{cls}.parquet").to_pylist()
    return {row["key"]: restore(row["value"]) for row in rows}


def main():
    keys = json.loads((HERE / "keys.json").read_text())
    batteries = {}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        batteries[cls] = patterns(_read_battery(cls))
    report, counts = [], []
    for k in keys:
        cik, year = str(k["cik"]), str(k["fiscal_year"])
        fy = int(year)
        entry = {"cik": cik, "fiscal_year": year, "ex13_documents": []}
        try:
            detail = []
            if k.get("accession"):
                acc = str(k["accession"]).replace("-", "")
                subject, row, route, detail = resolve(cik, acc)
                entry["resolution"] = route
                entry["subject_cik"] = subject
                if detail:
                    entry["resolution_detail"] = detail
                if row is None:
                    raise RuntimeError(
                        "accession resolved on no submissions record "
                        "(key CIK census + subject route exhausted)"
                    )
                doc, pin_source, text = fetch_primary(subject, row, detail)
                entry["cover_year"] = cover_year(text, fy)
            else:
                (subject, row, route, doc, pin_source, text, cy) = derive_annual(
                    cik, fy, detail
                )
                entry["resolution"] = route
                entry["subject_cik"] = subject
                entry["resolution_detail"] = detail
                entry["cover_year"] = cy
            acc_d = row["accessionNumber"]
            acc = acc_d.replace("-", "")
            entry.update(
                {
                    "accession": acc,
                    "resolved_accession": acc_d,
                    "record_form": row["form"],
                    "record_filing_date": row["filingDate"],
                    "record_report_date": row["reportDate"],
                    "primary_document": doc,
                    "pin_source": pin_source,
                }
            )
            base = f"https://www.sec.gov/Archives/edgar/data/{int(subject)}/{acc}"
            try:
                index_url = f"{base}/{acc_d}-index.html"
                outcome = parse_html_index(
                    IndexPageInput(
                        AccessionNumber.from_any(acc_d),
                        index_url,
                        fetch(index_url, binary=True),
                    )
                )
                if isinstance(outcome, ParsedIndexPage):
                    res = enumerate_index_targets(
                        outcome,
                        (
                            TargetIntent(
                                role="exhibit",
                                type="EX-13*",
                                optional=True,
                                request_id="ex13",
                            ),
                        ),
                    )
                    entry["ex13_documents"] = sorted(
                        {r.filename for r in res if r.target_url and r.filename}
                    )
            except Exception:
                pass
            entry["chars"] = len(text)
            entry["status"] = "ok"
            with open(os.path.join(OUT, f"{cik}_{year}.txt"), "w") as fh:
                fh.write(text)
            low = text.lower()
            c = {
                "cik": cik,
                "fiscal_year": year,
                "battery_version": BATTERY_VERSION,
                "ngram_counts": {n: low.count(n) for n in NGRAMS},
                "total_hits": low.count("deriv") + low.count("hedg"),
            }
            for cls, pats in batteries.items():
                c[f"{cls}_hits"] = sum(len(p.findall(text)) for p in pats)
            counts.append(c)
        except Exception as e:  # per-key error recorded, batch continues
            entry["status"] = f"error: {e}"
            counts.append({"cik": cik, "fiscal_year": year, "error": str(e)})
        report.append(entry)
    with open(os.path.join(OUT, "stage-report.json"), "w") as fh:
        json.dump(report, fh, indent=1)
    with open(os.path.join(OUT, "counts.json"), "w") as fh:
        json.dump(counts, fh, indent=1)
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
