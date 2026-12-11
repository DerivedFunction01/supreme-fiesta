#!/usr/bin/env python3
"""Lane 04 (IR cascade) — pass 3: subset year-anchor, zero keep, per-doc sets.

Pass 1 priced forms singly; pass 2 priced the carrier x anchor
combinations, the year-anchor stage at window scale (negative: 0 of 8),
and the cap/floor separation. Pass 3 carries the owner scoping written
into lanes/04-ir-cascade.md after pass 2:

  * Per-doc fired sets deposited for every panel-joined and
    register-adjudicated doc, so every gate cost is nameable to a
    specimen (pass 2's unnamed lost-ACTIVE defect, closed here).
  * Year-anchor elimination re-priced on the subsets where anchoring
    binds — sparse-prose units and historical-only units — at BOTH
    window scale (pass 2's instrument) and sentence scale (the
    contingent stage's first priced candidate), years read relative
    to the filing's year.
  * The current-year-zero keep priced as affirmative INACTIVE
    evidence: zero-lexicon sentences (no/none/nil/0 forms) anchored
    to the filing's year, split anchored / unanchored, with the
    false-flip cost on ACTIVE docs named.
  * The w35 >=2-anchor gate and per-anchor w35 singles (pass 2 named
    both as pass-3 pricing), and the equity-style cap NOT
    (small/mid/large-cap + capitalization contexts) over the cap
    leaf's OTHER residue.
  * The AOCI residue family (R-D2 v2) priced as forms: AOCI-swap
    windows, AOCI-reclassification-swap windows, and the residue
    signature proxy (reclassification present, no position words in
    window), singly and in combination with the carrier — AOCI must
    never fire alone, and this pass prices what it does when it
    corroborates and when it is the only AOCI shape present.
  * The EXITED_YE ratio rule priced at sentence scale: termination
    sentences vs current-position sentences per carrier doc.
  * Era x hit-density band pricing for the headline gates (band =
    carrier-sentence count: sparse 1-5, mid 6-15, dense >15).

References as in pass 1/2: the oracle panel ir flag (reference
reading) and the gold register's adjudicated IR states (ground
truth; register rows deduplicated last-in-file per cik/year/class,
the register's own supersession convention). Form definitions are
pass 1's, unchanged; pass 2's sections are recomputed identically so
result preservation against pass 2 is checkable from this data file.

Execution is a venue fire (local-main via the venue runner).
Outputs ir-pass3-data.json beside the script (or $IR_OUT).
"""

from __future__ import annotations

import bisect
import csv
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

import zstandard  # noqa: E402
def _binding_root(key):
    # Sibling roots resolve through the untracked binding file, never a tracked literal.
    import json as _json
    from pathlib import Path as _Path

    for _parent in _Path(__file__).resolve().parents:
        _f = _parent / "bindings.local.json"
        if _f.exists():
            return _Path(_json.loads(_f.read_text())[key])
    raise SystemExit(f"untracked binding {key!r} missing: plant bindings.local.json at the repo root")

SCRIPT_DIR = Path(__file__).resolve().parent
REPO = SCRIPT_DIR.parent


def _first_existing(cands):
    for c in cands:
        if c and Path(c).exists():
            return Path(c)
    return None


FIXTURE_DB = _first_existing([
    os.environ.get("IR_FIXTURE_DB"),
    SCRIPT_DIR / "fixture.sqlite",
    Path.cwd() / "fixture.sqlite",
    _binding_root("edgar_root") / (".artifacts/document_acquisition/"
                   "fixtures/fix-renderer-10k-htm/fixture.sqlite"),
])
PANEL_CSV = _first_existing([
    SCRIPT_DIR / "derivatives_data.csv",
    REPO / "data/oracle/derivatives_data.csv",
    Path.cwd() / "derivatives_data.csv",
])
REGISTER_CSV = _first_existing([
    SCRIPT_DIR / "knowns.csv",
    REPO / "register/knowns.csv",
    Path.cwd() / "knowns.csv",
])
OUT_JSON = Path(os.environ.get("IR_OUT", SCRIPT_DIR / "ir-pass3-data.json"))


# HTML -> text, inlined from pass 1 (itself from mining/mine_pilot.py).
class _TextExtractor(HTMLParser):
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
    parser = _TextExtractor()
    parser.feed(text)
    return " ".join("".join(parser.parts).split())


TOKEN_RE = re.compile(r"[a-z]+")

# ---------------------------------------------------------------------------
# Forms — pass 1 definitions, unchanged.
# ---------------------------------------------------------------------------

def P(*positions):
    return tuple(frozenset(p) if isinstance(p, (list, tuple)) else frozenset([p])
                 for p in positions)


PHRASES = {
    "ph_irs":        P("interest", "rate", ["swap", "swaps"]),
    "ph_ircap":      P("interest", "rate", ["cap", "caps"]),
    "ph_irfloor":    P("interest", "rate", ["floor", "floors"]),
    "ph_ircollar":   P("interest", "rate", ["collar", "collars"]),
    "ph_irfuture":   P("interest", "rate", ["future", "futures"]),
    "ph_tlock":      P("treasury", ["lock", "locks"]),
    "ph_swapagr":    P(["swap", "swaps"], ["agreement", "agreements"]),
}
TERMS = {
    "t_swaption": {"swaption", "swaptions"},
    "t_swap": {"swap", "swaps"},
    "t_cap": {"cap", "caps"},
    "t_floor": {"floor", "floors"},
    "t_collar": {"collar", "collars"},
}
OPERANDS = {
    "swap": TERMS["t_swap"],
    "cap": TERMS["t_cap"],
    "floor": TERMS["t_floor"],
    "collar": TERMS["t_collar"],
    "ir": P("interest", "rate"),
    "designated": {"designated"},
    "notional": {"notional"},
    "fairvalue": P("fair", "value"),
    "outstanding": {"outstanding"},
    "fwdstart": P("forward", "starting"),
}
NEARS = []  # (form_name, operand_a, operand_b, width)
for w in (20, 35):
    for anch in ("designated", "notional", "fairvalue", "outstanding"):
        NEARS.append((f"n_swap_{anch}_w{w}", "swap", anch, w))
