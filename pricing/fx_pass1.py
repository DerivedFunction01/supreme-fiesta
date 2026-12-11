#!/usr/bin/env python3
"""Lane 05 (FX cascade) — pass 1 pricing.

Prices candidate FX phrase / term / NEAR forms and their combinations
over two held body populations, against two references:

  * basis A: the 1,000 held 10-K fixture bodies (post-2001 population);
  * basis B: the pre-2001 fixture store (the era with no EFTS route) —
    the only FX ACTIVE cell at the SPEC S4 floor (32) prices here.

References: the oracle panel's fx_user flag (data/oracle/
derivatives_data.csv, joined CIK x report year — a reference reading,
never truth) and the gold register's adjudicated FX states
(register/knowns.csv, joined on accession, last row per key).

Forms follow the programme's discipline: detectors spot per class;
combinations are the priced unit; generic instrument terms (bare
forward/futures/contracts) price only with class context (R-B12) —
they are carried as inputs and priced alone (to show the mass) and in
combination (currency-context NEAR), never as verdict forms.

The exchange family enters as lane 03's bake-off priced it
(mining/bakeoff-pass2.md finding 1): exchange rate 1.0/8, exchange
rates .929/14, currency exchange .90/10, foreign currency exchange
1.0/6, exchange contracts 1.0/6, forward foreign 1.0/5 — re-priced
here on this pass's bases.

Named specimens: 7084 FY2002 fx (ADM EX-13 body, uploaded beside the
script — the R-D4 era-prose class) and 1193125 FY2010 fx (Regions,
in basis A if held — the cross-span join shape). For each, the pass
records which forms fire and the windows around the deciding
vocabulary.

Execution is a venue fire (local-main via the venue runner); the job
uploads this script, the register, the panel CSV, the pre-2001 store
(parts) and the ADM EX-13 body beside it. Path resolution checks, in
order: environment overrides, the script's own directory (the venue
run-dir form), the current directory, and finally the repo-relative /
VM paths (the local authoring form). Outputs fx-pass1-data.json
beside the script (or $FX_OUT).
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
    os.environ.get("FX_FIXTURE_DB"),
    SCRIPT_DIR / "fixture.sqlite",
    Path.cwd() / "fixture.sqlite",
    _binding_root("edgar_root") / (".artifacts/document_acquisition/"
                   "fixtures/fix-renderer-10k-htm/fixture.sqlite"),
])
PRE2001_DB = _first_existing([
    os.environ.get("FX_PRE2001_DB"),
    SCRIPT_DIR / "pre2001.sqlite",
    Path.cwd() / "pre2001.sqlite",
    REPO / "store/pre2001/fixture.sqlite",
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
ADM_EX13 = _first_existing([
    SCRIPT_DIR / "adm10kx13.htm",
    Path.cwd() / "adm10kx13.htm",
    REPO / "store/ex13/7084-fy2002/adm10kx13.htm",
])
OUT_JSON = Path(os.environ.get("FX_OUT", SCRIPT_DIR / "fx-pass1-data.json"))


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


def P(*positions):
    return tuple(frozenset(p) if isinstance(p, (list, tuple)) else frozenset([p])
                 for p in positions)


# --- evidence phrases (class-named instruments) ----------------------------
PHRASES = {
    "ph_currency_swap":   P("currency", ["swap", "swaps"]),
    "ph_cc_swap":         P("cross", "currency", ["swap", "swaps"]),
    "ph_fx_swap":         P("foreign", "exchange", ["swap", "swaps"]),
    "ph_fxe_contract":    P("foreign", "exchange", ["contract", "contracts"]),
    "ph_fx_forward":      P("foreign", "exchange", ["forward", "forwards"]),
    "ph_currency_forward": P("currency", ["forward", "forwards"]),
    "ph_fc_forward_contracts": P("foreign", "currency", "forward", "contracts"),
    "ph_fce_contracts":   P("foreign", "currency", "exchange", "contracts"),
    "ph_fwd_curr_exch_contracts": P("forward", "currency", "exchange", "contracts"),
    "ph_fc_contract":     P("foreign", "currency", ["contract", "contracts"]),
    "ph_currency_option": P("currency", ["option", "options"]),
    "ph_fx_option":       P("foreign", "exchange", ["option", "options"]),
    "ph_fx_deriv":        P("foreign", ["currency", "exchange"], ["derivative", "derivatives"]),
    "ph_fx_hedge_contracts": P("foreign", "currency", "hedge", "contracts"),
    "ph_ndf":             P("non", "deliverable", ["forward", "forwards"]),
    "ph_currency_futures": P("currency", ["future", "futures"]),
    "ph_fx_futures":      P("foreign", "exchange", ["future", "futures"]),
}
# --- the exchange family (lane 03 bake-off, priced candidates) -------------
EXCHANGE = {
    "ex_rate":            P("exchange", ["rate", "rates"]),
    "ex_currency_exchange": P("currency", "exchange"),
    "ex_fc_exchange":     P("foreign", "currency", "exchange"),
    "ex_contracts":       P("exchange", "contracts"),
    "ex_forward_foreign": P("forward", "foreign"),
}
# --- generic instrument terms (R-B12: inputs only) --------------------------
GENERIC = {
    "gen_forward_contracts": P("forward", "contracts"),
    "gen_futures_contracts": P("futures", "contracts"),
    "gen_forward":        P(["forward", "forwards"]),
    "gen_futures":        P(["future", "futures"]),
}
# --- context / glue ----------------------------------------------------------
CONTEXT = {
    "ctx_foreign_currency": P("foreign", "currency"),
    "ctx_foreign_exchange": P("foreign", "exchange"),
    "ctx_fc_risk":        P("foreign", "currency", "risk"),
    "ctx_exch_rate_risk": P("exchange", "rate", "risk"),
    "ctx_currency":       P(["currency", "currencies"]),
}
# --- currency specifics (the 12 fx.cur_* leaves, token form) ----------------
CURRENCIES = {
    "cur_euro":           P("euro"),
    "cur_japanese_yen":   P("japanese", "yen"),
    "cur_pound_sterling": P("pound", "sterling"),
    "cur_canadian_dollar": P("canadian", "dollar"),
    "cur_australian_dollar": P("australian", "dollar"),
    "cur_swiss_franc":    P("swiss", "franc"),
    "cur_mexican_peso":   P("mexican", "peso"),
    "cur_chinese_yuan":   P("chinese", "yuan"),
    "cur_renminbi":       P("renminbi"),
    "cur_brazilian_real": P("brazilian", "real"),
    "cur_korean_won":     P(["korean", "south"], "won"),
    "cur_indian_rupee":   P("indian", "rupee"),
}
ALL_PHRASES = {}
for _d in (PHRASES, EXCHANGE, GENERIC, CONTEXT, CURRENCIES):
    ALL_PHRASES.update(_d)

# --- operands for NEAR -------------------------------------------------------
OPERANDS = {
    "currency": P(["currency", "currencies"]),
    "swap": {"swap", "swaps"},
    "forward": {"forward", "forwards"},
    "contract": {"contract", "contracts"},
    "designated": {"designated"},
    "notional": {"notional"},
    "fairvalue": P("fair", "value"),
    "outstanding": {"outstanding"},
    "hedg": {"hedge", "hedges", "hedging", "hedged"},
    "deriv": {"derivative", "derivatives"},
    "cur_any": None,  # filled from CURRENCIES spans
    "carrier": None,  # filled from PHRASES spans
    "generic_instr": None,  # forward/futures token spans
}
NEARS = []
for w in (15,):
    NEARS.append((f"n_currency_swap_w{w}", "currency", "swap", w))
    NEARS.append((f"n_currency_forward_w{w}", "currency", "forward", w))
    NEARS.append((f"n_currency_contract_w{w}", "currency", "contract", w))
for w in (20, 35):
    for anch in ("designated", "notional", "fairvalue", "outstanding"):
        NEARS.append((f"n_carrier_{anch}_w{w}", "carrier", anch, w))
    NEARS.append((f"n_cur_hedgderiv_w{w}", "cur_any", "hedg", w))
    NEARS.append((f"n_cur_deriv_w{w}", "cur_any", "deriv", w))
    NEARS.append((f"n_generic_currency_w{w}", "generic_instr", "currency", w))
    NEARS.append((f"n_cur_carrier_w{w}", "cur_any", "carrier", w))
NEARS.append(("n_fxe_notional_w20", "fxe_phrase", "notional", 20))

ANCHORS = ("designated", "notional", "fairvalue", "outstanding")
CARRIER_NAMES = list(PHRASES) + ["n_currency_swap_w15", "n_currency_forward_w15",
                                 "n_currency_contract_w15"]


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
    return [i for i in range(len(tokens) - k + 1)
            if all(tokens[i + j] in spec[j] for j in range(k))]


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
                if max(bs - e, s - be) <= width:
                    return True
    return False


def count_anchors_near(spans_carrier, anchor_spans: dict, width) -> int:
    """How many distinct anchor families stand within width of a carrier span."""
    n = 0
    for anch, spans in anchor_spans.items():
        if near_fires(spans_carrier, spans, width):
            n += 1
    return n


def load_refs():
    panel = {}
    with open(PANEL_CSV) as fh:
        for r in csv.DictReader(fh):
            if r["fx_user"] in ("0", "1") and r["year"]:
                panel[(int(r["cik"]), int(r["year"]))] = int(r["fx_user"])
    register = {}
    with open(REGISTER_CSV) as fh:
        for r in csv.DictReader(fh):  # last row per key wins (supersession)
            if r["risk_class"] != "fx":
                continue
            st = r["state"]
            state = ("ACTIVE_YE" if st.startswith("ACTIVE_YE") else
                     "INACTIVE" if st.startswith("INACTIVE") else
                     "EXITED_YE" if st.startswith("EXITED_YE") else "UNRESOLVED")
            register[r["accession"]] = {"state": state, "cik": int(r["cik"]),
                                         "fy": int(r["fiscal_year"])}
    return panel, register


def process_store(db_path, panel, register, label):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, form, filing_date, report_date, body_sha256 FROM cases"
    ).fetchall()
    dctx = zstandard.ZstdDecompressor()
    form_docs: dict[str, set] = defaultdict(set)
    form_occ: Counter = Counter()
    doc_meta, doc_fired = {}, {}
    combo_docs: dict[str, set] = defaultdict(set)
    failures = []
    for idx, case in enumerate(cases):
        if idx % 200 == 0:
            print(f"[{label}] progress: {idx}/{len(cases)}", flush=True)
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
                         "panel_fx": panel.get((cik, fy)),
                         "register": register.get(acc, {}).get("state")}
        fired, spans_by_name = set(), {}
        for name, spec in ALL_PHRASES.items():
            pos = phrase_positions(toks, spec)
            if pos:
                fired.add(name)
                form_occ[name] += len(pos)
                spans_by_name[name] = [(i, i + len(spec)) for i in pos]
        # operand spans
        spans = {}
        for op, spec in OPERANDS.items():
            if op == "cur_any":
                s = []
                for cname in CURRENCIES:
                    s += spans_by_name.get(cname, [])
                spans[op] = s
            elif op == "carrier":
                s = []
                for pname in PHRASES:
                    s += spans_by_name.get(pname, [])
                spans[op] = s
            elif op == "generic_instr":
                spans[op] = operand_positions(toks, {"forward", "forwards",
                                                     "future", "futures"})
            elif spec is not None:
                spans[op] = operand_positions(toks, spec)
        spans["fxe_phrase"] = (spans_by_name.get("ctx_foreign_exchange", []))
        for name, a, b, w in NEARS:
            if near_fires(spans[a], spans[b], w):
                fired.add(name)
        for name in fired:
            form_docs[name].add(acc)
        # combinations (the priced unit)
        carrier = bool(fired & set(CARRIER_NAMES))
        exch = bool(fired & set(EXCHANGE))
        cur = bool(fired & set(CURRENCIES))
        anchor_spans = {a: spans[a] for a in ANCHORS}
        combos = {}
        combos["C_carrier"] = carrier
        combos["X_exchange"] = exch
        combos["C_or_X"] = carrier or exch
        combos["C_and_X"] = carrier and exch
        for w in (20, 35):
            nanch = count_anchors_near(spans["carrier"], anchor_spans, w) if carrier else 0
            combos[f"C_anyanchor_w{w}"] = carrier and nanch >= 1
            combos[f"C_2anchor_w{w}"] = carrier and nanch >= 2
            combos[f"CX_anyanchor_w{w}"] = (carrier or exch) and (
                count_anchors_near(spans["carrier"] + spans_by_name.get("ex_rate", []) +
                                   spans_by_name.get("ex_contracts", []),
                                   anchor_spans, w) >= 1)
        combos["CUR_any"] = cur
        combos["CUR_hedgderiv_w20"] = "n_cur_hedgderiv_w20" in fired or "n_cur_deriv_w20" in fired
        combos["CUR_and_C"] = cur and carrier
        combos["GEN_fwd_fut"] = bool(fired & {"gen_forward_contracts", "gen_futures_contracts"})
        combos["GEN_and_currency_w20"] = "n_generic_currency_w20" in fired
        combos["GEN_and_currency_w35"] = "n_generic_currency_w35" in fired
        # cross-span / filing-level join (1193125 shape): an FX instrument
        # phrase anywhere in the filing AND a year-end position anchor
        # (notional or fair-value phrase) anywhere in the filing — no
        # NEAR window between them.
        combos["JOIN_filing_level"] = carrier and bool(
            spans["notional"] or spans["fairvalue"])
        combos["SPOT_7084_form"] = (combos["GEN_and_currency_w35"] and
                                    bool(spans["hedg"]))
        for cname, hit in combos.items():
            if hit:
                combo_docs[cname].add(acc)
                fired.add("combo:" + cname)
        doc_fired[acc] = sorted(fired)
    return form_docs, form_occ, combo_docs, doc_meta, doc_fired, failures, len(cases)


def price(fired_docs, doc_meta):
    joined = {a: m for a, m in doc_meta.items() if m["panel_fx"] is not None}
    tp = fp = fn = tn = 0
    for a, m in joined.items():
        f = a in fired_docs
        if f and m["panel_fx"] == 1:
            tp += 1
        elif f:
            fp += 1
        elif m["panel_fx"] == 1:
            fn += 1
        else:
            tn += 1
    reg = Counter()
    era_reg = defaultdict(Counter)
    for a, m in doc_meta.items():
        if m["register"]:
            reg[(m["register"], a in fired_docs)] += 1
            era_reg[m["era"]][(m["register"], a in fired_docs)] += 1
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    return {"panel": {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "joined": len(joined),
                      "P": round(p, 3) if p is not None else None,
                      "R": round(r, 3) if r is not None else None},
            "register": {f"{k[0]}|{'fired' if k[1] else 'silent'}": v
                         for k, v in sorted(reg.items())},
            "register_by_era": {e: {f"{k[0]}|{'fired' if k[1] else 'silent'}": v
                                    for k, v in sorted(c.items())}
                                for e, c in sorted(era_reg.items())}}


def specimen_windows(path, needles, width=420):
    """Windows around needle phrases in one body (the ADM EX-13 specimen)."""
    text = html_to_text(Path(path).read_bytes())
    out = []
    for nd in needles:
        rx = re.compile(re.escape(nd), re.I)
        for m in rx.finditer(text):
            out.append({"needle": nd,
                        "window": " ".join(text[max(0, m.start() - width):
                                                m.end() + width].split())})
            if len([o for o in out if o["needle"] == nd]) >= 4:
                break
    return {"text_len": len(text), "windows": out}


def main() -> int:
    panel, register = load_refs()
    bases = {}
    for label, db in (("A_post2001", FIXTURE_DB), ("B_pre2001", PRE2001_DB)):
        if db is None:
            bases[label] = {"missing": True}
            continue
        form_docs, form_occ, combo_docs, doc_meta, doc_fired, failures, n = \
            process_store(db, panel, register, label)
        forms = {}
        for name in list(ALL_PHRASES) + [nm for nm, *_ in NEARS]:
            docs = form_docs.get(name, set())
            forms[name] = {"docs": len(docs), "occ": form_occ.get(name, 0),
                           **price(docs, doc_meta)}
        combos = {name: {"docs": len(d), **price(d, doc_meta)}
                  for name, d in sorted(combo_docs.items())}
        reg_docs = {a: f for a, f in doc_fired.items() if doc_meta[a]["register"]}
        bases[label] = {
            "n_cases": n, "n_docs": len(doc_meta), "failures": failures,
            "panel_joined": sum(1 for m in doc_meta.values() if m["panel_fx"] is not None),
            "panel_joined_pos": sum(1 for m in doc_meta.values() if m["panel_fx"] == 1),
            "register_docs": sum(1 for m in doc_meta.values() if m["register"]),
            "forms": forms, "combos": combos, "register_doc_fired": reg_docs,
            "doc_meta": {a: m for a, m in doc_meta.items() if m["register"]},
        }
        print(f"[{label}] docs={len(doc_meta)} panel_joined={bases[label]['panel_joined']} "
              f"register={bases[label]['register_docs']}")
        for cname in ("C_carrier", "C_or_X", "C_2anchor_w20", "JOIN_filing_level"):
            c = combos.get(cname, {})
            print(f"[{label}] {cname}: docs={c.get('docs')} panel={c.get('panel')} "
                  f"register={c.get('register')}")
    specimens = {}
    if ADM_EX13:
        specimens["7084_fy2002_ex13"] = specimen_windows(
            ADM_EX13, ["forward contracts", "futures contracts", "currency",
                       "hedging substantially", "net position"])
    out = {"bases": bases, "specimens": specimens,
           "regions_in_A": bases.get("A_post2001", {}).get("register_doc_fired", {})
           .get("0001193125-11-045404")}
    with open(OUT_JSON, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {OUT_JSON} ({OUT_JSON.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
