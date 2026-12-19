#!/usr/bin/env python3
"""Lane13 gold staging extraction: document and derivation legs.

The full spec stands in this directory's README.md; the broker,
fetch, census, and subject-resolution legs live in
stage_extract_base.py.
"""

import json
import os
import re
from pathlib import Path

from edgar_sec.domain.document.path_facts import (
    PLACEHOLDER_PRIMARY_FILENAMES,
)
from edgar_sec.domain.document_inventory.models import (
    IndexPageInput,
    ParsedIndexPage,
)
from edgar_sec.domain.identity import AccessionNumber
from edgar_sec.domain.sec_urls import archives_url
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
from edgar_sec.pipelines.document_acquisition.execution.index_selection import (
    select_index_entry,
)

from stage_extract_base import (
    _anomaly_face,
    census_rows,
    fetch,
    patterns,
    resolve,
    to_text,
)

_SELF = Path(__file__).resolve()
HERE = _SELF.parent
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

_COVER_YEAR_RES = tuple(
    re.compile(p, re.I)
    for p in (
        r"fiscal year ended[^0-9]{0,80}?(\d{4})",
        r"for the year ended[^0-9]{0,40}?(\d{4})",
        r"year ended[^0-9]{0,40}?(\d{4})",
    )
)


def _year(datestr):
    if datestr and len(datestr) >= 4 and datestr[:4].isdigit():
        return int(datestr[:4])
    return None


def is_annual(form):
    f = (form or "").upper()
    return f.startswith("10-K") or f.startswith("10KSB")


def is_amendment(form):
    f = (form or "").upper()
    return len(f) >= 2 and f[-2] == chr(47) and f[-1] == "A"


def cover_year(text, fy):
    """The fiscal-year-ended year read from the document's own cover,
    or None. Candidate years are validated reference-year-relative:
    only a year inside [fy - 15, fy + 20] can be read as the cover's."""
    head = text[:9000]
    for pat in _COVER_YEAR_RES:
        m = pat.search(head)
        if m:
            y = int(m.group(1))
            if fy - 15 <= y <= fy + 20:
                return y
    return None


def has_surface(text):
    low = text.lower()
    return any(t in low for t in SURFACE_TERMS)


def _bundle_text(subject, row, detail, sequence=None):
    """Fetch the complete submission text once and select the primary
    document inside it with the acquisition streaming machinery:
    by SGML <TYPE> (bundle_scan) or by sequence (bundle_sequence)."""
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
    (doc_name, pin_source, text); every route taken is in detail."""
    acc_d = row["accessionNumber"]
    acc = acc_d.replace("-", "")
    form = row["form"]
    doc = (row["primaryDocument"] or "").strip()
    stub = doc[1:] if doc.startswith(os.sep) else doc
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
    (subject_cik, row, route, doc, pin_source, text) or raises;
    selection and verification follow the README's spec section."""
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


def main():
    keys = json.loads((HERE / "keys.json").read_text())
    batteries = {}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        batteries[cls] = patterns(json.loads((HERE / f"{cls}.json").read_text()))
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
            with open(Path(OUT) / f"{cik}_{year}.txt", "w") as fh:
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
    with open(Path(OUT) / "stage-report.json", "w") as fh:
        fh.write(json.dumps(report, indent=1))
    with open(Path(OUT) / "counts.json", "w") as fh:
        fh.write(json.dumps(counts, indent=1))
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
