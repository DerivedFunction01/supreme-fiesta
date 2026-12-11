#!/usr/bin/env python3
"""Lane 04 (IR cascade) — pass 1 pricing over the fixture prose population.

Prices candidate IR phrase / term / NEAR forms (derived from battery/ir.json
and the QUERY-TREE-PLAN worked shape) over the 1,000 held 10-K fixture
bodies read as prose, against two references:

  * the oracle panel's ir_user flag (data/oracle/derivatives_data.csv),
    joined on CIK x report year — a reference reading, never truth;
  * the gold register's adjudicated IR states (register/knowns.csv),
    joined on accession — source-verified ground truth.

Also prices table-shaped (caption-like) forms twice: over the full text
and over prose-only text (HTML <table> regions excised before stripping),
which is the fixture-side read of the table-transfer question.

NEAR is computed on the token stream: gap = tokens strictly between the
two operand occurrences; NEAR(w) fires when gap <= w. Widths follow the
mining pilot's distance evidence (conditional medians ~26-33 words).

Execution is a venue fire (local-main via the venue runner); the job
uploads this script, the fixture store, register/knowns.csv and the panel
CSV beside it. Path resolution therefore checks, in order: environment
overrides, the script's own directory (the venue run-dir form), the
current directory, and finally the repo-relative / VM paths (the local
authoring form). Outputs ir-pass1-data.json beside the script (or $IR_OUT).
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
OUT_JSON = Path(os.environ.get("IR_OUT", SCRIPT_DIR / "ir-pass1-data.json"))


# HTML -> text, inlined from mining/mine_pilot.py (lane 03) so the venue
# job needs no cross-directory import.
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
TABLE_RE = re.compile(r"(?is)<table\b.*?</table\s*>")

# ---------------------------------------------------------------------------
# Candidate forms. A phrase is a tuple of token alternatives per position.
# ---------------------------------------------------------------------------

def P(*positions):
    return tuple(frozenset(p) if isinstance(p, (list, tuple)) else frozenset([p])
                 for p in positions)

PHRASES = {
    "ph_irs":        P("interest", "rate", ["swap", "swaps"]),
    "ph_ircap":      P("interest", "rate", ["cap", "caps"]),
    "ph_irfloor":    P("interest", "rate", ["floor", "floors"]),
    "ph_ircollar":   P("interest", "rate", ["collar", "collars"]),
    "ph_ircontract": P("interest", "rate", ["contract", "contracts"]),
    "ph_iragreement": P("interest", "rate", ["agreement", "agreements"]),
    "ph_irderiv":    P("interest", "rate", ["derivative", "derivatives"]),
    "ph_irfuture":   P("interest", "rate", ["future", "futures"]),
    "ph_fra":        P("forward", "rate", ["agreement", "agreements"]),
    "ph_tlock":      P("treasury", ["lock", "locks"]),
    "ph_bswap":      P("basis", ["swap", "swaps"]),
    "ph_swapagr":    P(["swap", "swaps"], ["agreement", "agreements"]),
    "ph_ffswap":     P(["fixed", "floating", "variable"], "rate", ["swap", "swaps"]),
    "ctx_irrisk":    P("interest", "rate", "risk"),
    "ctx_irrm":      P("interest", "rate", "risk", "management"),
}
PHRASE_VARIANTS = {  # forms defined by several alternative phrases
    "ph_irhedge": [P("interest", "rate", "hedge"), P("interest", "rate", "hedges"),
                   P("interest", "rate", "hedging")],
    "ph_payrec": [P("pay", "fixed"), P("receive", "fixed"), P("pay", "floating"),
                  P("receive", "floating"), P("pay", "variable"), P("receive", "variable")],
}
TERMS = {
    "t_swaption": {"swaption", "swaptions"},
    "t_swap": {"swap", "swaps"},
    "t_cap": {"cap", "caps"},
    "t_floor": {"floor", "floors"},
    "t_collar": {"collar", "collars"},
}
TABLE_PHRASES = {
    "tb_locfv":       P("location", "and", "fair", "value"),
    "tb_derivinstr":  P("derivative", "instruments"),
    "tb_notionalamt": P("notional", ["amount", "amounts"]),
    "tb_cfhedge":     P("cash", "flow", ["hedge", "hedges"]),
    "tb_fvhedge":     P("fair", "value", ["hedge", "hedges"]),
    "tb_derivassets": P("derivative", "assets"),
    "tb_derivliab":   P("derivative", "liabilities"),
    "tb_aggnotional": P("aggregate", "notional"),
    "tb_effect":      P("effect", "of", "derivative", "instruments"),
    "tb_ircontracts": P("interest", "rate", "contracts"),
}
# NEAR operands: name -> phrase spec (token alternatives)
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
for w in (20, 35, 50):
    for anch in ("designated", "notional", "fairvalue", "outstanding"):
        NEARS.append((f"n_swap_{anch}_w{w}", "swap", anch, w))
for w in (3, 6, 10):
    for instr in ("swap", "cap", "floor", "collar"):
        NEARS.append((f"n_ir_{instr}_w{w}", "ir", instr, w))
for w in (10, 20):
    NEARS.append((f"n_fwdstart_swap_w{w}", "fwdstart", "swap", w))

ALL_PHRASE_FORMS = dict(PHRASES)
ALL_PHRASE_FORMS.update(TABLE_PHRASES)

CORE_FORMS = ["ph_irs", "ph_ircap", "ph_irfloor", "ph_ircollar", "ph_ircontract",
              "ph_iragreement", "ph_irderiv", "ph_fra", "ph_swaption", "ph_tlock",
              "ph_bswap", "ph_ffswap", "t_swap"]
COMPOUND_SET = ["ph_irs", "ph_ircap", "ph_irfloor", "ph_ircollar", "ph_ircontract",
                "ph_iragreement", "ph_irderiv", "ph_irfuture", "ph_fra", "ph_tlock",
                "ph_bswap", "ph_ffswap", "ph_irhedge", "ph_payrec", "t_swaption"]

# ---------------------------------------------------------------------------
# Mechanism screens over hit windows (char windows on full text)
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
    """Start positions where the phrase spec matches the token stream."""
    k = len(spec)
    out = []
    for i in range(len(tokens) - k + 1):
        if all(tokens[i + j] in spec[j] for j in range(k)):
            out.append(i)
    return out


def operand_positions(tokens, spec):
    """(start, end_exclusive) spans for an operand (set of tokens or phrase)."""
    if isinstance(spec, (set, frozenset)):
        return [(i, i + 1) for i, t in enumerate(tokens) if t in spec]
    return [(i, i + len(spec)) for i in phrase_positions(tokens, spec)]


def near_fires(spans_a, spans_b, width):
    """True if any two spans have <= width tokens strictly between them."""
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
                                        "fy": int(r["fiscal_year"]),
                                        "features": r["features"]}

    # --- load fixtures ---------------------------------------------------
    con = sqlite3.connect(f"file:{FIXTURE_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, form, filing_date, report_date, body_sha256 FROM cases"
    ).fetchall()
    dctx = zstandard.ZstdDecompressor()

    form_docs: dict[str, set] = defaultdict(set)
    form_occ: Counter = Counter()
    table_prose_docs: dict[str, set] = defaultdict(set)
    doc_meta: dict[str, dict] = {}
    doc_fired: dict[str, set] = {}
    mech_windows: dict[str, list] = defaultdict(list)  # bucket -> [mechanisms]
    other_hits: list[dict] = []
    failures = []

    # regex versions of core forms for window extraction
    core_rx = {
        "ph_irs": re.compile(r"interest[\s-]+rate[\s-]+swaps?\b", re.I),
        "t_swap": re.compile(r"\bswaps?\b", re.I),
        "ph_ircap": re.compile(r"interest[\s-]+rate[\s-]+caps?\b", re.I),
        "ph_irfloor": re.compile(r"interest[\s-]+rate[\s-]+floors?\b", re.I),
        "ph_ircontract": re.compile(r"interest[\s-]+rate[\s-]+contracts?\b", re.I),
    }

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
        raw_s = raw.decode("utf-8", errors="replace")
        text = html_to_text(raw)
        prose_raw = TABLE_RE.sub(" ", TABLE_RE.sub(" ", raw_s))
        prose_text = html_to_text(prose_raw.encode("utf-8"))
        toks = TOKEN_RE.findall(text.lower())
        prose_toks = TOKEN_RE.findall(prose_text.lower())
        cik = int(acc.split("-")[0])
        fy = int((case["report_date"] or "0000")[:4])
        doc_meta[acc] = {"cik": cik, "fy": fy, "era": era_of(fy), "form": case["form"],
                         "panel_ir": panel.get((cik, fy)),
                         "register": register.get(acc, {}).get("state")}
        fired = set()

        # phrases + terms on full text
        for name, spec in ALL_PHRASE_FORMS.items():
            pos = phrase_positions(toks, spec)
            if pos:
                fired.add(name)
                form_occ[name] += len(pos)
        for name, variants in PHRASE_VARIANTS.items():
            n = sum(len(phrase_positions(toks, v)) for v in variants)
            if n:
                fired.add(name)
                form_occ[name] += n
        for name, words in TERMS.items():
            n = sum(1 for t in toks if t in words)
            if n:
                fired.add(name)
                form_occ[name] += n
        # table forms on prose-only text
        for name, spec in TABLE_PHRASES.items():
            if phrase_positions(prose_toks, spec):
                table_prose_docs[name].add(acc)
        # NEAR forms
        spans = {op: operand_positions(toks, spec) for op, spec in OPERANDS.items()}
        for name, a, b, w in NEARS:
            if near_fires(spans[a], spans[b], w):
                fired.add(name)
        for name in fired:
            form_docs[name].add(acc)
        doc_fired[acc] = fired

        # mechanism windows: register docs (all) + panel-classified docs
        reg_state = doc_meta[acc]["register"]
        pir = doc_meta[acc]["panel_ir"]
        bucket = None
        if reg_state in ("INACTIVE", "EXITED_YE"):
            bucket, cap = "register_nonactive", 8
        elif reg_state == "ACTIVE_YE":
            bucket, cap = "register_active", 8
        elif pir == 0 and (fired & set(CORE_FORMS)):
            bucket, cap = "panel0_fired", 3
        elif pir == 1 and (fired & set(CORE_FORMS)):
            bucket, cap = "panel1_fired", 3
        if bucket:
            wins = []
            for fname, rx in core_rx.items():
                if fname not in fired:
                    continue
                for m in rx.finditer(text):
                    wins.append(text[max(0, m.start() - 350): m.end() + 350])
                    if len(wins) >= cap:
                        break
                if len(wins) >= cap:
                    break
            for wtext in wins[:cap]:
                mech_windows[bucket].append(classify_window(wtext))

        # other-class specimen screen
        for label, rx in OTHER_SCREENS.items():
            m = rx.search(text)
            if m:
                snippet = " ".join(text[max(0, m.start() - 160): m.end() + 160].split())
                other_hits.append({"class_screen": label, "accession": acc,
                                   "cik": cik, "fy": fy, "snippet": snippet})

    # --- unions ------------------------------------------------------------
    def union_docs(names):
        out = set()
        for n in names:
            out |= form_docs.get(n, set())
        return out

    unions = {
        "U_compound": COMPOUND_SET,
        "U_compound_plus_classnear": COMPOUND_SET + ["n_ir_swap_w6", "n_ir_cap_w6",
                                                    "n_ir_floor_w6", "n_ir_collar_w6"],
        "U_compound_plus_anchor35": COMPOUND_SET + ["n_swap_designated_w35",
                                                    "n_swap_notional_w35",
                                                    "n_swap_fairvalue_w35",
                                                    "n_swap_outstanding_w35"],
        "U_all_headline": COMPOUND_SET + ["n_ir_swap_w6", "n_swap_designated_w35",
                                          "n_swap_notional_w35", "n_swap_fairvalue_w35",
                                          "n_swap_outstanding_w35"],
    }
    union_fired = {name: union_docs(members) for name, members in unions.items()}

    # --- pricing -----------------------------------------------------------
    def price(fired_docs):
        """Agreement vs panel (joined subset) and vs register states."""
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
        return {"panel": {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "joined": len(joined)},
                "register": {f"{k[0]}|{'fired' if k[1] else 'silent'}": v
                             for k, v in sorted(reg.items())}}

    all_forms = (list(ALL_PHRASE_FORMS) + list(PHRASE_VARIANTS) + list(TERMS)
                 + [n for n, *_ in NEARS])
    results = {}
    for name in all_forms:
        docs = form_docs.get(name, set())
        era_counts = Counter(doc_meta[a]["era"] for a in docs)
        entry = {"docs": len(docs), "occ": form_occ.get(name, 0),
                 "eras": dict(era_counts), **price(docs)}
        if name in TABLE_PHRASES:
            entry["prose_docs"] = len(table_prose_docs.get(name, set()))
            entry["table_only_docs"] = len(docs - table_prose_docs.get(name, set()))
        results[name] = entry
    union_results = {name: {"docs": len(d), **price(d)} for name, d in union_fired.items()}

    mech = {b: dict(Counter(v)) for b, v in mech_windows.items()}
    mech_n = {b: len(v) for b, v in mech_windows.items()}

    out = {
        "n_cases": len(cases), "n_docs": len(doc_meta), "failures": failures,
        "panel_joined": sum(1 for m in doc_meta.values() if m["panel_ir"] is not None),
        "panel_joined_pos": sum(1 for m in doc_meta.values() if m["panel_ir"] == 1),
        "register_docs": sum(1 for m in doc_meta.values() if m["register"]),
        "forms": results, "unions": union_results,
        "mechanisms": mech, "mechanism_windows": mech_n,
        "other_hits": other_hits,
    }
    with open(OUT_JSON, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"docs={len(doc_meta)} failures={len(failures)} "
          f"panel_joined={out['panel_joined']} (pos {out['panel_joined_pos']}) "
          f"register_docs={out['register_docs']}")
    for name in CORE_FORMS + ["ctx_irrisk"]:
        r = results[name]
        print(f"{name:18s} docs={r['docs']:4d} occ={r['occ']:6d} panel={r['panel']}")
    for name, r in union_results.items():
        print(f"{name:28s} docs={r['docs']:4d} panel={r['panel']} register={r['register']}")
    print("mechanisms:", json.dumps(mech), mech_n)
    print("other hits:", len(other_hits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
