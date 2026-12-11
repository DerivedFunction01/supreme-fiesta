#!/usr/bin/env python3
"""Lane 15 (EQ cascade) pass 1: price EQ phrase forms over the 1,000 held
10-K fixture bodies (prose population), with agreement against the register's
EQ specimens (register/knowns.csv, matched by accession).

Forms derive from battery/eq.json (acct-cik eq_regex lists) — all loose.
Outputs eq-pass1-counts.json beside this script and prints a summary.

Run with the edgar-sec venv python (has zstandard):
    the edgar repo's venv python pricing/eq_pass1.py
"""

from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from families.battery import load_phrase_extract  # noqa: E402
def _binding_root(key):
    # Sibling roots resolve through the untracked binding file, never a tracked literal.
    import json as _json
    from pathlib import Path as _Path

    for _parent in _Path(__file__).resolve().parents:
        _f = _parent / "bindings.local.json"
        if _f.exists():
            return _Path(_json.loads(_f.read_text())[key])
    raise SystemExit(f"untracked binding {key!r} missing: plant bindings.local.json at the repo root")

# Venue form: uploads stage flat beside this script in the run dir, so a
# staged copy beside the script wins over the repo path.
BATTERY_PATH = (
    HERE / "eq.parquet"
    if (HERE / "eq.parquet").exists()
    else REPO / "battery" / "eq.parquet"
)
KNOWNS_PATH = (
    HERE / "knowns.csv"
    if (HERE / "knowns.csv").exists()
    else REPO / "register" / "knowns.csv"
)
FIXTURE_DB = Path(
    os.environ.get("EQ_FIXTURE_DB")
    or (
        HERE / "fixture.sqlite"
        if (HERE / "fixture.sqlite").exists()
        else str(_binding_root("edgar_root") / ".artifacts/document_acquisition/fixtures/fix-renderer-10k-htm/fixture.sqlite")
    )
)
OUT = HERE / "eq-pass1-counts.json"

# --------------------------------------------------------------------------
# HTML -> text (same stripper as mining/mine_pilot.py)
# --------------------------------------------------------------------------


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


def html_to_text(raw: bytes) -> str:
    parser = TextExtractor()
    parser.feed(raw.decode("utf-8", errors="replace"))
    return " ".join("".join(parser.parts).split())


TOKEN_RE = re.compile(r"[a-z][a-z'\-]*|\d[\d,\.]*")


