#!/usr/bin/env python3
"""Lane 09 (boilerplate specialist) — pass 1 pricing.

Prices the FASB/FAS/EITF/ASU boilerplate set for derivatives — standard-cite
language, policy/mechanics language, definitions-section forms, fair-value
hierarchy/methodology prose, transition/adoption language, the AOCI
reclassification mechanical signature, capability language, documentation
context (ISDA/netting), regulatory/legal boilerplate, and purpose denials —
as boil.* forms over held filing bodies, against:

  * the gold register (register/knowns.csv), joined on accession at filing
    level (any class ACTIVE_YE vs no class ACTIVE_YE) — source-verified
    ground truth;
  * the oracle panel's user flag (reference reading, never truth);
  * the typed-decision fixed panel's decoded span texts joined to their
    gold decision types (false_friend spans are the set's home ground;
    present_use spans firing pure are its cost).

Per form, per store: document counts, occurrence counts, era splits,
register fire split, and window pricing — each form hit's +-350-char window
is PURE (form fires, no position anchor in window) or MIXED (a position
anchor stands in the same window). Per register filing: the scored-noise
share (pure-boilerplate stem windows / all stem windows) and a strip
simulation — a filing is strippable at threshold t when its pure share
>= t and it carries no position-anchored stem window; ACTIVE_YE filings
stripped are the cost, non-ACTIVE filings stripped are the value.

Execution is a venue fire (local-main via the venue runner); the job
uploads this script, the register, the panel CSV, the decoded span texts
and their gold labels, and (in parts) the pre-2001 store; the main fixture
store is linked from the byte-identical copy already on the venue and
verified by sha256 in run.sh. Path resolution checks, in order:
environment overrides, the script's own directory (venue run-dir form),
the repo-relative paths (authoring form).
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


MAIN_DB = _first_existing([
    os.environ.get("BOIL_MAIN_DB"),
    SCRIPT_DIR / "fixture.sqlite",
    Path.cwd() / "fixture.sqlite",
    _binding_root("edgar_root") / (".artifacts/document_acquisition/"
                   "fixtures/fix-renderer-10k-htm/fixture.sqlite"),
])
PRE_DB = _first_existing([
    os.environ.get("BOIL_PRE_DB"),
    SCRIPT_DIR / "pre2001.sqlite",
    REPO / "store/pre2001/fixture.sqlite",
])
PANEL_CSV = _first_existing([
    SCRIPT_DIR / "derivatives_data.csv",
    REPO / "data/oracle/derivatives_data.csv",
])
REGISTER_CSV = _first_existing([
    SCRIPT_DIR / "knowns.csv",
    REPO / "register/knowns.csv",
])
SPAN_DIR = _first_existing([
    SCRIPT_DIR / "users-decoded",
    REPO / "scratch/stream/bakeoff/fixed/users-decoded",
])
LABELS_A = _first_existing([
    SCRIPT_DIR / "bakeoff_labels_a.json",
    REPO / "scratch/stream/bakeoff_labels_a.json",
])
LABELS_B = _first_existing([
    SCRIPT_DIR / "bakeoff_labels_b.json",
    REPO / "scratch/stream/bakeoff_labels_b.json",
])
OUT_JSON = Path(os.environ.get("BOIL_OUT", SCRIPT_DIR / "boil-pass1-data.json"))


# ---------------------------------------------------------------------------
# HTML -> text (inlined from pricing/ir_pass1.py; same recovery of record)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# The boil.* form set. Each form: (family, regex). Patterns run over the
# stripped prose text, case-insensitive. NEAR forms are token-gap forms
# evaluated on the token stream (see NEARS below).
# ---------------------------------------------------------------------------

D = r"(?:derivative|hedg\w*)"  # derivative/hedge stem word (regex fragment)

FORMS: dict[str, tuple[str, re.Pattern]] = {}


def _f(name, family, pat):
    FORMS[name] = (family, re.compile(pat, re.I))


# std — standard cites (battery/gen.json DERIVATIVE_STDS + acct_std.py)
_f("boil_std_815", "std",
   r"\bASC\s*(?:Topic\s*)?815\b|\bSFAS\s*(?:No\.?\s*)?133\b|\bFAS\s*(?:No\.?\s*)?133\b"
   r"|Statement of Financial Accounting Standards\s*(?:No\.?\s*)?(?:133|161)\b"
   r"|\bFAS\s*161\b|\bSFAS\s*161\b")
_f("boil_std_cite_other", "std",
   r"\bASC\s*(?:Topic\s*)?(?:820|825|210|310)\b|\bSFAS\s*(?:No\.?\s*)?157\b"
   r"|\bASU\s*(?:No\.?\s*)?\d{4}-\d{2}\b|Accounting Standards Update\s*(?:No\.?\s*)?\d{4}-\d{2}\b"
   r"|\bEITF\s*(?:Issue\s*)?(?:No\.?\s*)?\d{2}-\d+\b|Emerging Issues Task Force")
_f("boil_std_issuer", "std",
   r"\bFinancial Accounting Standards Board\b|\bFASB\b")

# policy — hedge-accounting mechanics (R-D3's home ground)
_f("boil_pol_designation", "policy",
   r"formal documentation|designation documentation"
   r"|at (?:the )?inception of the hedge|designated and documented")
_f("boil_pol_effectiveness", "policy",
   r"highly effective|shortcut method|critical terms (?:match|of the)"
   r"|assess(?:es|ing|ment of)? (?:hedge )?effectiveness"
   r"|effectiveness (?:is |was )?(?:assessed|measured|tested)")
_f("boil_pol_ineffectiveness", "policy",
   r"ineffective portion|amount of (?:hedge )?ineffectiveness"
   r"|ineffectiveness (?:is |was )?(?:recognized|recorded|measured)")
_f("boil_pol_recognition", "policy",
   r"derivative (?:instruments?|contracts?|assets?|liabilities)? ?(?:is|are) recorded"
   r" (?:on|in) the (?:consolidated )?balance sheets? at (?:their )?fair values?"
   r"|all derivatives are (?:recognized|recorded) (?:on|in) the balance sheet")

# fv — fair-value hierarchy / valuation methodology (R-D3 names this text)
_f("boil_fv_hierarchy", "fv",
   r"fair value hierarchy|Level [123] (?:inputs?|assets?|liabilities|measurements?)"
   r"|hierarchy (?:that |which )?prioritizes the inputs")
_f("boil_fv_methodology", "fv",
   r"the fair values? of (?:the )?(?:company'?s )?" + D + r"\w* (?:contracts?|instruments?)"
   r" (?:is|are) (?:based on|determined|estimated)"
   r"|fair values? (?:is|are) estimated using|valuation techniques? (?:include|used)"
   r"|observable (?:market )?(?:data|inputs?) (?:are|is) used")
_f("boil_fv_models", "fv",
   r"Black[- ]Scholes|Monte[- ]Carlo|binomial (?:option )?(?:pricing )?model"
   r"|lattice model")

# def — definitions-section forms (NoiseReason DEF)
_f("boil_def_glossary", "def",
   r"a derivative (?:instrument )?(?:is|means|refers to)"
   r"|derivatives? (?:are|is) (?:financial )?(?:instruments?|contracts?) (?:that|which|with)"
   r" (?:derive|requires?|settle)"
   r"|\"derivative\" (?:means|shall mean)|derivative shall mean")
_f("boil_def_scope", "def",
   r"meets? the definition of a derivative|definition of a derivative instrument"
   r"|characteristics of a derivative|an underlying and (?:a )?notional amount"
   r"|no (?:initial )?net investment or (?:an )?initial net investment")

# transition / adoption
_f("boil_trans_133", "transition",
   r"transition adjustment|cumulative (?:effect|type) adjustment"
   r"|upon (?:the )?adoption of (?:SFAS|Statement(?: of Financial Accounting Standards)?|FAS)\s*(?:No\.?\s*)?133"
   r"|adopted (?:SFAS|Statement(?: of Financial Accounting Standards)?|FAS)\s*(?:No\.?\s*)?133")
_f("boil_adopt_asu", "transition",
   r"(?:the )?FASB issued (?:Accounting Standards Update|ASU)"
   r"|in (?:January|February|March|April|May|June|July|August|September|October|November|December)"
   r" \d{4}, the FASB issued")
_f("boil_adopt_pending", "transition",
   r"currently evaluating the (?:effect|impact)|has not yet adopted"
   r"|the company is (?:currently )?evaluating the impact"
   r"|adoption of (?:this|the) (?:standard|update|guidance) (?:is|will)")

# aoci — the reclassification mechanical signature (adjacent to R-D2 v2)
_f("boil_aoci_reclass_phrase", "aoci",
   r"reclassif\w+ (?:from|out of) accumulated other comprehensive"
   r"|amounts? (?:reported )?in accumulated other comprehensive income (?:are|will be|were) reclassif\w+")

# capability — the R-D3 / R-D4 seam
_f("boil_cap_fromtimetotime", "capability",
   r"from time to time[^.]{0,120}?\b(?:derivative|swap|hedg\w*|forward|futures?|option)s?\b"
   r"|\b(?:derivative|swap|hedg\w*)[^.]{0,80}?from time to time")

# doc — documentation context (ISDA / netting; documentation, not positions)
_f("boil_doc_isda", "doc",
   r"\bISDA\b|International Swaps and Derivatives Association")
_f("boil_doc_netting", "doc",
   r"master netting (?:agreement|arrangement)|netting (?:agreement|arrangement)s?"
   r" (?:with|that|which)|right of (?:setoff|offset) (?:under|pursuant)")

# reg — regulatory / legal-sense boilerplate
_f("boil_reg_cftc", "reg", r"\bCFTC\b|Commodity Futures Trading Commission")
_f("boil_legal_deriv", "reg",
   r"derivative (?:action|lawsuit|suit|litigation|claims?|settlement|proceedings?)"
   r"|shareholder derivative")

# purpose — purpose denials (SPEC S1 candidate non-evidence)
_f("boil_purpose_notrading", "purpose",
   r"not (?:held|entered into|used) for (?:trading|speculative) purposes?"
   r"|does not (?:hold|enter into|use) derivativ\w* for (?:trading|speculation)"
   r"|not for trading purposes")

# Token-NEAR forms: (name, family, operand_a_regex, operand_b_regex, width)
NEARS = [
    ("boil_aoci_reclass_near", "aoci",
     re.compile(r"reclassif\w*", re.I),
     re.compile(r"accumulated other comprehensive|aoci", re.I), 20),
    ("boil_cap_may_near", "capability",
     re.compile(r"may|might|could", re.I),
     re.compile(r"derivative\w*|swaps?|hedg\w*|forwards?|futures|options?|collars?|caps?|floors?", re.I), 8),
    ("boil_std_near", "std",
     re.compile(r"asc|sfac?|sfas|fasb|asu|eitf|fin", re.I),
     re.compile(r"derivative\w*|hedg\w*", re.I), 12),
]

STEM_RE = re.compile(r"\b(?:deriv\w*|hedg\w*|swaps?)\b", re.I)
ANCHOR_RE = re.compile(
    r"outstanding|notional|fair values? of|aggregate|carr(?:y|ied|ying) (?:amount|value)"
    r"|balance sheet|\$\s?\d", re.I)
TOKEN_RE = re.compile(r"[a-z]+(?:[-'][a-z]+)?")

NAMED_SPECIMENS = {  # cik -> label (both stores searched by accession join)
    "1439264": "Bonanza Goldfields FY2012",
    "916540": "Darling Ingredients FY2012 (R-D2 AOCI specimen)",
    "737468": "737468 FY2009 (R-D3 irA2 specimen)",
    "1624794": "1624794 FY2018 (R-D3 irA2 specimen)",
    "106640": "Whirlpool FY1996/FY1997 (register pre-133 rows)",
}
TRANSITION_YEARS = {2001, 2002}  # SFAS 133 adoption-era register filings


def near_positions(text, rx):
    """Char spans of regex matches."""
    return [(m.start(), m.end()) for m in rx.finditer(text)]


def near_fires_char(spans_a, spans_b, max_gap_chars):
    if not spans_a or not spans_b:
        return 0
    import bisect
    starts_b = sorted(s for s, _ in spans_b)
    fires = 0
    for s, e in spans_a:
        k = bisect.bisect_left(starts_b, s)
        hit = False
        for j in (k - 1, k, k + 1):
            if 0 <= j < len(spans_b):
                bs, be = spans_b[j]
                if max(bs - e, s - be) <= max_gap_chars:
                    hit = True
                    break
        if hit:
            fires += 1
    return fires


def window_purity(text, hits):
    """hits: list of (start,end). Returns (pure, mixed) window counts."""
    pure = mixed = 0
    for s, e in hits:
        win = text[max(0, s - 350): e + 350]
        if ANCHOR_RE.search(win):
            mixed += 1
        else:
            pure += 1
    return pure, mixed


def load_register():
    """accession -> filing record: cik, fy, any_active, per-class states."""
    filings = {}
    with open(REGISTER_CSV) as fh:
        for r in csv.DictReader(fh):
            acc = r["accession"]
            st = r["state"]
            state = ("ACTIVE_YE" if st.startswith("ACTIVE_YE") else
                     "INACTIVE" if st.startswith("INACTIVE") else
                     "EXITED_YE" if st.startswith("EXITED_YE") else "UNRESOLVED")
            f = filings.setdefault(acc, {"cik": int(r["cik"]),
                                         "fy": int(r["fiscal_year"]),
                                         "classes": {}, "any_active": False})
            f["classes"][r["risk_class"]] = state
            if state == "ACTIVE_YE":
                f["any_active"] = True
    return filings


def load_panel():
    panel = {}
    with open(PANEL_CSV) as fh:
        for r in csv.DictReader(fh):
            try:
                panel[(int(r["cik"]), int(r["year"]))] = int(r["user"])
            except (ValueError, KeyError):
                continue
    return panel


def price_store(db_path, store_name, register, panel, out):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, form, filing_date, report_date, body_sha256 FROM cases"
    ).fetchall()
    dctx = zstandard.ZstdDecompressor()
    failures = []
    reg_seen = {}
    for idx, case in enumerate(cases):
        if idx % 200 == 0:
            print(f"[{store_name}] progress: {idx}/{len(cases)}", flush=True)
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
        try:
            fy = int(str(case["report_date"])[:4])
        except (TypeError, ValueError):
            fy = int(str(case["filing_date"])[:4])
        era = era_of(fy)
        reg = register.get(acc)
        pflag = panel.get((int(acc.split("-")[0]), fy)) if acc[:1].isdigit() else None
        # panel cik: accession prefix is the zero-padded cik
        try:
            cik_int = int(acc.split("-")[0])
        except ValueError:
            cik_int = None
        if cik_int is not None:
            pflag = panel.get((cik_int, fy))

        doc_forms = {}
        for name, (fam, rx) in FORMS.items():
            hits = near_positions(text, rx)
            if hits:
                doc_forms[name] = hits
        for name, fam, ra, rb, width in NEARS:
            pa = near_positions(text, ra)
            pb = near_positions(text, rb)
            # width in tokens ~ width*7 chars average; use char gap bound
            n = near_fires_char(pa, pb, width * 7)
            if n:
                doc_forms[name] = pa[:n]  # approximate hit spans by a-side

        st = out["stores"][store_name]
        st["docs"] += 1
        for name, hits in doc_forms.items():
            fo = out["forms"][name]
            fo["docs"] += 1
            fo["occ"] += len(hits)
            fo["era_docs"][era] += 1
            if pflag is not None:
                fo["panel_user1" if pflag == 1 else "panel_user0"] += 1
            if reg is not None:
                fo["reg_active" if reg["any_active"] else "reg_nonactive"] += 1
                pure, mixed = window_purity(text, hits[:50])
                fo["reg_win_pure"] += pure
                fo["reg_win_mixed"] += mixed

        # filing-level scored noise over stem windows (register filings only)
        if reg is not None:
            stems = [(m.start(), m.end()) for m in STEM_RE.finditer(text)][:200]
            pure = mixed = poswin = 0
            for s, e in stems:
                win = text[max(0, s - 350): e + 350]
                has_anchor = bool(ANCHOR_RE.search(win))
                if has_anchor:
                    poswin += 1
                boil_hit = any(rx.search(win) for _, rx in FORMS.values())
                if not boil_hit:
                    for _, _, ra, rb, width in NEARS:
                        if ra.search(win) and rb.search(win):
                            boil_hit = True
                            break
                if boil_hit and not has_anchor:
                    pure += 1
                elif boil_hit and has_anchor:
                    mixed += 1
            rec = {"accession": acc, "cik": reg["cik"], "fy": reg["fy"],
                   "era": era, "any_active": reg["any_active"],
                   "classes": reg["classes"], "stem_windows": len(stems),
                   "pure": pure, "mixed": mixed, "pos_windows": poswin,
                   "share": (pure / len(stems)) if stems else None,
                   "forms": sorted(doc_forms.keys())}
            reg_seen[acc] = rec
            out["register_filings"].append(rec)
            label = NAMED_SPECIMENS.get(str(reg["cik"]))
            if label or reg["fy"] in TRANSITION_YEARS:
                det = {"label": label or f"transition-era FY{reg['fy']}",
                       "accession": acc, "cik": reg["cik"], "fy": reg["fy"],
                       "any_active": reg["any_active"], "classes": reg["classes"],
                       "form_occ": {n: len(h) for n, h in doc_forms.items()},
                       "share": rec["share"], "stem_windows": len(stems),
                       "pure": pure, "pos_windows": poswin}
                # one sample window per named form family, for source reading
                samples = {}
                for n, h in doc_forms.items():
                    s, e = h[0]
                    samples[n] = text[max(0, s - 200): e + 200]
                det["samples"] = samples
                out["specimens"].append(det)
    out["stores"][store_name]["failures"] = failures
    out["stores"][store_name]["register_joined"] = len(reg_seen)
    con.close()


def price_spans(out):
    if not SPAN_DIR or not LABELS_A:
        out["spans"] = {"note": "span inputs absent"}
        return
    labels = {}
    for lp in (LABELS_A, LABELS_B):
        if lp and Path(lp).exists():
            for row in json.loads(Path(lp).read_text()):
                labels.setdefault(row["span_key"], row["gold_label"])
    per_form = defaultdict(Counter)
    n = 0
    for path in sorted(Path(SPAN_DIR).glob("*.txt")):
        key = path.stem
        gold = labels.get(key)
        if gold is None:
            continue
        n += 1
        text = Path(path).read_text(errors="replace")
        text = " ".join(text.split())
        for name, (fam, rx) in FORMS.items():
            if rx.search(text):
                per_form[name][gold] += 1
        for name, fam, ra, rb, width in NEARS:
            if ra.search(text) and rb.search(text):
                per_form[name][gold] += 1
    out["spans"] = {"priced": n,
                    "per_form_gold": {k: dict(v) for k, v in per_form.items()},
                    "gold_counts": dict(Counter(labels[k] for k in
                                                 [p.stem for p in Path(SPAN_DIR).glob('*.txt')]
                                                 if k in labels))}


def main() -> int:
    register = load_register()
    panel = load_panel()
    out = {"forms": {}, "stores": {}, "register_filings": [], "specimens": []}
    for name, (fam, rx) in FORMS.items():
        out["forms"][name] = {"family": fam, "docs": 0, "occ": 0,
                              "era_docs": Counter(), "panel_user1": 0,
                              "panel_user0": 0, "reg_active": 0,
                              "reg_nonactive": 0, "reg_win_pure": 0,
                              "reg_win_mixed": 0}
    for name, fam, *_ in NEARS:
        out["forms"][name] = {"family": fam, "docs": 0, "occ": 0,
                              "era_docs": Counter(), "panel_user1": 0,
                              "panel_user0": 0, "reg_active": 0,
                              "reg_nonactive": 0, "reg_win_pure": 0,
                              "reg_win_mixed": 0}
    if MAIN_DB:
        out["stores"]["main1000"] = {"docs": 0}
        price_store(MAIN_DB, "main1000", register, panel, out)
    if PRE_DB:
        out["stores"]["pre2001"] = {"docs": 0}
        price_store(PRE_DB, "pre2001", register, panel, out)

    # strip simulation over register filings
    sim = {}
    for t in (0.5, 0.8, 0.9, 1.0):
        stripped_active = stripped_nonactive = 0
        for rec in out["register_filings"]:
            if rec["share"] is not None and rec["share"] >= t and rec["pos_windows"] == 0:
                if rec["any_active"]:
                    stripped_active += 1
                else:
                    stripped_nonactive += 1
        sim[str(t)] = {"stripped_active_cost": stripped_active,
                       "stripped_nonactive_value": stripped_nonactive}
    out["strip_simulation"] = sim
    price_spans(out)
    for fo in out["forms"].values():
        fo["era_docs"] = dict(fo["era_docs"])
    OUT_JSON.write_text(json.dumps(out, indent=1))
    print(f"WROTE {OUT_JSON} forms={len(out['forms'])} "
          f"register_filings={len(out['register_filings'])} "
          f"specimens={len(out['specimens'])} strip={sim}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
