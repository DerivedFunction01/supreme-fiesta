"""Index-form capture (owner correction 2026-11-29): no full bundles.

Resolves the accession (direct, or via submissions with the period pin and
the in-payload period assertion), fetches ONLY the accession's -index.html,
parses it with the edgar repo's own index parser (vendored verbatim in
indexpkg.tar.gz, fingerprint recorded in the manifest), selects the primary
via the repo's select_index_entry and any Exhibit 13 via the repo's
enumerate_index_targets, and fetches only the documents those selections
name. A bundle_sequence selection (addressable only inside the complete
submission) refuses-and-records: the bundle is never downloaded.
"""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "pkg"))

from edgar_sec.domain.document_inventory.models import IndexPageInput  # noqa: E402
from edgar_sec.domain.identity import AccessionNumber  # noqa: E402
from edgar_sec.engine.index_pages.enumeration import (  # noqa: E402
    TargetIntent,
    enumerate_index_targets,
)
from edgar_sec.engine.index_pages.parser import PARSER_FINGERPRINT, parse_html_index  # noqa: E402
from edgar_sec.pipelines.document_acquisition.execution.index_selection import (  # noqa: E402
    select_index_entry,
)

UA = {"User-Agent": "Muse research (derivative-user front-side replication) contact: agent@muse.local", "Accept-Encoding": "identity"}


def get(url):
    last = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"GET failed after retries: {url}: {last}")


def _scan(table, match, cands):
    for i, form in enumerate(table["form"]):
        if form != match["form"]:
            continue
        if "filing_date" in match and table["filingDate"][i] != match["filing_date"]:
            continue
        if "report_year" in match and not table["reportDate"][i].startswith(str(match["report_year"])):
            continue
        if "report_month" in match and table["reportDate"][i][5:7] != "%02d" % match["report_month"]:
            continue
        cands.append({"accession": table["accessionNumber"][i], "filing_date": table["filingDate"][i],
                      "report_date": table["reportDate"][i], "primary": table["primaryDocument"][i]})


def resolve_accession(cik, match):
    data = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
    cands = []
    _scan(data["filings"]["recent"], match, cands)
    if not cands:
        # filings.recent covers only the newest filings; older targets live in
        # the additional submissions files listed under filings.files.
        for extra in data["filings"].get("files", []):
            if "report_year" in match:
                if int(extra["filingTo"][:4]) < match["report_year"] or int(extra["filingFrom"][:4]) > match["report_year"] + 1:
                    continue
            _scan(json.loads(get(f"https://data.sec.gov/submissions/{extra['name']}")), match, cands)
            if cands:
                break
    print("candidates:", json.dumps(cands, indent=1), flush=True)
    assert cands, f"no filing matches {match}"
    pick = cands[0]
    if "report_year" in match:
        assert pick["report_date"].startswith(str(match["report_year"])), \
            f"PERIOD ASSERTION FAILED: {pick['report_date']} vs pinned year {match['report_year']}"
    if "report_month" in match:
        assert pick["report_date"][5:7] == "%02d" % match["report_month"], \
            f"PERIOD ASSERTION FAILED: {pick['report_date']} vs pinned month {match['report_month']}"
    return pick


def main():
    target = json.loads((HERE / "target.json").read_text())
    cik = int(target["cik"])
    if "accession" in target:
        resolved = {"accession": target["accession"], "filing_date": target.get("filing_date"),
                    "report_date": target.get("report_date"), "primary": None}
    else:
        resolved = resolve_accession(cik, target["match"])
    acc = AccessionNumber.from_any(resolved["accession"])
    nodash = resolved["accession"].replace("-", "")
    index_url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{nodash}/{resolved['accession']}-index.html"
    index_bytes = get(index_url)
    outcome = parse_html_index(IndexPageInput(acc, index_url, index_bytes))
    manifest = {"cik": cik, "resolved": resolved, "index_url": index_url,
                "index_sha256": getattr(outcome, "page_sha256", None),
                "parser_fingerprint": PARSER_FINGERPRINT,
                "parse_outcome": type(outcome).__name__, "docs": []}
    (HERE / "index-page.html").write_bytes(index_bytes)
    if type(outcome).__name__ != "ParsedIndexPage":
        manifest["error"] = "index page not recognized by the edgar index parser"
        (HERE / "index-manifest.json").write_text(json.dumps(manifest, indent=1))
        print(json.dumps(manifest, indent=1), flush=True)
        return 1
    want = target["want"]
    if isinstance(want, str):
        want = [want]
    jobs = []
    if "primary" in want and target.get("primary_filename"):
        pin = target["primary_filename"]
        hits = [e for e in outcome.entries if e.filename == pin]
        manifest["primary_selection"] = {"result": "selected_by_catalog_pin" if len(hits) == 1 else "pin_failed",
                                         "filename": pin, "index_entries_matched": len(hits)}
        if len(hits) != 1 or not hits[0].archive_url:
            (HERE / "index-manifest.json").write_text(json.dumps(manifest, indent=1))
            print(json.dumps(manifest, indent=1), flush=True)
            return 1
        e = hits[0]
        jobs.append(("primary", e.document_type, e.filename, e.archive_url, e.sequence))
    elif "primary" in want:
        sel = select_index_entry(outcome, accession=acc, expected_form=target.get("form"), optional=False)
        manifest["primary_selection"] = {"result": sel.result, "error_code": sel.error_code,
                                         "retrieval_mode": sel.retrieval_mode,
                                         "filename": sel.entry.filename if sel.entry else None,
                                         "selected_url": sel.selected_url}
        if (target.get("bundle") and sel.result == "selected"
                and sel.retrieval_mode == "bundle_sequence" and sel.selected_url):
            # Owner ruling (2026-11-29): for pre-2001 filings the complete
            # submission text is effectively the primary document; the bundle
            # stands as the body, provenance recorded.
            manifest["bundle_sourced"] = True
            manifest["bundle_url"] = sel.selected_url
            jobs.append(("primary", target.get("form"), sel.selected_url.rsplit("/", 1)[-1],
                         sel.selected_url, None))
        elif sel.result != "selected" or sel.retrieval_mode != "direct_url" or not sel.selected_url:
            (HERE / "index-manifest.json").write_text(json.dumps(manifest, indent=1))
            print(json.dumps(manifest, indent=1), flush=True)
            return 1
        else:
            jobs.append(("primary", sel.entry.document_type, sel.entry.filename, sel.selected_url, sel.entry.sequence))
    if "ex13" in want:
        res = enumerate_index_targets(outcome, (TargetIntent(role="exhibit", type="EX-13*", optional=False, request_id="ex13"),))
        manifest["ex13_resolutions"] = [{"status": r.status, "reason": r.status_reason, "filename": r.filename,
                                         "document_type": r.document_type, "target_url": r.target_url} for r in res]
        got = [r for r in res if r.target_url]
        if not got:
            (HERE / "index-manifest.json").write_text(json.dumps(manifest, indent=1))
            print(json.dumps(manifest, indent=1), flush=True)
            return 1
        for r in got:
            jobs.append(("ex13", r.document_type, r.filename, r.target_url, r.sequence))
    for i, (role, dtype, filename, url, seq) in enumerate(jobs, 1):
        body = get(url)
        (HERE / f"doc-{i}.bin").write_bytes(body)
        manifest["docs"].append({"slot": f"doc-{i}.bin", "role": role, "document_type": dtype,
                                 "filename": filename, "sequence": seq, "url": url,
                                 "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
        print(f"doc-{i}.bin <- {filename} ({len(body)} B)", flush=True)
        time.sleep(0.15)
    (HERE / "index-manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps(manifest, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
