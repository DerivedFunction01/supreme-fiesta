#!/usr/bin/env python3
"""Lane 03 full-store fixture mining — query shapes are mined, not asserted.

Extends mining/mine_pilot.py (60-doc pilot) to all 1,000 held 10-K bodies
and to four derivation sources for EFTS query shapes:

  mined        — the corpus's own n-grams / co-occurrence distributions
  tag-template — battery/structures.md's 36 acct-cik sentence templates,
                 priced by whether their surface forms occur, at what
                 widths, and with what year-component behaviour
  generator    — acct-cik's combinatorial generators (BASE x SUFFIX
                 instruments; shared_context risk-phrase generator:
                 mitigation verbs x glue x class glue), sampled by
                 construction strata and priced by corpus occurrence
  old          — acct-cik's defs/old + old/ BERT-era residue
                 (mining/old_candidates.json), evidence not authority

Per document it computes: instrument x anchor nearest-distance histograms
(overall, per era, per class instrument set); window shares that set NEAR
widths; n-grams around subject and instrument mentions per section;
section-signature phrase placement; candidate-phrase occurrence (doc +
occurrence counts, plus register behaviour joined by accession from
register/knowns.csv); false-friend sense censuses per ambiguous base;
tag-template proxy firings; generator-strata occurrence.

Venue execution only (SPEC S7 venue rule). Usage:
  python mine_full.py --db fixture.sqlite --knowns knowns.csv \
      --old-candidates old_candidates.json --out-json full-1000.json \
      --workers 8
Requires: zstandard.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from multiprocessing import Pool

import zstandard

# ---------------------------------------------------------------------------
# Text extraction (pilot method, unchanged)
# ---------------------------------------------------------------------------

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
    text = raw.decode("utf-8", errors="replace")
    parser = TextExtractor()
    parser.feed(text)
    return " ".join("".join(parser.parts).split())


TOKEN_RE = re.compile(r"[a-z][a-z'\-]*")
TOKEN_YEAR_RE = re.compile(r"[a-z][a-z'\-]*|(?:19|20)\d{2}|\b0\b")
YEAR_RE = re.compile(r"^(?:19|20)\d{2}$")
SUBJECT_RE = re.compile(r"^(derivat|hedg)")

HEADING_PATTERNS = {
    "item7": re.compile(r"\bitem\s+7\b(?!\s*a\b)|\bmanagement'?s discussion and analysis\b", re.IGNORECASE),
    "item7a": re.compile(r"\bitem\s+7a\b|\bquantitative and qualitative disclosures about market risk\b", re.IGNORECASE),
    "item8": re.compile(r"\bitem\s+8\b|\bfinancial statements and supplementary data\b", re.IGNORECASE),
}
SECTION_ORDER = ["item7", "item7a", "notes", "other"]
SECTION_LABEL = {"item7": "Item 7", "item7a": "Item 7A", "notes": "notes", "other": "other"}

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "by",
    "as", "at", "is", "are", "was", "were", "be", "been", "it", "its",
    "we", "our", "us", "this", "that", "these", "those", "with", "from",
    "into", "which", "such", "may", "will", "not", "no", "any", "all",
}


def segment_spans(text: str) -> dict[str, tuple[int, int]]:
    cuts: dict[str, int] = {}
    for name in ("item7", "item7a", "item8"):
        hits = [m.start() for m in HEADING_PATTERNS[name].finditer(text)]
        if hits:
            cuts[name] = hits[-1]
    spans: dict[str, tuple[int, int]] = {}
    bounds = sorted((pos, name) for name, pos in cuts.items())
    prev_pos, prev_name = 0, "other"
    for pos, name in bounds:
        spans[prev_name] = (prev_pos, pos)
        prev_pos, prev_name = pos, name
    spans[prev_name] = (prev_pos, len(text))
    out = {}
    for name, span in spans.items():
        key = "notes" if name == "item8" else name
        if key in out:
            out[key] = (min(out[key][0], span[0]), max(out[key][1], span[1]))
        else:
            out[key] = span
    return out


def era_of(year: int) -> str:
    if year < 2001:
        return "pre133"
    if year <= 2008:
        return "fas133"
    if year <= 2012:
        return "fas161"
    if year <= 2018:
        return "offsetting"
    return "asu2017"


ERAS = ["pre133", "fas133", "fas161", "offsetting", "asu2017"]

# ---------------------------------------------------------------------------
# Vocabulary
# ---------------------------------------------------------------------------

INSTRUMENTS = {  # lemma -> surface tokens
    "swap": ("swap", "swaps"),
    "forward": ("forward", "forwards"),
    "future": ("future", "futures"),
    "option": ("option", "options"),
    "cap": ("cap", "caps"),
    "floor": ("floor", "floors"),
    "collar": ("collar", "collars"),
    "swaption": ("swaption", "swaptions"),
    "warrant": ("warrant", "warrants"),
}
INSTR_TOKEN2LEMMA = {t: lem for lem, toks in INSTRUMENTS.items() for t in toks}

CLASS_INSTRUMENTS = {
    "ir": ["swap", "cap", "floor", "collar", "swaption"],
    "fx": ["forward", "future", "option", "swap"],
    "cp": ["future", "forward", "swap", "option", "collar"],
    "cr": ["swap"],
    "eq": ["option", "swap", "warrant", "forward"],
    "gen": list(INSTRUMENTS),
}

# anchor name -> ("tok", token set) or ("phrase", token tuple)
ANCHORS = {
    "designated": ("tok", {"designated", "designation", "designate", "designates"}),
    "notional": ("tok", {"notional"}),
    "fair value": ("phrase", ("fair", "value")),
    "outstanding": ("tok", {"outstanding"}),
    "counterparty": ("tok", {"counterparty", "counterparties"}),
    "settled": ("tok", {"settled", "settles", "settlement", "settlements"}),
    "matured": ("tok", {"matured", "matures", "maturity", "maturities",
                          "expire", "expires", "expired", "expiration", "expirations"}),
    "oci": ("phrase", ("other", "comprehensive", "income")),
    "risk management": ("phrase", ("risk", "management")),
    "std cite": ("tok", {"asc", "sfas", "fasb"}),  # weak form: digits stripped
}

WIDTHS = [5, 10, 15, 20, 25, 35, 50]


def token_index(toks: list[str], wanted: set[str]) -> dict[str, list[int]]:
    """Positions per token, built in ONE pass over toks, for the wanted
    tokens only (vocabulary-filtered indexing: the whole-vocabulary
    index is never materialized). Tokens not in `wanted` are skipped;
    wanted tokens absent from toks get no entry."""
    index: dict[str, list[int]] = {}
    for i, t in enumerate(toks):
        if t in wanted:
            index.setdefault(t, []).append(i)
    return index


class PhraseMatcher:
    """Aho-Corasick over token tuples: every phrase form is found in a
    single pass over the body's tokens, O(tokens + matches), replacing
    the per-form scan (phrase_positions per phrase is O(forms x body)).
    Patterns are token tuples of length >= 1; overlapping matches and
    patterns that are suffixes of other patterns are all reported.
    find_all returns {phrase: [start positions ascending]} with an
    entry for every pattern (empty list when absent) — the same lists
    phrase_positions returns, per phrase."""

    def __init__(self, phrases):
        self._goto: list[dict[str, int]] = [{}]
        self._fail: list[int] = [0]
        self._out: list[list[tuple[str, ...]]] = [[]]
        self.phrases: list[tuple[str, ...]] = []
        seen = set()
        for ph in phrases:
            ph = tuple(ph)
            if not ph or ph in seen:
                continue
            seen.add(ph)
            self.phrases.append(ph)
            node = 0
            for tok in ph:
                nxt = self._goto[node].get(tok)
                if nxt is None:
                    nxt = len(self._goto)
                    self._goto[node][tok] = nxt
                    self._goto.append({})
                    self._fail.append(0)
                    self._out.append([])
                node = nxt
            self._out[node].append(ph)
        # failure links, breadth-first
        from collections import deque

        queue = deque(self._goto[0].values())
        while queue:
            node = queue.popleft()
            for tok, child in self._goto[node].items():
                queue.append(child)
                f = self._fail[node]
                while f and tok not in self._goto[f]:
                    f = self._fail[f]
                self._fail[child] = self._goto[f].get(tok, 0)
                self._out[child] = self._out[child] + self._out[self._fail[child]]
            # root children fail to root (already 0)

    def find_all(self, toks: list[str]) -> dict[tuple[str, ...], list[int]]:
        hits: dict[tuple[str, ...], list[int]] = {ph: [] for ph in self.phrases}
        node = 0
        goto, fail, out = self._goto, self._fail, self._out
        for i, tok in enumerate(toks):
            while node and tok not in goto[node]:
                node = fail[node]
            node = goto[node].get(tok, 0)
            for ph in out[node]:
                hits[ph].append(i - len(ph) + 1)
        return hits


def crossed_viable(lefts, rights, present: set[str]):
    """Candidate-space pruning for crossed form spaces (NEAR / suffix
    crosses): a crossed form (left, right) can fire on a body only if
    at least one component token of each side occurs in the body. The
    check runs against the body's present-token set (or its filtered
    index keys) BEFORE any crossed form is materialized, so the cross
    product is never built for bodies that cannot carry it. `lefts` and
    `rights` are iterables of token tuples (the two sides' component
    forms); yields the viable (left, right) pairs. A side whose form
    is a multi-token phrase counts present when its FIRST token is
    present (necessary condition; exactness is the firing check's job,
    viability is existence only)."""
    live_lefts = [l for l in lefts if l and l[0] in present]
    if not live_lefts:
        return
    live_rights = [r for r in rights if r and r[0] in present]
    for l in live_lefts:
        for r in live_rights:
            yield (l, r)


def anchor_positions(toks: list[str], spec, index=None) -> list[int]:
    kind, val = spec
    if index is not None:
        if kind == "tok":
            merged: list[int] = []
            for t in val:
                merged.extend(index.get(t, ()))
            merged.sort()
            return merged
        return phrase_positions(toks, val, index=index)
    if kind == "tok":
        return [i for i, t in enumerate(toks) if t in val]
    k = len(val)
    return [i for i in range(len(toks) - k + 1) if tuple(toks[i:i + k]) == val]


def phrase_positions(toks: list[str], phrase: tuple[str, ...], index=None) -> list[int]:
    k = len(phrase)
    if index is not None and k >= 1:
        # verify continuations from the first token's indexed positions
        out = []
        for i in index.get(phrase[0], ()):
            if tuple(toks[i:i + k]) == phrase:
                out.append(i)
        return out
    if k == 1:
        return [i for i, t in enumerate(toks) if t == phrase[0]]
    return [i for i in range(len(toks) - k + 1) if tuple(toks[i:i + k]) == phrase]


def nearest_dist(pos: int, plist: list[int]) -> int | None:
    if not plist:
        return None
    k = bisect.bisect_left(plist, pos)
    cand = [abs(pos - plist[j]) for j in (k - 1, k) if 0 <= j < len(plist)]
    return min(cand) if cand else None


def within(pos: int, plist: list[int], w: int) -> bool:
    d = nearest_dist(pos, plist)
    return d is not None and d <= w

# ---------------------------------------------------------------------------
# Candidate phrases (mined cross-checks + priced forms + templates + old)
# tuple: (phrase, classes, source)
# ---------------------------------------------------------------------------

CURATED = [
    # generic / subject compounds (mined in pilot; priced in passes)
    ("derivative instruments", "gen", "mined"), ("derivative financial instruments", "gen", "mined"),
    ("derivative contracts", "gen", "mined"), ("derivative assets", "gen", "mined"),
    ("derivative liabilities", "gen", "mined"), ("hedging instruments", "gen", "mined"),
    ("designated as hedging instruments", "gen", "mined"), ("not designated as hedging instruments", "gen", "mined"),
    ("cash flow hedges", "gen", "mined"), ("cash flow hedge", "gen", "mined"),
    ("fair value hedges", "gen", "mined"), ("derivative and hedging activities", "gen", "mined"),
    ("hedging activities", "gen", "mined"), ("gains and losses on derivative", "gen", "mined"),
    ("termination of derivative instruments", "gen", "tag-template"),
    ("remaining contractual term", "gen", "tag-template"), ("weighted average remaining term", "gen", "tag-template"),
    ("term to maturity", "gen", "tag-template"),
    # IR
    ("interest rate swaps", "ir", "mined"), ("interest rate swap", "ir", "mined"),
    ("interest rate swap agreements", "ir", "mined"), ("swap agreements", "ir", "mined"),
    ("interest rate caps", "ir", "mined"), ("interest rate cap", "ir", "mined"),
    ("interest rate floors", "ir", "mined"), ("interest rate contracts", "ir", "mined"),
    ("interest rate derivatives", "ir", "mined"), ("interest rate risk", "ir", "generator"),
    ("forward starting swaps", "ir", "mined"), ("forward starting", "ir", "generator"),
    ("treasury lock", "ir", "mined"), ("treasury locks", "ir", "mined"),
    ("pay fixed", "ir", "generator"), ("receive fixed", "ir", "generator"),
    ("interest rate collars", "ir", "mined"),
    # FX
    ("foreign currency forward contracts", "fx", "mined"), ("foreign currency forwards", "fx", "mined"),
    ("foreign currency hedge contracts", "fx", "mined"), ("foreign currency exchange contracts", "fx", "mined"),
    ("forward currency exchange contracts", "fx", "mined"), ("currency swaps", "fx", "mined"),
    ("foreign currency derivatives", "fx", "mined"), ("foreign exchange contracts", "fx", "mined"),
    ("foreign currency risk", "fx", "generator"), ("exchange rate risk", "fx", "generator"),
    ("foreign currency options", "fx", "mined"),
    # CP
    ("commodity contracts", "cp", "mined"), ("commodity derivatives", "cp", "mined"),
    ("commodity swaps", "cp", "mined"), ("commodity futures", "cp", "mined"),
    ("commodity price risk", "cp", "generator"), ("commodity forwards", "cp", "mined"),
    ("zero cost collars", "cp", "mined"), ("forward freight agreements", "cp", "mined"),
    ("weather derivatives", "cp", "mined"), ("natural gas swaps", "cp", "mined"),
    ("crude oil futures", "cp", "old"), ("heating oil", "cp", "old"),
    # CR
    ("credit default swaps", "cr", "mined"), ("credit default swap", "cr", "mined"),
    ("credit default", "cr", "mined"), ("credit linked notes", "cr", "mined"),
    ("credit derivatives", "cr", "mined"), ("credit risk", "cr", "generator"),
    ("basket default swap", "cr", "old"), ("protection contract", "cr", "old"),
    ("total return swaps", "cr", "mined"),
    # EQ
    ("equity swaps", "eq", "mined"), ("total return swap", "eq", "mined"),
    ("warrant liability", "eq", "mined"), ("warrant liabilities", "eq", "mined"),
    ("warrants outstanding", "eq", "mined"), ("equity derivatives", "eq", "mined"),
    ("equity price risk", "eq", "generator"), ("embedded derivative", "eq", "old"),
    ("embedded derivatives", "eq", "old"), ("stock options", "eq", "mined"),
    ("black scholes", "eq", "tag-template"), ("monte carlo", "eq", "tag-template"),
    ("option pricing model", "eq", "tag-template"),
    # zero / non-use forms (DISAMBIGUATION zero lexicon + strategic non-use)
    ("no derivatives outstanding", "gen", "mined"), ("notional amount", "gen", "mined"),
    ("aggregate notional", "gen", "mined"), ("notional amounts", "gen", "mined"),
]

SIGNATURES = [
    "quantitative and qualitative disclosures about market risk", "market risk",
    "interest rate risk", "foreign currency exchange rate risk", "foreign exchange risk",
    "foreign currency risk", "commodity price risk", "credit risk", "equity price risk",
    "price risk", "exchange rate risk", "derivative and hedging activities",
    "hedging activities", "risk management", "sensitivity analysis",
    "hypothetical change", "value at risk", "foreign currency", "interest rate",
    "cash flow", "comprehensive income", "other comprehensive income",
]

# generator strata (acct-cik shared_context.py, read 2026-11-28)
GEN_VERBS = ["mitigate", "hedge", "manage", "offset", "reduce", "limit", "control",
             "minimize", "neutralize", "protect", "stabilize", "counteract", "guard",
             "shield", "safeguard", "defend", "prevent", "avoid", "alleviate",
             "lessen", "curtail", "contain", "address"]
GEN_RISK_TERMS = ["risk", "risks", "fluctuations", "volatility", "exposures",
                  "movements", "variability", "changes", "prices", "costs"]
GEN_CLASS_RISK = {  # class -> risk-phrase operands (required glue end)
    "ir": ["interest rate risk", "interest rate fluctuations", "interest rate exposure"],
    "fx": ["foreign currency risk", "exchange rate risk", "currency fluctuations"],
    "cp": ["commodity price risk", "commodity price fluctuations", "price risk"],
    "cr": ["credit risk", "credit exposure"],
    "eq": ["equity price risk", "stock price fluctuations"],
    "gen": ["market risk"],
}

VERB_TXN = {"entered", "enter", "enters", "purchased", "purchase", "purchases",
            "sold", "sell", "sells", "terminated", "executed", "settled"}
VERB_USE = {"use", "uses", "used", "using", "hold", "holds", "held", "maintain",
            "maintains", "maintained"}
WEAK_SUBJ = {"contract", "contracts", "agreement", "agreements"}
DATE_STATE = {"outstanding", "open", "current"}
OUTCOME_VERBS = {"recorded", "recognized", "reflected", "included", "classified",
                 "reported"}
LOCATION_NOUNS = {"earnings", "income", "equity", "assets", "liabilities"}

# tag templates: name, tier, form, subject operand, anchor operand, year?
TEMPLATES = [
    ("AS_YEAR", "1", "direct", "strict", "date_state", True),
    ("MAT_FUT", "1", "direct", "strict", "matured", True),
    ("NVY", "1", "direct", "any", "notional", True),
    ("FVY", "1", "direct", "strict", "fair value", True),
    ("MAT_FUT_NV", "1", "composite", "strict", "matured+notional", True),
    ("MAT_FUT_FV", "1", "composite", "strict", "matured+fair value", True),
    ("ACT_YEAR", "1.5", "direct", "strict", "verb_txn", True),
    ("ACT_NV_YEAR", "1.5", "composite", "strict", "verb_txn+notional", True),
    ("ACT_FV_YEAR", "1.5", "composite", "strict", "verb_txn+fair value", True),
    ("CONT_USE", "2", "direct", "strict", "verb_use", False),
    ("NVNY", "2", "direct", "any", "notional", False),
    ("FVNY", "2", "direct", "strict", "fair value", False),
    ("ASAIY", "2", "dual", "weak", "date_state", True),
    ("MAT_AMB_FUT", "2", "dual", "weak", "matured", True),
    ("FVAIY", "2", "dual", "weak", "fair value", True),
    ("ACT_AMB_YEAR", "2", "dual", "weak", "verb_txn", True),
    ("ACT_GEN", "3", "direct", "strict", "verb_txn", False),
    ("CONT_USE_AMB", "3", "dual", "weak", "verb_use", False),
    ("FVAINY", "3", "dual", "weak", "fair value", False),
    ("ACT_AMB_GEN", "4", "dual", "weak", "verb_use", False),
]
STRICT_TOKENS = {"swap", "swaps", "forward", "forwards", "future", "futures",
                 "collar", "collars", "swaption", "swaptions"}

# false-friend sense patterns: base -> list of (sense, predicate name)
FF_BASES = ["cap", "forward", "hedge", "call", "put", "floor", "credit",
            "future", "option", "swap"]


def ff_senses(toks: list[str], i: int, base: str) -> list[str]:
    """Return sense labels fired for the occurrence at i (pattern-based)."""
    prev = toks[i - 1] if i > 0 else ""
    nxt = toks[i + 1] if i + 1 < len(toks) else ""
    nxt2 = toks[i + 2] if i + 2 < len(toks) else ""
    win = toks[max(0, i - 4): i + 5]
    out = []
    if base == "cap":
        if prev == "market" or nxt == "capitalization":
            out.append("market_cap")
        if nxt == "rate":
            out.append("cap_rate")
        if prev == "rate" and toks[i - 2] == "interest" if i >= 2 else False:
            out.append("ir_derivative")
        if "interest" in win and "rate" in win:
            out.append("ir_context")
    elif base == "forward":
        if nxt == "looking":
            out.append("forward_looking")
        if nxt in ("contract", "contracts", "exchange") or prev in ("currency", "exchange"):
            out.append("fx_derivative_context")
    elif base == "hedge":
        if nxt in ("fund", "funds"):
            out.append("hedge_fund")
    elif base == "call":
        if nxt in ("option", "options"):
            out.append("call_option")
        if prev == "conference":
            out.append("conference_call")
        if nxt == "center":
            out.append("call_center")
    elif base == "put":
        if nxt in ("option", "options"):
            out.append("put_option")
    elif base == "floor":
        if nxt == "plan":
            out.append("floor_plan_financing")
        if nxt in ("space", "area") or prev == "sales":
            out.append("floor_space")
        if "interest" in win and "rate" in win:
            out.append("ir_context")
    elif base == "credit":
        if nxt == "default" and nxt2 in ("swap", "swaps"):
            out.append("cds_derivative")
        elif nxt == "facility":
            out.append("credit_facility")
        elif nxt == "agreement":
            out.append("credit_agreement")
        elif nxt == "card":
            out.append("credit_card")
        elif nxt == "union":
            out.append("credit_union")
        elif nxt == "risk":
            out.append("credit_risk_context")
        elif nxt in ("loss", "losses"):
            out.append("credit_loss")
        elif nxt == "line" or (prev == "letter" and toks[i - 1] == "letter"):
            out.append("letter_of_credit")
        if prev == "letter":
            out.append("letter_of_credit")
    elif base == "future":
        if nxt in ("periods", "operations", "cash", "results", "performance",
                    "earnings", "years", "period"):
            out.append("temporal")
        if nxt in ("contract", "contracts", "exchange") or prev == "commodity":
            out.append("futures_derivative_context")
        if prev == "commodity" and nxt == "trading":
            out.append("cftc_entity")
        if "commission" in win and "trading" in win:
            out.append("cftc_entity")
    elif base == "option":
        if prev in ("stock", "share", "share-based", "employee"):
            out.append("comp_context")
        if nxt == "to" and nxt2 in ("purchase", "extend", "renew", "buy"):
            out.append("option_to_purchase")
        if prev in ("call", "put"):
            out.append("option_derivative_context")
    elif base == "swap":
        if "equity" in win and "debt" in win:
            out.append("debt_swap_restructuring_context")
    return out


# ---------------------------------------------------------------------------
# Per-document worker
# ---------------------------------------------------------------------------

_DCTX = None
_KNOWN = None


def init_worker():
    global _DCTX
    _DCTX = zstandard.ZstdDecompressor()


def doc_work(job):
    (capture_id, accession, form, filing_date, report_date, sha) = job
    import sqlite3 as _s
    con = _s.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                       (sha,)).fetchone()
    con.close()
    if blob is None:
        return {"accession": accession, "error": "blob missing"}
    try:
        raw = _DCTX.decompress(blob[0], max_output_size=256 * 1024 * 1024)
    except Exception as exc:  # noqa: BLE001
        return {"accession": accession, "error": f"decompress: {exc}"}
    text = html_to_text(raw)
    if len(text) < 500:
        return {"accession": accession, "error": "short text"}
    fy = int((report_date or filing_date or "0000")[:4] or 0)
    era = era_of(fy) if fy else "asu2017"
    spans = segment_spans(text)

    res = {
        "accession": accession, "fy": fy, "era": era, "form": form,
        "dist": Counter(),          # (scope, instr, anchor, distbucket)
        "subj_grams": defaultdict(Counter),   # section -> Counter
        "instr_grams": Counter(),             # global, instrument windows
        "sig": Counter(),           # (phrase, section) occurrences
        "cand": Counter(),          # phrase -> occ count (doc presence derived)
        "ff": Counter(),            # (base, sense)
        "ff_tot": Counter(),
        "tmpl": Counter(),          # template -> occ
        "tmpl_year": Counter(),     # template -> occ with year in window
        "gen": Counter(),           # generator key -> docs-with pattern (occ)
        "subj_docs": 0, "tokens": 0,
        "sec_tokens": Counter(),
        "instr_mentions": Counter(),
        "zero": Counter(),
    }
    has_subject_doc = False

    for sec in SECTION_ORDER:
        if sec not in spans:
            continue
        s, e = spans[sec]
        toks = TOKEN_RE.findall(text[s:e].lower())
        toks_y = TOKEN_YEAR_RE.findall(text[s:e].lower())
        res["sec_tokens"][sec] += len(toks)
        res["tokens"] += len(toks)
        if not toks:
            continue
        subj_pos = [i for i, t in enumerate(toks) if SUBJECT_RE.match(t)]
        if subj_pos:
            has_subject_doc = True
        instr_pos = [(i, INSTR_TOKEN2LEMMA[t]) for i, t in enumerate(toks)
                     if t in INSTR_TOKEN2LEMMA]
        for _, lem in instr_pos:
            res["instr_mentions"][lem] += 1

        # anchor positions
        apos = {name: anchor_positions(toks, spec) for name, spec in ANCHORS.items()}
        # distance histograms: per instrument lemma occurrence -> nearest anchor
        for i, lem in instr_pos:
            for aname, plist in apos.items():
                d = nearest_dist(i, plist)
                if d is None:
                    continue
                bucket = d if d <= 50 else (100 if d <= 100 else 999)
                res["dist"][("all", lem, aname, bucket)] += 1
                res["dist"][("era:" + era, lem, aname, bucket)] += 1

        # n-grams within +/-15 of subject mentions (pilot method)
        if subj_pos:
            covered = set()
            for p in subj_pos:
                covered.update(range(max(0, p - 15), min(len(toks), p + 16)))
            for n in (2, 3, 4):
                for i in range(len(toks) - n + 1):
                    if all(j in covered for j in range(i, i + n)):
                        gram = tuple(toks[i:i + n])
                        if not all(w in STOPWORDS for w in gram):
                            res["subj_grams"][sec][gram] += 1
        # n-grams within +/-10 of instrument mentions, filtered to grams
        # containing an instrument / subject / class token
        if instr_pos:
            covered = set()
            for p, _ in instr_pos:
                covered.update(range(max(0, p - 10), min(len(toks), p + 11)))
            interesting = set(INSTR_TOKEN2LEMMA) | {
                "interest", "foreign", "currency", "commodity", "credit",
                "equity", "rate", "exchange", "price"}
            for n in (2, 3, 4):
                for i in range(len(toks) - n + 1):
                    if all(j in covered for j in range(i, i + n)):
                        gram = tuple(toks[i:i + n])
                        if any(w in interesting or SUBJECT_RE.match(w) for w in gram):
                            if not all(w in STOPWORDS for w in gram):
                                res["instr_grams"][gram] += 1

        # section signatures (single pass per phrase length, set lookup)
        for length, pset in SIG_BY_LEN.items():
            for i in range(len(toks) - length + 1):
                gram = tuple(toks[i:i + length])
                if gram in pset:
                    res["sig"][(" ".join(gram), sec)] += 1

        # false-friend senses
        for i, t in enumerate(toks):
            if t in FF_BASES or t in ("caps", "calls", "puts", "floors",
                                      "forwards", "futures", "options", "swaps"):
                base = t.rstrip("s") if t not in ("cap",) else t
                base = {"caps": "cap", "calls": "call", "puts": "put",
                        "floors": "floor", "forwards": "forward",
                        "futures": "future", "options": "option"}.get(t, t)
                if t == "swaps":
                    continue
                res["ff_tot"][base] += 1
                senses = ff_senses(toks, i, base)
                if senses:
                    for sn in senses:
                        res["ff"][(base, sn)] += 1
                else:
                    res["ff"][(base, "other")] += 1
        for t in ("callable", "puttable"):
            n_t = sum(1 for x in toks if x == t)
            if n_t:
                res["ff_tot"]["call" if t == "callable" else "put"] += n_t
                res["ff"][("call" if t == "callable" else "put",
                           "callable_debt" if t == "callable" else "puttable_debt")] += n_t

        # ---- tag templates (priced on the year stream) ----
        def op_positions(kind):
            if kind == "strict":
                return [i for i, t in enumerate(toks_y) if t in STRICT_TOKENS]
            if kind == "weak":
                return [i for i, t in enumerate(toks_y) if t in WEAK_SUBJ]
            return [i for i, t in enumerate(toks_y) if t in INSTR_TOKEN2LEMMA]

        def anch_positions(kind):
            if kind in ANCHORS:
                return anchor_positions(toks_y, ANCHORS[kind])
            if kind == "date_state":
                pos = [i for i, t in enumerate(toks_y) if t in DATE_STATE]
                pos += phrase_positions(toks_y, ("as", "of"))
                return sorted(pos)
            if kind == "verb_txn":
                return [i for i, t in enumerate(toks_y) if t in VERB_TXN]
            if kind == "verb_use":
                return [i for i, t in enumerate(toks_y) if t in VERB_USE]
            return []

        year_pos = [i for i, t in enumerate(toks_y) if YEAR_RE.match(t)]
        for (tname, tier, tform, subj_kind, anch_kind, year_req) in TEMPLATES:
            sp = op_positions(subj_kind)
            if not sp:
                continue
            if "+" in anch_kind:
                a1, a2 = anch_kind.split("+")
                p1, p2 = anch_positions(a1), anch_positions(a2)
                hits = [i for i in sp if within(i, p1, 20) and within(i, p2, 20)]
            else:
                plist = anch_positions(anch_kind)
                hits = [i for i in sp if within(i, plist, 20)]
            if hits:
                res["tmpl"][tname] += len(hits)
                if year_req:
                    yh = [i for i in hits if within(i, year_pos, 25)]
                    res["tmpl_year"][tname] += len(yh)
        # BS_LOC proxy: outcome verb within 5 of location noun + subject in doc
        ov = [i for i, t in enumerate(toks_y) if t in OUTCOME_VERBS]
        ln = [i for i, t in enumerate(toks_y) if t in LOCATION_NOUNS]
        ln += phrase_positions(toks_y, ("comprehensive", "income"))
        bs = sum(1 for i in ov if within(i, ln, 5))
        if bs:
            res["tmpl"]["BS_LOC"] += bs
        # ZERO proxy: zero-lexicon within 10 of notional / fair value
        zero_pos = [i for i, t in enumerate(toks_y)
                    if t in ("none", "nil", "0")]
        for an in ("notional", "fair value"):
            ap2 = anchor_positions(toks_y, ANCHORS[an])
            z = sum(1 for i in zero_pos if within(i, ap2, 10))
            if z:
                res["zero"][an] += z

        # ---- generator strata ----
        verb_pos = [i for i, t in enumerate(toks) if t in GEN_VERBS or
                    any(t.startswith(v) for v in ("mitigat", "hedg", "manag"))]
        verb_pos = sorted(set(verb_pos))
        if verb_pos:
            for cls, phrases in GEN_CLASS_RISK.items():
                for ph in phrases:
                    pp = phrase_positions(toks, tuple(ph.split()))
                    n_hit = sum(1 for i in pp if within(i, verb_pos, 8))
                    if n_hit:
                        res["gen"][("class_risk", cls, ph)] += n_hit
            for rt in GEN_RISK_TERMS:
                rp = [i for i, t in enumerate(toks) if t == rt]
                n_hit = sum(1 for i in rp if within(i, verb_pos, 8))
                if n_hit:
                    res["gen"][("risk_term", "gen", rt)] += n_hit

    # candidate phrases over the whole doc (single pass per phrase length)
    full_toks = TOKEN_RE.findall(text.lower())
    for length, pset in CAND_BY_LEN.items():
        for i in range(len(full_toks) - length + 1):
            gram = tuple(full_toks[i:i + length])
            if gram in pset:
                res["cand"][" ".join(gram)] += 1
    res["subj_docs"] = 1 if has_subject_doc else 0
    res["subj_grams"] = {k: dict(v) for k, v in res["subj_grams"].items()}
    return res


DB_PATH = ""
CANDIDATES: list = []
CAND_BY_LEN: dict[int, set] = defaultdict(set)
SIG_BY_LEN: dict[int, set] = defaultdict(set)
for _ph in SIGNATURES:
    SIG_BY_LEN[len(_ph.split())].add(tuple(_ph.split()))


def main() -> int:
    global DB_PATH, CANDIDATES
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--old-candidates", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    DB_PATH = args.db

    old = json.load(open(args.old_candidates))
    CANDIDATES = list(CURATED)
    seen = {p for p, _, _ in CANDIDATES}
    for p in old["phrases"]:
        if p not in seen and len(p.split()) >= 2:
            CANDIDATES.append((p, "gen", "old"))
            seen.add(p)
    for p, _, _ in CANDIDATES:
        CAND_BY_LEN[len(p.split())].add(tuple(p.split()))

    known: dict[str, dict[str, str]] = defaultdict(dict)
    with open(args.knowns) as fh:
        for row in csv.DictReader(fh):
            known[row["accession"]][row["risk_class"]] = row["state"]

    con = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT capture_id, accession, form, filing_date, report_date, body_sha256 "
        "FROM cases ORDER BY filing_date, accession").fetchall()
    jobs = [(c["capture_id"], c["accession"], c["form"], c["filing_date"],
             c["report_date"], c["body_sha256"]) for c in cases]
    con.close()
    print(f"cases={len(jobs)} candidates={len(CANDIDATES)}", flush=True)

    agg = {
        "docs": 0, "failures": [], "dist": Counter(), "dist_docs": Counter(),
        "subj_grams": defaultdict(Counter), "instr_grams": Counter(),
        "sig": Counter(), "sig_docs": Counter(),
        "cand_occ": Counter(), "cand_docs": Counter(),
        "cand_reg": Counter(),  # (phrase, class, state) register filings fired
        "ff": Counter(), "ff_tot": Counter(),
        "tmpl_occ": Counter(), "tmpl_docs": Counter(), "tmpl_year": Counter(),
        "gen_occ": Counter(), "gen_docs": Counter(),
        "zero": Counter(), "zero_docs": Counter(),
        "era_docs": Counter(), "subj_docs": 0, "tokens": 0,
        "sec_tokens": Counter(), "instr_mentions": Counter(),
        "pre133_grams": Counter(),
    }
    with Pool(args.workers, initializer=init_worker) as pool:
        for idx, res in enumerate(pool.imap_unordered(doc_work, jobs, chunksize=4)):
            if idx % 100 == 0:
                print(f"progress {idx}/{len(jobs)}", flush=True)
            if "error" in res:
                agg["failures"].append({k: res[k] for k in ("accession", "error")})
                continue
            agg["docs"] += 1
            agg["era_docs"][res["era"]] += 1
            agg["subj_docs"] += res["subj_docs"]
            agg["tokens"] += res["tokens"]
            agg["sec_tokens"].update(res["sec_tokens"])
            agg["instr_mentions"].update(res["instr_mentions"])
            for key, v in res["dist"].items():
                agg["dist"][key] += v
            for sec, grams in res["subj_grams"].items():
                for g, c in grams.items():
                    agg["subj_grams"][sec][tuple(g)] += c
            agg["instr_grams"].update({tuple(k): v for k, v in res["instr_grams"].items()})
            agg["sig"].update(res["sig"])
            agg["ff"].update(res["ff"])
            agg["ff_tot"].update(res["ff_tot"])
            agg["tmpl_occ"].update(res["tmpl"])
            for t in res["tmpl"]:
                agg["tmpl_docs"][t] += 1
            agg["tmpl_year"].update(res["tmpl_year"])
            agg["gen_occ"].update(res["gen"])
            for gkey in res["gen"]:
                agg["gen_docs"][gkey] += 1
            agg["zero"].update(res["zero"])
            for z in res["zero"]:
                agg["zero_docs"][z] += 1
            # candidate doc presence + register behaviour
            acc = res["accession"]
            reg = known.get(acc, {})
            for phrase, occ in res["cand"].items():
                agg["cand_occ"][phrase] += occ
                agg["cand_docs"][phrase] += 1
                for cls, state in reg.items():
                    agg["cand_reg"][(phrase, cls, state)] += 1
            if res["era"] == "pre133":
                for sec, grams in res["subj_grams"].items():
                    for g, c in grams.items():
                        agg["pre133_grams"][tuple(g)] += c

    out = {
        "docs": agg["docs"], "failures": agg["failures"],
        "era_docs": dict(agg["era_docs"]), "subj_docs": agg["subj_docs"],
        "tokens": agg["tokens"], "sec_tokens": dict(agg["sec_tokens"]),
        "instr_mentions": dict(agg["instr_mentions"]),
        "dist": {str(k): v for k, v in agg["dist"].items()},
        "subj_grams": {s: {" ".join(g): c for g, c in grams.most_common(80)}
                       for s, grams in agg["subj_grams"].items()},
        "instr_grams": {" ".join(g): c for g, c in agg["instr_grams"].most_common(200)},
        "sig": {str(k): v for k, v in agg["sig"].items()},
        "cand_occ": dict(agg["cand_occ"]), "cand_docs": dict(agg["cand_docs"]),
        "cand_reg": {str(k): v for k, v in agg["cand_reg"].items()},
        "cand_meta": {p: {"classes": c, "source": s} for p, c, s in CANDIDATES},
        "ff": {str(k): v for k, v in agg["ff"].items()},
        "ff_tot": dict(agg["ff_tot"]),
        "tmpl_occ": dict(agg["tmpl_occ"]), "tmpl_docs": dict(agg["tmpl_docs"]),
        "tmpl_year": dict(agg["tmpl_year"]),
        "gen_occ": {str(k): v for k, v in agg["gen_occ"].items()},
        "gen_docs": {str(k): v for k, v in agg["gen_docs"].items()},
        "zero": dict(agg["zero"]), "zero_docs": dict(agg["zero_docs"]),
        "pre133_grams": {" ".join(g): c for g, c in agg["pre133_grams"].most_common(40)},
    }
    with open(args.out_json, "w") as fh:
        json.dump(out, fh)
    print(f"DONE docs={agg['docs']} failures={len(agg['failures'])} "
          f"eras={dict(agg['era_docs'])} tokens={agg['tokens']}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