for w in (3, 6, 10):
    for instr in ("swap", "cap", "floor", "collar"):
        NEARS.append((f"n_ir_{instr}_w{w}", "ir", instr, w))
for w in (10, 20):
    NEARS.append((f"n_fwdstart_swap_w{w}", "fwdstart", "swap", w))

ANCHORS20 = [f"n_swap_{a}_w20" for a in ("notional", "designated", "outstanding", "fairvalue")]
ANCHORS35 = [f"n_swap_{a}_w35" for a in ("notional", "designated", "outstanding", "fairvalue")]
NICHE = ["ph_tlock", "ph_irfuture", "t_swaption", "ph_ircollar", "n_ir_collar_w6", "ph_swapagr"]

# ---------------------------------------------------------------------------
# Pass 3 forms: zero lexicon, AOCI windows, equity-style cap, sentences.
# ---------------------------------------------------------------------------

ZERO_RXS = [
    re.compile(r"\bno (interest rate )?(swaps?|swap agreements?|derivatives?|derivative instruments?|hedging instruments?)\b[^.]{0,50}?\boutstanding\b", re.I),
    re.compile(r"\bno outstanding (interest rate )?(swaps?|derivatives?)\b", re.I),
    re.compile(r"\b(did|does|do) not (have|hold) any (interest rate )?(swaps?|derivatives?|derivative instruments?)\b", re.I),
    re.compile(r"\bhad no (interest rate )?(swaps?|derivatives?)\b[^.]{0,40}?\boutstanding\b", re.I),
    re.compile(r"\b(swaps?|derivative instruments|derivatives) (were |was )?(none|nil)\b", re.I),
    re.compile(r"\bno (interest rate )?swap agreements? (were )?outstanding\b", re.I),
    re.compile(r"\bthere (were|was) no (interest rate )?(swaps?|swap agreements?|derivatives?)\b", re.I),
]
YE_RX = re.compile(r"at (the )?(fiscal )?year[- ]end|at december 31|as of december 31|at [a-z]+ \d{1,2},? \d{4}|as of [a-z]+ \d{1,2},? \d{4}", re.I)

AOCI_RX = re.compile(r"(accumulated )?other comprehensive (income|loss)", re.I)
RECLASS_RX = re.compile(r"reclassif", re.I)
AOCI_POS_RX = re.compile(r"outstanding|notional|fair value|carrying|position", re.I)

EQCAP_RX = re.compile(r"\b(small|mid|large|micro|mega)[-\s]?cap\b|capitali[sz]ation|\bcap rate\b|\bcap on\b|\bcap of\b|price cap\b", re.I)

SENT_SPLIT_RX = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
CARRIER_SENT_RX = re.compile(r"\bswaps?\b|interest[\s-]+rate", re.I)

# ---------------------------------------------------------------------------
# Mechanism classes — pass 1's MECH, same order, unchanged.
# ---------------------------------------------------------------------------

MECH = [
    ("NONUSE", re.compile(r"(does|do|did|has|have|had) not (use|enter|hold|engage|utili[sz]e|employ)"
                          r"|not (use|enter into|hold) (any )?(interest rate )?(derivative|swap)"
                          r"|\bno (interest rate )?(derivative|swaps?)\b"
                          r"|(has|have|had) not entered|not entered into", re.I)),
    ("POT", re.compile(r"from time to time|may (enter|use|utili[sz]e|employ)|could (enter|use)"
                       r"|might (enter|use)|in the future|opportunistic", re.I)),
    ("HIST_TERM", re.compile(r"terminat|settled|expired|matured|unwind|derecogni|de-designat"
                             r"|discontinu|were terminated|no longer (outstanding|have)", re.I)),
    ("POLICY", re.compile(r"polic(y|ies)|in accordance with (sfac|asc|fas|statement of financial)"
                          r"|accounting polic", re.I)),
    ("POSITION", re.compile(r"\$|notional|outstanding|fair value|designated|aggregate", re.I)),
]

YEAR_RX = re.compile(r"\b(?:19|20)\d{2}\b")
IR_RX = re.compile(r"interest[\s-]+rate", re.I)
SWAP_RX = re.compile(r"\bswaps?\b", re.I)

# ---------------------------------------------------------------------------
# Cap/floor occurrence classification.
# ---------------------------------------------------------------------------

MKTCAP_RX = re.compile(r"market\s+cap(italization)?", re.I)
FLOORSPACE_RX = re.compile(
    r"\b(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|"
    r"ground|top|main|upper|lower|mezzanine)\s+floors?\b"
    r"|floors?\s+(space|area|plan|plans)\b"
    r"|square\s+feet"
    r"|floors?\s+of\s+(the\s+)?(building|premises|facility)"
    r"|lease[ds]?\b[^.]{0,60}\bfloors?\b", re.I)
DEBT_RX = re.compile(r"credit\s+(agreement|facility)|term\s+loan|revolving\s+(credit|loan)"
                     r"|loan\s+agreement|senior\s+credit|borrowings?\s+under", re.I)
RATE_RX = re.compile(r"libor|prime\s+rate|interest\s+rate|base\s+rate|eurodollar"
                     r"|adjusted\s+libo", re.I)
CAP_RX = re.compile(r"\bcaps?\b", re.I)
FLOOR_RX = re.compile(r"\bfloors?\b", re.I)

