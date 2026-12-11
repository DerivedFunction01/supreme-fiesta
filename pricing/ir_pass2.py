#!/usr/bin/env python3
"""Lane 04 (IR cascade) — pass 2: combination pricing.

Pass 1 priced every form singly. Pass 2 prices the combinations SPEC S7
requires before any elimination is adopted:

  * Tier-2 trade: carrier ("interest rate" NEAR6 swap + flat-phrase
    subset) x anchor NEARs (swap NEAR notional / designated /
    outstanding / fair value, w20; w35 sensitivity on two anchors) —
    singles, any-of, >=2-of, all-of, and the recall-side unions.
  * Forward-starting-swap NEAR and the zero-fp niche carriers in
    combination with the carrier.
  * The year-anchor stage over the headline gates: carrier windows are
    classified by mechanism (pass-1 MECH classes) and by the years they
    cite relative to the filing's fiscal year; elimination variants are
    priced with their false-elimination count on adjudicated ACTIVE
    docs named by accession.
  * Caps/floors (owner correction 2026-11-28): cap and floor enter as
    leaves on the instrument terms ALONE. Every cap/floor occurrence's
    window is classified (market-cap / floor-space / debt-feature
    FLR_CAP / IR-context / other) and the separators — class-context
    conjunction and the priced NOT passes — are reported as
    kept / eliminated / carried with priced errors on both bases.

References as in pass 1: the oracle panel ir flag (196 joined docs,
reference reading) and the gold register's adjudicated IR states
(40 docs, ground truth). Form definitions are pass 1's, unchanged.

Execution is a venue fire (local-main via the venue runner); path
resolution mirrors pass 1 (env override, script dir, cwd, repo paths).
Outputs ir-pass2-data.json beside the script (or $IR_OUT).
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
OUT_JSON = Path(os.environ.get("IR_OUT", SCRIPT_DIR / "ir-pass2-data.json"))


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
NICHE = ["ph_tlock", "ph_irfuture", "t_swaption", "ph_ircollar", "n_ir_collar_w6", "ph_swapagr"]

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
        "floorspace": bool(FLOORSPACE_RX.search(win)) if leaf == "floor" else False,
        "debt": bool(DEBT_RX.search(win)),
        "rate": bool(RATE_RX.search(win)),
    }
    if flags["mktcap"]:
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
        elim_all = {a for a in base
                    if all(l in NOT_CLASSES for l in labels[a])}
        carried = base - ctx_win - surv_not
        sep_sets = {
            "leaf alone": base,
            "S_ctx_win (IR-context occurrence)": ctx_win,
            "S_notstack (survives NOT mktcap/floorspace/debt)": surv_not,
            "S_notstack_nodebt (survives NOT mktcap/floorspace)": surv_not_nodebt,
            "S_ctx_win | S_notstack": ctx_win | surv_not,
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
            c: occ_labels.get(c, 0) for c in sorted(NOT_CLASSES)}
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
    print("other hits:", len(other_hits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
