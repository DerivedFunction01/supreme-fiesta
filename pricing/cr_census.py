#!/usr/bin/env python3
"""Lane 14 (CR cascade) pass-1 census over the 1,000 renderer 10-K fixtures.

VENUE FORM (pass of record): runs only as a venue-run local job
(derivative-cr-pass1-20261128, caller derivative-user:cr-pass1, local-main)
with fixture.sqlite + knowns.csv uploaded beside it in the run dir.
No local execution — the Muse VM run of this census was stopped
externally under the venue rule and is not a result.

For every fixture body: decompress, split raw HTML into <table> segments and
the remainder, strip both to text, and run the CR candidate pattern battery
(battery/cr.json forms converted to literal/python form + mined candidates)
plus false-friend counters and other-class specimen patterns.

Outputs JSON: counts per pattern (docs in prose / table / both, occurrences,
era split) and context snippets for manual classification.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser

import zstandard

DB = "fixture.sqlite"  # run-dir local copy (venue form); --db overrides
KNOWNS = "knowns.csv"   # register snapshot beside the script in the run dir


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag in ("p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_to_text(raw_html: str) -> str:
    parser = TextExtractor()
    try:
        parser.feed(raw_html)
    except Exception:
        pass
    return " ".join("".join(parser.parts).split())


TABLE_RE = re.compile(r"<table\b.*?</table\s*>", re.IGNORECASE | re.DOTALL)


def split_table_prose(raw: bytes) -> tuple[str, str]:
    text = raw.decode("utf-8", errors="replace")
    tables = TABLE_RE.findall(text)
    remainder = TABLE_RE.sub(" ", text)
    table_text = html_to_text(" ".join(tables)) if tables else ""
    prose_text = html_to_text(remainder)
    return prose_text, table_text


def era_of(report_date: str | None, filing_date: str | None) -> str:
    y = None
    if report_date:
        try:
            y = int(report_date[:4])
        except ValueError:
            y = None
    if y is None and filing_date:
        try:
            y = int(filing_date[:4]) - 1
        except ValueError:
            y = None
    if y is None:
        return "unknown"
    if y <= 2000:
        return "pre133"
    if y <= 2008:
        return "fas133"
    if y <= 2012:
        return "fas161"
    if y <= 2018:
        return "offsetting"
    return "asu2017"


CI = re.IGNORECASE

# id -> (regex, family)  family: battery_strict / battery_soft / mined / false_friend / other_class / scale
PATTERNS: dict[str, tuple[re.Pattern, str]] = {
    # --- battery strict context terms, literalised ---
    "cds_phrase": (re.compile(r"credit[-\s]default\s+swaps?", CI), "battery_strict"),
    "credit_default_bare": (re.compile(r"credit[-\s]default\b", CI), "battery_strict"),
    "credit_derivatives": (re.compile(r"credit[-\s]derivatives?", CI), "battery_strict"),
    "credit_linked_note": (re.compile(r"credit[-\s]linked\s+(?:notes?|bonds?|debentures?|securities|debt|loans?|borrowings?|senior\s+notes?)", CI), "battery_strict"),
    "credit_linked_bare": (re.compile(r"credit[-\s]linked\b", CI), "mined"),
    "basket_default": (re.compile(r"basket[-\s]default", CI), "battery_strict"),
    "first_to_default": (re.compile(r"first[-\s]to[-\s]default", CI), "battery_strict"),
    "nth_to_default": (re.compile(r"(?:nth|second|third|fourth|fifth)[-\s]to[-\s]default", CI), "mined"),
    "cdx": (re.compile(r"\bCDX\b"), "battery_strict"),
    "itraxx": (re.compile(r"iTraxx", CI), "battery_strict"),
    "markit_cdx": (re.compile(r"Markit\s+CDX", CI), "battery_strict"),
    "reference_entity": (re.compile(r"reference\s+(?:entity|entities|obligation|obligations)", CI), "battery_strict"),
    "protection_role": (re.compile(r"protection\s+(?:buyer|seller|sold|bought)", CI), "battery_strict"),
    "default_protection": (re.compile(r"default\s+protection", CI), "mined"),
    # --- battery instrument branch 2/3 literalised ---
    "credit_swap_bare": (re.compile(r"credit(?:[-\s]default)?\s+swaps?", CI), "battery_strict"),
    # --- battery soft context terms ---
    "credit_protection": (re.compile(r"credit[-\s]protection", CI), "battery_soft"),
    "total_return_swap": (re.compile(r"total[-\s]return\s+swaps?", CI), "battery_soft"),
    "total_return_bare": (re.compile(r"total[-\s]return\b", CI), "battery_soft"),
    "credit_index": (re.compile(r"credit\s+(?:index|indices)", CI), "battery_soft"),
    "credit_event": (re.compile(r"credit\s+events?", CI), "battery_soft"),
    "recovery_rate": (re.compile(r"recovery\s+rates?", CI), "battery_soft"),
    # --- mined candidates ---
    "cds_acronym": (re.compile(r"\bCDS\b"), "mined"),
    "cds_acronym_plural": (re.compile(r"\bCDSs\b"), "mined"),
    "single_name": (re.compile(r"single[-\s]name", CI), "mined"),
    "credit_tranche": (re.compile(r"credit\s+tranches?", CI), "mined"),
    "synthetic_cdo": (re.compile(r"synthetic\s+(?:CDO|collateral)", CI), "mined"),
    "cdo_phrase": (re.compile(r"collateralized\s+(?:debt|loan)\s+obligations?", CI), "mined_adjacent"),
    "default_swap_bare": (re.compile(r"default\s+swaps?", CI), "mined"),
    "credit_spread": (re.compile(r"credit\s+spreads?", CI), "ambiguous"),
    "lcds": (re.compile(r"\bLCDS\b"), "mined"),
    # --- false friends ---
    "ff_credit_facility": (re.compile(r"credit\s+facilit(?:y|ies)", CI), "false_friend"),
    "ff_letter_of_credit": (re.compile(r"letters?\s+of\s+credit", CI), "false_friend"),
    "ff_credit_agreement": (re.compile(r"credit\s+agreement", CI), "false_friend"),
    "ff_line_of_credit": (re.compile(r"lines?\s+of\s+credit", CI), "false_friend"),
    "ff_credit_risk": (re.compile(r"credit\s+risk", CI), "false_friend"),
    "ff_credit_rating": (re.compile(r"credit\s+ratings?", CI), "false_friend"),
    "ff_credit_loss": (re.compile(r"credit\s+loss(?:es)?", CI), "false_friend"),
    "ff_credit_quality": (re.compile(r"credit\s+quality", CI), "false_friend"),
    "ff_credit_card": (re.compile(r"credit\s+cards?", CI), "false_friend"),
    "ff_credit_union": (re.compile(r"credit\s+union", CI), "false_friend"),
    # --- other-class specimen hunting ---
    "oth_weather": (re.compile(r"weather\s+derivatives?", CI), "other_class"),
    "oth_inflation_swap": (re.compile(r"inflation\s+(?:swaps?|derivatives?|linked\s+swaps?)", CI), "other_class"),
    "oth_longevity": (re.compile(r"longevity\s+(?:swaps?|derivatives?)", CI), "other_class"),
    "oth_freight": (re.compile(r"freight\s+derivatives?", CI), "other_class"),
    "oth_variance_swap": (re.compile(r"variance\s+swaps?", CI), "other_class"),
    "oth_volatility_swap": (re.compile(r"volatility\s+swaps?", CI), "other_class"),
    "oth_emission": (re.compile(r"emission[s]?\s+(?:allowance\s+)?derivatives?", CI), "other_class"),
    "oth_dividend_swap": (re.compile(r"dividend\s+swaps?", CI), "other_class"),
    "oth_property_deriv": (re.compile(r"property\s+derivatives?", CI), "other_class"),
    "oth_cat": (re.compile(r"catastrophe\s+derivatives?", CI), "other_class"),
    # --- scale denominators ---
    "scale_credit_token": (re.compile(r"\bcredit\b", CI), "scale"),
    "scale_derivative_token": (re.compile(r"\bderivatives?\b", CI), "scale"),
}

POSITIVE_FAMILIES = {"battery_strict", "battery_soft", "mined", "mined_adjacent", "ambiguous", "other_class"}
SNIPPET_CAP_POSITIVE = 80   # max docs with snippets per positive pattern
SNIPPET_CAP_FF = 6          # false friends: a few exemplars only


def snippets(text: str, rx: re.Pattern, cap: int = 3, width: int = 230) -> list[str]:
    out = []
    for m in rx.finditer(text):
        s = max(0, m.start() - width)
        e = min(len(text), m.end() + width)
        out.append(text[s:e])
        if len(out) >= cap:
            break
    return out


def main() -> None:
    import argparse
    import csv as csv_mod
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB)
    ap.add_argument("--knowns", default=KNOWNS)
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()
    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, form, filing_date, report_date, selected_filename, body_sha256 FROM cases"
    ).fetchall()
    blobs = {}
    for sha, comp in con.execute("SELECT body_sha256, compressed_body FROM body_blobs"):
        blobs[sha] = comp
    dctx = zstandard.ZstdDecompressor()

    counts: dict[str, dict] = {}
    for pid, (rx, fam) in PATTERNS.items():
        counts[pid] = {
            "family": fam,
            "docs_prose": 0, "docs_table": 0, "docs_both": 0, "docs_any": 0,
            "occ_prose": 0, "occ_table": 0,
            "eras": Counter(),
        }
    snips: dict[str, list] = defaultdict(list)
    doc_eras: dict[str, str] = {}
    register_accessions = set()
    register_states = {}
    with open(args.knowns, newline="") as f:
        for row in csv_mod.DictReader(f):
            if row["risk_class"] == "cr":
                register_accessions.add(row["accession"])
                register_states[row["accession"]] = row["state"]
    register_check: dict[str, dict] = {}

    n = 0
    for case in cases:
        raw = dctx.decompress(blobs[case["body_sha256"]], max_output_size=64 * 1024 * 1024)
        prose, table = split_table_prose(raw)
        era = era_of(case["report_date"], case["filing_date"])
        doc_eras[case["accession"]] = era
        n += 1
        for pid, (rx, fam) in PATTERNS.items():
            mp = rx.findall(prose)
            mt = rx.findall(table)
            c = counts[pid]
            if mp:
                c["docs_prose"] += 1
                c["occ_prose"] += len(mp)
            if mt:
                c["docs_table"] += 1
                c["occ_table"] += len(mt)
            if mp and mt:
                c["docs_both"] += 1
            if mp or mt:
                c["docs_any"] += 1
                c["eras"][era] += 1
                if fam in POSITIVE_FAMILIES and len(snips[pid]) < SNIPPET_CAP_POSITIVE:
                    seg = prose if mp else table
                    snips[pid].append({
                        "accession": case["accession"], "form": case["form"],
                        "era": era, "report_date": case["report_date"],
                        "segment": "prose" if mp else "table",
                        "snippets": snippets(seg, rx),
                    })
                elif fam == "false_friend" and len(snips[pid]) < SNIPPET_CAP_FF:
                    seg = prose if mp else table
                    snips[pid].append({
                        "accession": case["accession"], "form": case["form"],
                        "era": era, "report_date": case["report_date"],
                        "segment": "prose" if mp else "table",
                        "snippets": snippets(seg, rx, cap=1),
                    })
        if case["accession"] in register_accessions:
            hits = {}
            for pid, (rx, fam) in PATTERNS.items():
                if fam in ("battery_strict", "battery_soft", "mined"):
                    k = len(rx.findall(prose)) + len(rx.findall(table))
                    if k:
                        hits[pid] = k
            register_check[case["accession"]] = hits
        if n % 200 == 0:
            print(f"...{n} docs", file=sys.stderr)

    for c in counts.values():
        c["eras"] = dict(c["eras"])
    import os
    with open(os.path.join(args.outdir, "cr_census_counts.json"), "w") as f:
        json.dump({"n_docs": n, "counts": counts, "doc_eras": doc_eras,
                   "register_check": register_check,
                   "register_states": register_states}, f, indent=1)
    with open(os.path.join(args.outdir, "cr_census_snippets.json"), "w") as f:
        json.dump(dict(snips), f, indent=1)
    print(f"docs processed: {n}")
    print("pattern docs_any occ_prose occ_table docs_prose docs_table docs_both family")
    for pid in sorted(counts, key=lambda p: (counts[p]["family"], -counts[p]["docs_any"])):
        c = counts[pid]
        print(f"{pid} {c['docs_any']} {c['occ_prose']} {c['occ_table']} "
              f"{c['docs_prose']} {c['docs_table']} {c['docs_both']} {c['family']}")
    print("register check (positive-pattern hits in CR register specimens):")
    for acc, hits in sorted(register_check.items()):
        print(f"  {acc} [{register_states.get(acc)}]: {hits if hits else 'no positive-pattern hits'}")
    print("DONE")


if __name__ == "__main__":
    main()