def tokens_of(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


# --------------------------------------------------------------------------
# Form families. kind: candidate | contamination | caption
# --------------------------------------------------------------------------

FORMS: list[tuple[str, str, str]] = [
    # --- candidate instrument / position forms ---
    ("trs", "candidate", r"\btotal[ -]return swaps?\b"),
    ("equity_swap", "candidate", r"\bequity swaps?\b"),
    ("equity_derivative", "candidate", r"\bequity derivatives?\b"),
    ("equity_linked", "candidate", r"\bequity[ -]linked\b"),
    (
        "equity_linked_notes",
        "candidate",
        r"\bequity[ -]linked (?:notes?|securities|debt)\b",
    ),
    (
        "fwd_own_shares",
        "candidate",
        r"\b(?:forward|prepaid forward)(?:\s+\w+){0,3}?\s+(?:contracts?|agreements?|transactions?)?\s*(?:on|for|to purchase)\s+(?:our\s+|the\s+)?(?:own\s+)?(?:common\s+)?(?:stock|shares)\b"
        r"|\bforward (?:contracts?|sale|purchase) of (?:our\s+)?(?:common\s+)?(?:stock|shares)\b"
        r"|\bprepaid forward\b",
    ),
    ("asr", "candidate", r"\baccelerated share repurchases?\b"),
    ("capped_call", "candidate", r"\bcapped calls?\b"),
    ("call_spread", "candidate", r"\bcall spreads?\b"),
    (
        "conv_hedge",
        "candidate",
        r"\bconvertible (?:notes?|debt|securities) hedge\b|\bnote hedge transactions?\b|\bconvertible hedge transactions?\b",
    ),
    ("hedge_transactions_bare", "candidate", r"\bhedge transactions?\b"),
    (
        "warrant_deriv_liab",
        "candidate",
        r"\b(?:warrant derivative|derivative warrant) liabilit\w*\b",
    ),
    ("warrant_liab", "candidate", r"\bwarrant liabilit\w*\b"),
    (
        "warrant_classified_liab",
        "candidate",
        r"\bwarrants?\b[^.]{0,80}?\bclassified as (?:a\s+)?(?:derivative\s+)?liabilit\w*\b",
    ),
    (
        "warrant_accounted_liab",
        "candidate",
        r"\bwarrants?\b[^.]{0,80}?\baccounted for as (?:a\s+)?(?:derivative\s+)?liabilit\w*\b",
    ),
    (
        "embedded_conv",
        "candidate",
        r"\bembedded conversion (?:option|feature|derivative)\b|\bbifurcated conversion\b|\bconversion option liabilit\w*\b",
    ),
    (
        "index_instrument",
        "candidate",
        r"\b(?:s&p\s*(?:500|400|600|1500)|nasdaq(?:[ -]?100)?|russell\s*\d+|dow jones|msci|ftse|nikkei|hang seng|stock index|market index|equity index)(?:\s+\w+){0,2}?\s+(?:options?|futures|swaps?|forwards?)\b"
        r"|\bindex (?:options?|futures|swaps?)\b",
    ),
    ("equity_option", "candidate", r"\bequity options?\b"),
    ("variance_vol_swap", "candidate", r"\b(?:variance|volatility) swaps?\b"),
    ("equity_contract", "candidate", r"\bequity contracts?\b"),
    ("equity_hedge", "candidate", r"\bequity hedg\w+\b"),
    (
        "own_share_derivative",
        "candidate",
        r"\bderivatives?\s+(?:on|based on|linked to|referencing)\s+(?:our\s+|its\s+|the company'?s\s+)?(?:own\s+)?(?:common stock|shares|equity)\b",
    ),
    (
        "purchased_options_stock",
        "candidate",
        r"\bpurchased (?:put|call) options?\b|\bput options? (?:on|in) (?:our\s+)?(?:common\s+)?stock\b",
    ),
    # --- contamination forms (priced as the flood, not as candidates) ---
    ("stock_option_bare", "contamination", r"\bstock options?\b"),
    ("share_based_comp", "contamination", r"\b(?:share|stock)[ -]based compensation\b"),
    ("rsu", "contamination", r"\brestricted stock units?\b|\brsus\b"),
    ("espp", "contamination", r"\bemployee stock purchase\b|\bespp\b"),
    ("black_scholes", "contamination", r"\bblack[ -]scholes\w*\b"),
    ("warrant_bare", "contamination", r"\bwarrants?\b"),
    (
        "convertible_bare",
        "contamination",
        r"\bconvertible (?:notes?|debt|securities|preferred)\b",
    ),
    ("options_and_warrants", "contamination", r"\boptions? and warrants?\b"),
    ("sar", "contamination", r"\bstock appreciation rights?\b"),
    ("outstanding_shares", "contamination", r"\boutstanding shares\b"),
    # --- caption-shaped forms (table-transfer test) ---
    (
        "cap_gain_warrant",
        "caption",
        r"\bgain \(loss\) on (?:the\s+)?warrant\b|\bchange in fair value of (?:the\s+)?warrant\w*\b",
    ),
    ("cap_warrants_outstanding", "caption", r"\bwarrants? outstanding\b"),
    ("cap_derivative_liabilities", "caption", r"\bderivative liabilit\w*\b"),
]

# battery composites (built from battery/eq.json at runtime)
BATTERY_COMPOSITES = ["comp_composite", "val_models_composite"]

# NEAR pairs over the token stream: (id, a_alts, b_alts, width) where each
# operand is a tuple of alternative token sequences (an operand matches at
# the start position of any of its alternatives). Pass-1 defect note: the
# first venue run encoded alternatives as one sequence (e.g. ("warrant",
# "warrants") searched for the consecutive pair "warrant warrants"), which
# zeroed 8 of 9 pairs; corrected here and re-fired (see eq-pass1.md).
NEAR_PAIRS: list[
    tuple[str, tuple[tuple[str, ...], ...], tuple[tuple[str, ...], ...], int]
] = [
    (
        "near_warrant_derivative",
        (("warrant",), ("warrants",)),
        (("derivative",), ("derivatives",)),
        20,
    ),
    (
        "near_warrant_liability",
        (("warrant",), ("warrants",)),
        (("liability",), ("liabilities",)),
        20,
    ),
    ("near_warrant_fairvalue", (("warrant",), ("warrants",)), (("fair", "value"),), 20),
    (
        "near_stockopt_derivative",
        (("stock", "option"), ("stock", "options")),
        (("derivative",), ("derivatives",)),
        20,
    ),
    (
        "near_stockopt_blackscholes",
        (("stock", "option"), ("stock", "options")),
        (("black-scholes",), ("black", "scholes")),
        50,
    ),
    (
        "near_pair_derivative",
        (("options", "and", "warrants"),),
        (("derivative",), ("derivatives",)),
        20,
    ),
    (
        "near_convertible_hedge",
        (("convertible",),),
        (("hedge",), ("hedges",), ("hedged",), ("hedging",)),
        10,
    ),
    ("near_equity_swap", (("equity",),), (("swap",), ("swaps",)), 5),
    ("near_warrant_level3", (("warrant",), ("warrants",)), (("level", "3"),), 20),
]


def find_seq(tokens: list[str], seq: tuple[str, ...]) -> list[int]:
    """Start positions of token sequence (single token = membership)."""
    if len(seq) == 1:
        return [
            i
            for i, t in enumerate(tokens)
            if t == seq[0] or (seq[0] == "liability" and t == "liabilities")
        ]
    out = []
    n = len(seq)
    for i in range(len(tokens) - n + 1):
        if tuple(tokens[i : i + n]) == seq:
            out.append(i)
    return out


def near_hit(
    tokens: list[str],
    a_alts: tuple[tuple[str, ...], ...],
    b_alts: tuple[tuple[str, ...], ...],
    width: int,
) -> bool:
    pa = sorted(p for alt in a_alts for p in find_seq(tokens, alt))
    if not pa:
        return False
    pb = sorted(p for alt in b_alts for p in find_seq(tokens, alt))
    if not pb:
        return False
    j = 0
    for x in pa:
        while j < len(pb) and pb[j] < x - width:
            j += 1
        if j < len(pb) and pb[j] <= x + width:
            return True
    return False


def era_of(report_date: str | None) -> str:
    if not report_date:
        return "unknown"
    y = int(report_date[:4])
    if y < 2001:
        return "pre-133"
    if y <= 2008:
        return "FAS 133"
    if y <= 2012:
        return "FAS 161"
    if y <= 2018:
        return "offsetting"
    return "ASU 2017-12"


def main() -> int:
    battery = load_phrase_extract(BATTERY_PATH).data
    comp_terms = [e["term"] for e in battery["named_lists"]["EQUITY_COMP_KEYWORDS"]]
    val_terms = [e["term"] for e in battery["named_lists"]["VALUATION_MODELS"]]
    composites = {
        "comp_composite": re.compile(
            "|".join(f"(?:{t})" for t in comp_terms), re.IGNORECASE
        ),
        "val_models_composite": re.compile(
            "|".join(f"(?:{t})" for t in val_terms), re.IGNORECASE
        ),
    }
    patterns = {fid: re.compile(rx, re.IGNORECASE) for fid, _, rx in FORMS}
    kinds = {fid: kind for fid, kind, _ in FORMS}

    # register EQ specimens by accession
    specimens: dict[str, dict] = {}
    with open(KNOWNS_PATH) as f:
        for row in csv.DictReader(f):
            if row["risk_class"] == "eq":
                specimens[row["accession"]] = row
    print(
        f"EQ specimens in register: {len(specimens)} "
        f"({Counter(r['state'] for r in specimens.values())})",
        file=sys.stderr,
    )

    con = sqlite3.connect(str(FIXTURE_DB))
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, filing_date, report_date, body_sha256 FROM cases"
    ).fetchall()
    blobs = {}
    dctx = zstandard.ZstdDecompressor()
    for sha, comp in con.execute("SELECT body_sha256, compressed_body FROM body_blobs"):
        blobs[sha] = dctx.decompress(comp, max_output_size=64 * 1024 * 1024)
    print(f"cases={len(cases)} blobs={len(blobs)}", file=sys.stderr)

    doc_hits: dict[str, set[int]] = defaultdict(set)
    specimen_fires: dict[str, dict[str, bool]] = defaultdict(dict)
    eras: list[str] = []
    specimen_idx: dict[str, int] = {}

    for i, case in enumerate(cases):
        text = html_to_text(blobs[case["body_sha256"]])
        eras.append(era_of(case["report_date"]))
        acc = case["accession"]
        is_spec = acc in specimens
        if is_spec:
            specimen_idx[acc] = i
        fired: set[str] = set()
        for fid, pat in patterns.items():
            if pat.search(text):
                doc_hits[fid].add(i)
                fired.add(fid)
        for cid, pat in composites.items():
            if pat.search(text):
                doc_hits[cid].add(i)
                fired.add(cid)
        tokens = tokens_of(text)
        for nid, a, b, w in NEAR_PAIRS:
            if near_hit(tokens, a, b, w):
                doc_hits[nid].add(i)
                fired.add(nid)
        if is_spec:
            for fid in fired:
                specimen_fires[fid][acc] = True
            for fid in list(patterns) + list(composites) + [n for n, *_ in NEAR_PAIRS]:
                specimen_fires.setdefault(fid, {}).setdefault(acc, False)
        if i % 100 == 0:
            print(f"  ...{i}/1000", file=sys.stderr)

    comp_docs = doc_hits["comp_composite"]
    results = {}
    all_ids = list(patterns) + list(composites) + [n for n, *_ in NEAR_PAIRS]
    for fid in all_ids:
        docs = doc_hits[fid]
        spec = {}
        for acc, row in specimens.items():
            spec[acc] = {
                "state": row["state"],
                "cik": row["cik"],
                "fy": row["fiscal_year"],
                "fired": bool(specimen_fires.get(fid, {}).get(acc, False)),
            }
        results[fid] = {
            "kind": kinds.get(fid, "near"),
            "doc_hits": len(docs),
            "doc_hits_pct": round(100.0 * len(docs) / len(cases), 1),
            "hits_also_comp": len(docs & comp_docs),
            "hits_also_comp_pct": (
                round(100.0 * len(docs & comp_docs) / len(docs), 1) if docs else None
            ),
            "era_doc_hits": dict(Counter(eras[i] for i in docs)),
            "specimens": spec,
        }

    out = {
        "n_docs": len(cases),
        "era_population": dict(Counter(eras)),
        "specimen_accessions_found_in_fixtures": sorted(specimen_idx),
        "forms": results,
    }
    OUT.write_text(json.dumps(out, indent=1))
    for fid in all_ids:
        r = results[fid]
        act = sum(
            1
            for s in r["specimens"].values()
            if s["fired"] and s["state"] == "ACTIVE_YE"
        )
        ina = sum(
            1
            for s in r["specimens"].values()
            if s["fired"] and s["state"] != "ACTIVE_YE"
        )
        print(
            f"{fid:28s} {r['kind']:13s} docs={r['doc_hits']:4d} ({r['doc_hits_pct']:5.1f}%) "
            f"comp-overlap={r['hits_also_comp_pct']} specACTIVE={act}/2 specINACTIVE-fired={ina}/8"
        )
    # The venue runner's run record carries the last 200 lines of stdout:
    # the full counts ride as one final minified line.
    print("COUNTS_JSON=" + json.dumps(out, separators=(",", ":")))
    print(f"wrote {OUT}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