OTHER_SCREENS = {
    "weather": re.compile(r"weather (derivative|swap|contract)", re.I),
    "catastrophe": re.compile(r"catastrophe (swap|derivative)", re.I),
    "longevity": re.compile(r"(longevity|mortality) (swap|derivative)", re.I),
    "freight": re.compile(r"freight (derivative|forward)|forward freight", re.I),
    "carbon_emissions": re.compile(r"(carbon|emission[s]? allowance) (derivative|forward|swap|future)", re.I),
    "inflation_swap": re.compile(r"inflation (swap|derivative)", re.I),
    "variance_swap": re.compile(r"variance swap", re.I),
    "correlation_swap": re.compile(r"correlation swap", re.I),
    "total_return_swap": re.compile(r"total return swap", re.I),
}


def era_of(year: int) -> str:
    if year < 2001:
        return "pre133"
    if year <= 2008:
        return "fas133"
    if year <= 2012:
        return "fas161"
    if year <= 2018:
        return "offsetting"
    return "asu2017-12"


def phrase_positions(tokens, spec):
    k = len(spec)
    out = []
    for i in range(len(tokens) - k + 1):
        if all(tokens[i + j] in spec[j] for j in range(k)):
            out.append(i)
    return out


def operand_positions(tokens, spec):
    if isinstance(spec, (set, frozenset)):
        return [(i, i + 1) for i, t in enumerate(tokens) if t in spec]
    return [(i, i + len(spec)) for i in phrase_positions(tokens, spec)]


def near_fires(spans_a, spans_b, width):
    if not spans_a or not spans_b:
        return False
    starts_b = sorted(s for s, _ in spans_b)
    for s, e in spans_a:
        k = bisect.bisect_left(starts_b, s)
        for j in (k - 1, k):
            if 0 <= j < len(spans_b):
                bs, be = spans_b[j]
                gap = max(bs - e, s - be)
                if gap <= width:
                    return True
    return False


def classify_window(win: str) -> str:
    for name, rx in MECH:
        if rx.search(win):
            return name
    return "OTHER"


def window_year_class(win: str, fy: int) -> str:
    """Year-anchor category of one carrier window."""
    mech = classify_window(win)
    if mech == "NONUSE":
        return "WEAK_NONUSE"
    if mech == "POT":
        return "WEAK_POT"
    if mech == "POLICY":
        return "WEAK_POLICY"
    if mech == "HIST_TERM":
        return "HISTORICAL"
    years = {int(y) for y in YEAR_RX.findall(win)}
    if fy in years:
        return "CURRENT_FY"
    if years and max(years) > fy:
        return "CURRENT_FUTURE"
    if years:
        return "HISTORICAL"
    return "CURRENT_UNANCHORED"


def classify_occurrence(win: str, leaf: str) -> tuple[str, dict]:
    """Single label (priority order) + independent flags for one
    cap/floor occurrence window."""
    flags = {
        "mktcap": bool(MKTCAP_RX.search(win)) if leaf == "cap" else False,
        "eqcap": bool(EQCAP_RX.search(win)) if leaf == "cap" else False,
        "floorspace": bool(FLOORSPACE_RX.search(win)) if leaf == "floor" else False,
        "debt": bool(DEBT_RX.search(win)),
        "rate": bool(RATE_RX.search(win)),
    }
    if flags["eqcap"]:
        label = "EQCAP"
    elif flags["mktcap"]:
        label = "MKTCAP"
    elif flags["floorspace"]:
        label = "FLOORSPACE"
    elif flags["debt"] and flags["rate"]:
        label = "DEBT_FEATURE"
    elif flags["rate"]:
        label = "IR_CONTEXT"
    else:
        label = "OTHER"
    return label, flags


def main() -> int:
    # --- references ------------------------------------------------------
    panel = {}
    with open(PANEL_CSV) as fh:
        for r in csv.DictReader(fh):
            if r["ir_user"] in ("0", "1") and r["year"]:
                panel[(int(r["cik"]), int(r["year"]))] = int(r["ir_user"])
    register = {}
    with open(REGISTER_CSV) as fh:
        for r in csv.DictReader(fh):
            if r["risk_class"] != "ir":
                continue
            st = r["state"]
            state = ("ACTIVE_YE" if st.startswith("ACTIVE_YE") else
                     "INACTIVE" if st.startswith("INACTIVE") else
                     "EXITED_YE" if st.startswith("EXITED_YE") else "UNRESOLVED")
            register[r["accession"]] = {"state": state, "cik": int(r["cik"]),
                                        "fy": int(r["fiscal_year"])}

    # --- load fixtures ---------------------------------------------------
    con = sqlite3.connect(f"file:{FIXTURE_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, form, filing_date, report_date, body_sha256 FROM cases"
    ).fetchall()
    dctx = zstandard.ZstdDecompressor()

    form_docs: dict[str, set] = defaultdict(set)
    doc_meta: dict[str, dict] = {}
    doc_fired: dict[str, set] = {}
    ir_phrase_docs: set = set()  # docs containing the "interest rate" phrase at all
    # per-doc carrier-window year profiles: acc -> Counter of categories
    win_profiles: dict[str, Counter] = {}
    # pass 3: per-doc carrier-sentence year profiles, zero hits, AOCI forms
    sent_profiles: dict[str, Counter] = {}
    zero_hits: dict[str, list] = {}
    aoci_docs: dict[str, set] = defaultdict(set)
    # cap/floor occurrences: leaf -> acc -> [labels]; plus flag totals
    cf_labels: dict[str, dict[str, list]] = {"cap": defaultdict(list), "floor": defaultdict(list)}
    cf_flags: dict[str, Counter] = {"cap": Counter(), "floor": Counter()}
    other_hits: list[dict] = []
    failures = []

    for idx, case in enumerate(cases):
        if idx % 100 == 0:
            print(f"progress: {idx}/{len(cases)} docs", flush=True)
        acc = case["accession"]
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (case["body_sha256"],)).fetchone()
        if blob is None:
            failures.append(acc)
            continue
        try:
            raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        except Exception:
            failures.append(acc)
            continue
        text = html_to_text(raw)
        toks = TOKEN_RE.findall(text.lower())
        cik = int(acc.split("-")[0])
        fy = int((case["report_date"] or "0000")[:4])
        doc_meta[acc] = {"cik": cik, "fy": fy, "era": era_of(fy), "form": case["form"],
                         "panel_ir": panel.get((cik, fy)),
                         "register": register.get(acc, {}).get("state")}
        fired = set()
        for name, spec in PHRASES.items():
            if phrase_positions(toks, spec):
                fired.add(name)
        for name, words in TERMS.items():
            if any(t in words for t in toks):
                fired.add(name)
        spans = {op: operand_positions(toks, spec) for op, spec in OPERANDS.items()}
        if spans["ir"]:
            ir_phrase_docs.add(acc)
        for name, a, b, w in NEARS:
            if near_fires(spans[a], spans[b], w):
                fired.add(name)
        for name in fired:
            form_docs[name].add(acc)
        doc_fired[acc] = fired

        # --- carrier windows -> year-anchor profile ----------------------
        gate_forms = {"n_ir_swap_w6", "ph_irs"} | set(ANCHORS20)
        if fired & gate_forms:
            centers = [m.span() for m in IR_RX.finditer(text)]
            centers += [m.span() for m in SWAP_RX.finditer(text)]
            centers.sort()
            wins: list[str] = []
            last_end = -1
            for s, e in centers:
                if s < last_end:  # overlapping window already taken
                    continue
                wins.append(text[max(0, s - 600): e + 600])
                last_end = e + 600
                if len(wins) >= 16:
                    break
            prof = Counter(window_year_class(w, fy) for w in wins)
            win_profiles[acc] = prof

        # --- pass 3: carrier sentences -> sentence-scale year profile -----
        sents = SENT_SPLIT_RX.split(text)
        csents = [s for s in sents if CARRIER_SENT_RX.search(s)][:120]
        if csents:
            prof = Counter()
            for s in csents:
                mech = classify_window(s)
                if mech == "NONUSE":
                    prof["WEAK_NONUSE"] += 1
                elif mech == "POT":
                    prof["WEAK_POT"] += 1
                elif mech == "POLICY":
                    prof["WEAK_POLICY"] += 1
                elif mech == "HIST_TERM":
                    prof["HISTORICAL"] += 1
                else:
                    years = {int(y) for y in YEAR_RX.findall(s)}
                    if fy in years:
                        prof["CURRENT_FY"] += 1
                    elif years and max(years) > fy:
                        prof["CURRENT_FUTURE"] += 1
                    elif years:
                        prof["HISTORICAL"] += 1
                    else:
                        prof["CURRENT_UNANCHORED"] += 1
            sent_profiles[acc] = prof

        # --- pass 3: current-year-zero sentences ---------------------------
        zh = []
        for s in sents:
            if any(rx.search(s) for rx in ZERO_RXS):
                years = {int(y) for y in YEAR_RX.findall(s)}
                if fy in years:
                    zh.append("zero_fy")
                elif YE_RX.search(s):
                    zh.append("zero_ye_phrase")
                else:
                    zh.append("zero_unanchored")
        if zh:
            zero_hits[acc] = zh

        # --- pass 3: AOCI windows ------------------------------------------
        for m in AOCI_RX.finditer(text):
            win = text[max(0, m.start() - 350): m.end() + 350]
            if not SWAP_RX.search(win):
                continue
            aoci_docs[acc].add("aoci_swap")
            if RECLASS_RX.search(win):
                aoci_docs[acc].add("aoci_reclass_swap")
                if not AOCI_POS_RX.search(win):
                    aoci_docs[acc].add("aoci_residue_sig")

        # --- cap/floor occurrence classification --------------------------
        for leaf, rx in (("cap", CAP_RX), ("floor", FLOOR_RX)):
            occ = list(rx.finditer(text))
            if not occ:
                continue
            for m in occ[:60]:
                win = text[max(0, m.start() - 350): m.end() + 350]
                label, flags = classify_occurrence(win, leaf)
                cf_labels[leaf][acc].append(label)
                for k, v in flags.items():
                    if v:
                        cf_flags[leaf][k] += 1
            if len(occ) > 60:
                cf_flags[leaf]["occ_truncated_docs"] += 1
            cf_flags[leaf]["occ_total"] += len(occ)

        # --- other-class specimen screen ----------------------------------
        for label, rx in OTHER_SCREENS.items():
            m = rx.search(text)
            if m:
                snippet = " ".join(text[max(0, m.start() - 160): m.end() + 160].split())
                other_hits.append({"class_screen": label, "accession": acc,
                                   "cik": cik, "fy": fy, "snippet": snippet})

    # --- pricing helpers ---------------------------------------------------
    def price(fired_docs):
        joined = {a: m for a, m in doc_meta.items() if m["panel_ir"] is not None}
        tp = fp = fn = tn = 0
        for a, m in joined.items():
            f = a in fired_docs
            if f and m["panel_ir"] == 1:
                tp += 1
            elif f:
                fp += 1
            elif m["panel_ir"] == 1:
                fn += 1
            else:
                tn += 1
        reg = Counter()
        for a, m in doc_meta.items():
            if m["register"]:
                reg[(m["register"], a in fired_docs)] += 1
        out = {"panel": {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "joined": len(joined),
                         "precision": round(tp / (tp + fp), 4) if tp + fp else None,
                         "recall": round(tp / (tp + fn), 4) if tp + fn else None},
               "register": {f"{k[0]}|{'fired' if k[1] else 'silent'}": v
                            for k, v in sorted(reg.items())}}
        return out

    def price_eras(fired_docs):
        by_era: dict[str, dict] = {}
        joined = {a: m for a, m in doc_meta.items() if m["panel_ir"] is not None}
        for era in sorted({m["era"] for m in joined.values()}):
            sub = {a: m for a, m in joined.items() if m["era"] == era}
            tp = sum(1 for a, m in sub.items() if a in fired_docs and m["panel_ir"] == 1)
            fp = sum(1 for a, m in sub.items() if a in fired_docs and m["panel_ir"] == 0)
            fn = sum(1 for a, m in sub.items() if a not in fired_docs and m["panel_ir"] == 1)
            by_era[era] = {"joined": len(sub), "tp": tp, "fp": fp, "fn": fn}
        return by_era

    def U(*names):
        out: set = set()
        for n in names:
            out |= form_docs.get(n, set())
        return out

    def I(*names):
        out = None
        for n in names:
            out = set(form_docs.get(n, set())) if out is None else out & form_docs.get(n, set())
        return out or set()

    # --- combinations ------------------------------------------------------
    C_near = U("n_ir_swap_w6")
    C_phr = U("ph_irs")
    C = C_near | C_phr
    any20 = U(*ANCHORS20)
    ge2_20 = {a for a, f in doc_fired.items() if len(f & set(ANCHORS20)) >= 2}
    all20 = I(*ANCHORS20)
    F = U("n_fwdstart_swap_w10")
    N = U(*NICHE)

    combos: dict[str, set] = {
        "C_near (n_ir_swap_w6)": C_near,
        "C_phrase (ph_irs)": C_phr,
        "C (carrier union)": C,
        "C & any-anchor20": C & any20,
        "C & >=2-anchors20": C & ge2_20,
        "C & all-anchors20": C & all20,
        "C | any-anchor20": C | any20,
        "F (fwdstart w10)": F,
        "C | F": C | F,
        "N (niche union)": N,
        "C | N": C | N,
        "HEAD (C | F | N)": C | F | N,
        "HEAD & any-anchor20": (C | F | N) & any20,
        "HEAD & >=2-anchors20": (C | F | N) & ge2_20,
        "(C | F) & any-anchor20": (C | F) & any20,
        "any-anchor20 alone": any20,
    }
    for anch in ANCHORS20:
        combos[f"C & {anch}"] = C & U(anch)
    for anch in ("n_swap_notional_w35", "n_swap_designated_w35"):
        combos[f"C & {anch} (sensitivity)"] = C & U(anch)
    # pass 3: full w35 gate family
    any35 = U(*ANCHORS35)
    ge2_35 = {a for a, f in doc_fired.items() if len(f & set(ANCHORS35)) >= 2}
    all35 = I(*ANCHORS35)
    combos["C & any-anchor35"] = C & any35
    combos["C & >=2-anchors35"] = C & ge2_35
    combos["C & all-anchors35"] = C & all35
    for anch in ANCHORS35:
        combos[f"C & {anch}"] = C & U(anch)

    combo_results = {}
    for name, docs in combos.items():
        entry = {"docs": len(docs), **price(docs)}
        combo_results[name] = entry
    for name in ("C (carrier union)", "C & any-anchor20", "HEAD (C | F | N)",
                 "HEAD & any-anchor20"):
        combo_results[name]["panel_by_era"] = price_eras(combos[name])

    # marginal contributions over C
    marginals = {}
    for add_name, add_set in (("F", F), ("N", N), ("F|N", F | N)):
        extra = add_set - C
        joined_extra = {a for a in extra if doc_meta[a]["panel_ir"] is not None}
        reg_extra = Counter(doc_meta[a]["register"] for a in extra if doc_meta[a]["register"])
        marginals[add_name] = {
            "extra_docs_over_C": len(extra),
            "extra_panel_tp": sum(1 for a in joined_extra if doc_meta[a]["panel_ir"] == 1),
            "extra_panel_fp": sum(1 for a in joined_extra if doc_meta[a]["panel_ir"] == 0),
            "extra_register": dict(reg_extra),
        }

    # --- year-anchor stage ---------------------------------------------------
    CUR_STRICT = {"CURRENT_FY"}
    CUR_MID = {"CURRENT_FY", "CURRENT_UNANCHORED", "CURRENT_FUTURE"}
    CUR_NOFUT = {"CURRENT_FY", "CURRENT_UNANCHORED"}

    def ya_apply(gate_docs, keep_cats):
        kept, elim_active, elim_exited = set(), [], []
        for a in gate_docs:
            prof = win_profiles.get(a)
            if prof is None:  # no windows profiled -> carried, not eliminated
                kept.add(a)
                continue
            if sum(prof[c] for c in keep_cats) > 0:
                kept.add(a)
            else:
                st = doc_meta[a]["register"]
                if st == "ACTIVE_YE":
                    elim_active.append(a)
                elif st == "EXITED_YE":
                    elim_exited.append(a)
        return kept, elim_active, elim_exited

    ya_results = {}
    gates = {
        "C": C,
        "C & any-anchor20": C & any20,
        "C & >=2-anchors20": C & ge2_20,
        "HEAD": C | F | N,
        "HEAD & any-anchor20": (C | F | N) & any20,
    }
    stages = {"YA_strict (FY-anchored only)": CUR_STRICT,
              "YA_mid (FY + unanchored + future)": CUR_MID,
              "YA_nofuture (FY + unanchored)": CUR_NOFUT}
    for gname, gdocs in gates.items():
        ya_results[gname] = {"gate": {"docs": len(gdocs), **price(gdocs)}, "stages": {}}
        for sname, cats in stages.items():
            kept, ea, ee = ya_apply(gdocs, cats)
            pr = price(kept)
            inact_before = sum(1 for a in gdocs if doc_meta[a]["register"] == "INACTIVE")
            inact_kept = sum(1 for a in kept if doc_meta[a]["register"] == "INACTIVE")
            ya_results[gname]["stages"][sname] = {
                "kept_docs": len(kept), **pr,
                "register_inactive_eliminated": inact_before - inact_kept,
                "register_inactive_before": inact_before,
                "false_eliminations_active": ea,
                "exited_eliminated": ee,
            }

    # register window profiles (all register docs that were profiled)
    reg_profiles = {}
    for a, m in doc_meta.items():
        if m["register"] and a in win_profiles:
            reg_profiles[a] = {"state": m["register"], "fy": m["fy"],
                               "profile": dict(win_profiles[a])}
    # population window-profile totals over gated docs
    pop_profile = Counter()
    for a in (C | any20):
        if a in win_profiles:
            pop_profile.update(win_profiles[a])

    # --- caps/floors separation ----------------------------------------------
    NOT_CLASSES = {"MKTCAP", "FLOORSPACE", "DEBT_FEATURE"}
    cf_results = {}
    for leaf in ("cap", "floor"):
        labels = cf_labels[leaf]
        base = set(labels)
        occ_labels = Counter()
        for labs in labels.values():
            occ_labels.update(labs)
        ctx_win = {a for a in base if "IR_CONTEXT" in labels[a]}
        surv_not = {a for a in base
                    if any(l not in NOT_CLASSES for l in labels[a])}
        surv_not_nodebt = {a for a in base
                           if any(l not in {"MKTCAP", "FLOORSPACE"} for l in labels[a])}
        surv_not_eq = {a for a in base
                       if any(l not in NOT_CLASSES | {"EQCAP"} for l in labels[a])}
        elim_all = {a for a in base
                    if all(l in NOT_CLASSES for l in labels[a])}
        carried = base - ctx_win - surv_not
        sep_sets = {
            "leaf alone": base,
            "S_ctx_win (IR-context occurrence)": ctx_win,
            "S_notstack (survives NOT mktcap/floorspace/debt)": surv_not,
            "S_notstack_nodebt (survives NOT mktcap/floorspace)": surv_not_nodebt,
            "S_notstack_eq (survives NOT mktcap/floorspace/debt/eqcap)": surv_not_eq,
            "S_ctx_win | S_notstack": ctx_win | surv_not,
            "S_ctx_win | S_notstack_eq": ctx_win | surv_not_eq,
        }
        entry = {
            "docs_base": len(base),
            "occ_total": cf_flags[leaf]["occ_total"],
            "occ_labels": dict(occ_labels),
            "occ_flags": {k: v for k, v in cf_flags[leaf].items() if k != "occ_total"},
            "eliminated_by_notstack": len(elim_all),
            "carried_other_only": len(carried),
            "separators": {},
        }
        for sname, sdocs in sep_sets.items():
            entry["separators"][sname] = {"docs": len(sdocs), **price(sdocs)}
        # per-NOT-class occurrence elimination counts
        entry["occ_eliminated_by_class"] = {
            c: occ_labels.get(c, 0) for c in sorted(NOT_CLASSES | {"EQCAP"})}
        # register detail: leaf docs by state, kept under S_ctx_win|S_notstack
        reg_detail = Counter()
        for a in base:
            st = doc_meta[a]["register"]
            if st:
                reg_detail[(st, a in (ctx_win | surv_not))] += 1
        entry["register_leaf_docs"] = {f"{k[0]}|{'kept' if k[1] else 'dropped'}": v
                                      for k, v in sorted(reg_detail.items())}
        cf_results[leaf] = entry

    # filing-level context conjunction for cap/floor: leaf docs that
    # carry the "interest rate" phrase anywhere in the filing.
    cf_ctx_file = {}
    for leaf in ("cap", "floor"):
        sdocs = set(cf_labels[leaf]) & ir_phrase_docs
        cf_ctx_file[leaf] = {"docs": len(sdocs), **price(sdocs)}

    # marginal value of separated cap/floor over the carrier
    sep_cf = set()
    for leaf in ("cap", "floor"):
        labels = cf_labels[leaf]
        sep_cf |= {a for a in labels
                   if "IR_CONTEXT" in labels[a]
                   or any(l not in NOT_CLASSES for l in labels[a])}
    extra_cf = sep_cf - C
    cf_marginal = {
        "separated_capfloor_docs": len(sep_cf),
        "extra_over_C": len(extra_cf),
        "extra_panel_tp": sum(1 for a in extra_cf if doc_meta[a]["panel_ir"] == 1),
        "extra_panel_fp": sum(1 for a in extra_cf if doc_meta[a]["panel_ir"] == 0),
        "extra_register": dict(Counter(doc_meta[a]["register"] for a in extra_cf
                                       if doc_meta[a]["register"])),
        "extra_register_active_accessions": sorted(
            a for a in extra_cf if doc_meta[a]["register"] == "ACTIVE_YE"),
    }

    # =======================================================================
    # PASS 3 SECTIONS
    # =======================================================================

    # --- per-doc fired sets (panel-joined + register docs) -----------------
    headline = ["C (carrier union)", "C & any-anchor20", "C & >=2-anchors20",
                "C & any-anchor35", "C & >=2-anchors35", "HEAD (C | F | N)"]
    per_doc = {}
    for a, m in doc_meta.items():
        if m["panel_ir"] is None and not m["register"]:
            continue
        per_doc[a] = {
            "cik": m["cik"], "fy": m["fy"], "era": m["era"],
            "panel_ir": m["panel_ir"], "register": m["register"],
            "fired": sorted(doc_fired[a]),
            "combos": {h: (a in combos[h]) for h in headline},
            "win_profile": dict(win_profiles.get(a, {})),
            "sent_profile": dict(sent_profiles.get(a, {})),
            "zero": zero_hits.get(a, []),
            "aoci": sorted(aoci_docs.get(a, set())),
        }
    # the anchor gates' ACTIVE cost, named (pass-2 defect closed)
    gate_cost = {}
    for gname in ("C & any-anchor20", "C & >=2-anchors20", "C & any-anchor35",
                  "C & >=2-anchors35"):
        lost = sorted(a for a in C
                      if a not in combos[gname]
                      and doc_meta[a]["register"] == "ACTIVE_YE")
        gate_cost[gname] = {"active_lost_named": lost,
                            "active_lost": len(lost)}

    # --- subset year-anchor re-pricing --------------------------------------
    def ya_on(profiles, docs, keep_cats):
        kept, elim = set(), []
        for a in docs:
            prof = profiles.get(a)
            if prof is None:
                kept.add(a)
                continue
            if sum(prof[c] for c in keep_cats) > 0:
                kept.add(a)
            else:
                elim.append(a)
        return kept, elim

    def elim_report(gate_docs, profiles, keep_cats):
        kept, elim = ya_on(profiles, gate_docs, keep_cats)
        by_state = Counter(doc_meta[a]["register"] for a in elim
                           if doc_meta[a]["register"])
        return {"kept_docs": len(kept), **price(kept),
                "eliminated_by_register_state": dict(by_state),
                "false_elim_active_named": sorted(
                    a for a in elim if doc_meta[a]["register"] == "ACTIVE_YE"),
                "inactive_eliminated": by_state.get("INACTIVE", 0)}

    CUR_SETS = {"strict_FY": CUR_STRICT, "mid_FY+unanch+future": CUR_MID,
                "nofuture_FY+unanch": CUR_NOFUT}
    win_total = {a: sum(p.values()) for a, p in win_profiles.items()}
    sent_total = {a: sum(p.values()) for a, p in sent_profiles.items()}

    def has_current(prof):
        return prof and sum(prof[c] for c in CUR_MID) > 0

    subsets = {
        "all_carrier": set(C),
        "sparse_window (<=3 carrier windows)":
            {a for a in C if win_total.get(a, 0) <= 3},
        "sparse_sentence (<=5 carrier sentences)":
            {a for a in C if sent_total.get(a, 0) <= 5},
        "histonly_window (no current windows)":
            {a for a in C if a in win_profiles and not has_current(win_profiles[a])},
        "histonly_sentence (no current sentences)":
            {a for a in C if a in sent_profiles and not has_current(sent_profiles[a])},
    }
    subset_ya = {}
    for sname, sdocs in subsets.items():
        comp = Counter(doc_meta[a]["register"] for a in sdocs
                       if doc_meta[a]["register"])
        entry = {"docs": len(sdocs),
                 "register_composition": dict(comp),
                 "panel": price(sdocs)["panel"],
                 "window_scale": {}, "sentence_scale": {}}
        for vname, cats in CUR_SETS.items():
            entry["window_scale"][vname] = elim_report(sdocs, win_profiles, cats)
            entry["sentence_scale"][vname] = elim_report(sdocs, sent_profiles, cats)
        subset_ya[sname] = entry

    # --- current-year-zero keep ----------------------------------------------
    zero_sets = {
        "zero_any": set(zero_hits),
        "zero_anchored (fy token or year-end phrase)":
            {a for a, h in zero_hits.items()
             if any(x in ("zero_fy", "zero_ye_phrase") for x in h)},
        "zero_fy_token": {a for a, h in zero_hits.items() if "zero_fy" in h},
        "zero_unanchored_only":
            {a for a, h in zero_hits.items()
             if all(x == "zero_unanchored" for x in h)},
    }
    zero_results = {}
    for zname, zdocs in zero_sets.items():
        flip = zdocs & C  # carrier docs the zero would flip to INACTIVE
        zero_results[zname] = {
            "docs": len(zdocs), **price(zdocs),
            "carrier_docs_flipped": len(flip),
            "flip_register": dict(Counter(doc_meta[a]["register"] for a in flip
                                          if doc_meta[a]["register"])),
            "flip_active_named": sorted(a for a in flip
                                        if doc_meta[a]["register"] == "ACTIVE_YE"),
            "flip_exited_named": sorted(a for a in flip
                                        if doc_meta[a]["register"] == "EXITED_YE"),
        }

    # --- AOCI forms ------------------------------------------------------------
    aoci_sets = {
        "aoci_swap": {a for a, s in aoci_docs.items() if "aoci_swap" in s},
        "aoci_reclass_swap": {a for a, s in aoci_docs.items()
                              if "aoci_reclass_swap" in s},
        "aoci_residue_sig": {a for a, s in aoci_docs.items()
                             if "aoci_residue_sig" in s},
        "aoci_residue_only (residue sig, no other aoci form)":
            {a for a, s in aoci_docs.items() if s == {"aoci_residue_sig"}},
    }
    aoci_results = {}
    for aname, adocs in aoci_sets.items():
        aoci_results[aname] = {"docs": len(adocs), **price(adocs)}
    aoci_results["C & aoci_swap"] = {"docs": len(C & aoci_sets["aoci_swap"]),
                                     **price(C & aoci_sets["aoci_swap"])}
    aoci_results["C & aoci_reclass_swap"] = {
        "docs": len(C & aoci_sets["aoci_reclass_swap"]),
        **price(C & aoci_sets["aoci_reclass_swap"])}
    # carrier docs whose ONLY corroboration is the residue signature:
    # carrier + residue sig + no anchor at either width
    residue_only_carrier = {a for a in C
                            if "aoci_residue_sig" in aoci_docs.get(a, set())
                            and a not in any20 and a not in any35}
    aoci_results["C + residue_sig + no anchor (either width)"] = {
        "docs": len(residue_only_carrier), **price(residue_only_carrier),
        "named_register": {a: doc_meta[a]["register"]
                           for a in sorted(residue_only_carrier)
                           if doc_meta[a]["register"]}}
    aoci_results["register_docs_with_aoci_forms"] = {
        a: {"state": doc_meta[a]["register"], "forms": sorted(aoci_docs[a])}
        for a in sorted(aoci_docs) if doc_meta[a]["register"]}

    # --- EXITED ratio at sentence scale ---------------------------------------
    ratio_results = {}
    for thr in (0.5, 1.0, 2.0):
        flagged = set()
        for a in C:
            prof = sent_profiles.get(a)
            if not prof:
                continue
            hist = prof.get("HISTORICAL", 0)
            cur = sum(prof[c] for c in ("CURRENT_FY", "CURRENT_UNANCHORED",
                                        "CURRENT_FUTURE"))
            if cur == 0 and hist > 0:
                flagged.add(a)
            elif cur > 0 and hist / cur > thr:
                flagged.add(a)
        ratio_results[f"hist/cur > {thr} (or cur=0, hist>0)"] = {
            "docs": len(flagged), **price(flagged),
            "named_register": {a: doc_meta[a]["register"]
                               for a in sorted(flagged)
                               if doc_meta[a]["register"]}}

    # --- era x band pricing ------------------------------------------------------
    def band_of(a):
        n = sent_total.get(a, 0)
        if n == 0:
            return "none"
        if n <= 5:
            return "sparse"
        if n <= 15:
            return "mid"
        return "dense"

    era_band = {}
    for gname in ("C (carrier union)", "C & >=2-anchors20", "C & >=2-anchors35"):
        gdocs = combos[gname]
        cells = {}
        joined = {a: m for a, m in doc_meta.items() if m["panel_ir"] is not None}
        for era in sorted({m["era"] for m in joined.values()}):
            for band in ("sparse", "mid", "dense", "none"):
                sub = {a: m for a, m in joined.items()
                       if m["era"] == era and band_of(a) == band}
                if not sub:
                    continue
                tp = sum(1 for a, m in sub.items() if a in gdocs and m["panel_ir"] == 1)
                fp = sum(1 for a, m in sub.items() if a in gdocs and m["panel_ir"] == 0)
                fn = sum(1 for a, m in sub.items() if a not in gdocs and m["panel_ir"] == 1)
                tn = len(sub) - tp - fp - fn
                reg = Counter(doc_meta[a]["register"] for a in sub
                              if doc_meta[a]["register"])
                regf = Counter(doc_meta[a]["register"] for a in sub
                               if doc_meta[a]["register"] and a in gdocs)
                cells[f"{era}|{band}"] = {
                    "joined": len(sub), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                    "precision": round(tp / (tp + fp), 4) if tp + fp else None,
                    "recall": round(tp / (tp + fn), 4) if tp + fn else None,
                    "register_in_cell": dict(reg),
                    "register_fired": dict(regf)}
        era_band[gname] = cells

    pass3 = {
        "per_doc_fired_sets": per_doc,
        "gate_active_cost_named": gate_cost,
        "subset_year_anchor": subset_ya,
        "zero_keep": zero_results,
        "aoci_forms": aoci_results,
        "exited_ratio_sentence": ratio_results,
        "era_band": era_band,
    }

    out = {
        "n_cases": len(cases), "n_docs": len(doc_meta), "failures": failures,
        "panel_joined": sum(1 for m in doc_meta.values() if m["panel_ir"] is not None),
        "panel_joined_pos": sum(1 for m in doc_meta.values() if m["panel_ir"] == 1),
        "register_docs": sum(1 for m in doc_meta.values() if m["register"]),
        "combos": combo_results,
        "marginals_over_C": marginals,
        "year_anchor": ya_results,
        "register_window_profiles": reg_profiles,
        "population_window_profile_gated": dict(pop_profile),
        "capfloor": cf_results,
        "capfloor_ctx_file": cf_ctx_file,
        "capfloor_marginal_over_C": cf_marginal,
        "other_hits": other_hits,
        "pass3": pass3,
    }
    with open(OUT_JSON, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"docs={len(doc_meta)} failures={len(failures)} "
          f"panel_joined={out['panel_joined']} (pos {out['panel_joined_pos']}) "
          f"register_docs={out['register_docs']}")
    for name in ("C (carrier union)", "C & any-anchor20", "C & >=2-anchors20",
                 "C | F", "HEAD (C | F | N)", "HEAD & any-anchor20"):
        r = combo_results.get(name)
        if r:
            print(f"{name:28s} docs={r['docs']:4d} panel={r['panel']} register={r['register']}")
    for gname, g in ya_results.items():
        for sname, s in g["stages"].items():
            print(f"YA {gname} / {sname}: kept={s['kept_docs']} "
                  f"reg_inact_elim={s['register_inactive_eliminated']}/{s['register_inactive_before']} "
                  f"false_elim_active={s['false_eliminations_active']} "
                  f"panel tp/fp={s['panel']['tp']}/{s['panel']['fp']}")
    for leaf in ("cap", "floor"):
        e = cf_results[leaf]
        print(f"{leaf}: base_docs={e['docs_base']} occ={e['occ_total']} "
              f"occ_labels={e['occ_labels']} elim={e['eliminated_by_notstack']} "
              f"carried={e['carried_other_only']}")
        for sname, s in e["separators"].items():
            print(f"  {sname:52s} docs={s['docs']:4d} panel tp/fp={s['panel']['tp']}/{s['panel']['fp']} "
                  f"register={s['register']}")
    print("cf marginal over C:", json.dumps(cf_marginal))
    print("PASS3 gate cost:", json.dumps(gate_cost))
    for sname, s in subset_ya.items():
        print(f"P3 subset {sname}: docs={s['docs']} reg={s['register_composition']}")
        for scale in ("window_scale", "sentence_scale"):
            for vname, v in s[scale].items():
                print(f"  {scale}/{vname}: kept={v['kept_docs']} "
                      f"inact_elim={v['inactive_eliminated']} "
                      f"false_active={v['false_elim_active_named']}")
    for zname, z in zero_results.items():
        print(f"P3 zero {zname}: docs={z['docs']} flip={z['carrier_docs_flipped']} "
              f"flip_reg={z['flip_register']} flip_active={z['flip_active_named']}")
    for aname, a_ in aoci_results.items():
        if isinstance(a_, dict) and "docs" in a_:
            print(f"P3 aoci {aname}: docs={a_['docs']} panel tp/fp={a_['panel']['tp']}/{a_['panel']['fp']} register={a_['register']}")
    for rname, r_ in ratio_results.items():
        print(f"P3 ratio {rname}: docs={r_['docs']} register={r_['register']} named={r_['named_register']}")
    print("P3 per-doc fired sets:", len(per_doc))
    print("other hits:", len(other_hits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
