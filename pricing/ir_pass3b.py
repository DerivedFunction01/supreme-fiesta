#!/usr/bin/env python3
"""Lane 04 pass 3b — mortgage-pipeline tail leaf pricing.

Pass 3's per-doc fired sets named the carrier's only two register
ACTIVE misses on the enlarged basis, and both are the same family:
mortgage-pipeline derivatives (interest rate lock commitments and
forward sale commitments) whose evidence prose carries no swap token
near "interest rate" — 357294 FY2010 and 1098151 FY2017. This pass
prices the candidate leaf family for that residue over the same
1,000-fixture population, same panel and register bases as pass 3.
Venue fire only (local-main); fixture assembled from the staged
parts in the pass-3 run's stage dir, sha256-verified.
"""
from __future__ import annotations
import csv, json, os, re, sqlite3, sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
import zstandard

SCRIPT_DIR = Path(__file__).resolve().parent
REPO = SCRIPT_DIR.parent

def _first(cands):
    for c in cands:
        if c and Path(c).exists():
            return Path(c)
    return None

FIXTURE_DB = _first([os.environ.get("IR_FIXTURE_DB"), SCRIPT_DIR / "fixture.sqlite",
                     Path.cwd() / "fixture.sqlite"])
PANEL_CSV = _first([SCRIPT_DIR / "derivatives_data.csv", REPO / "data/oracle/derivatives_data.csv",
                    Path.cwd() / "derivatives_data.csv"])
REGISTER_CSV = _first([SCRIPT_DIR / "knowns.csv", REPO / "register/knowns.csv",
                       Path.cwd() / "knowns.csv"])
OUT_JSON = Path(os.environ.get("IR_OUT", SCRIPT_DIR / "ir-pass3b-data.json"))

class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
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
    parser = _TextExtractor()
    parser.feed(raw.decode("utf-8", errors="replace"))
    return " ".join("".join(parser.parts).split())

TOKEN_RE = re.compile(r"[a-z]+")

def P(*positions):
    return tuple(frozenset(p) if isinstance(p, (list, tuple)) else frozenset([p]) for p in positions)

PHRASES = {
    "ph_irlock": P("interest", "rate", ["lock", "locks"]),
    "ph_irlockcommit": P("interest", "rate", ["lock", "locks"], ["commitment", "commitments"]),
    "ph_lockcommit": P(["lock", "locks"], ["commitment", "commitments"]),
    "ph_ratelock": P("rate", ["lock", "locks"]),
    "ph_fwdcommit": P("forward", ["commitment", "commitments"]),
    "ph_mandatorycommit": P("mandatory", ["commitment", "commitments"]),
    # carrier, for the marginal-over-C price (pass 1/2 definitions)
    "ph_irs": P("interest", "rate", ["swap", "swaps"]),
}
IR_TOKENS = P("interest", "rate")

def phrase_positions(tokens, spec):
    k = len(spec)
    return [i for i in range(len(tokens) - k + 1)
            if all(tokens[i + j] in spec[j] for j in range(k))]

def near_fires(pos_a, pos_b, width, len_b=1):
    import bisect
    if not pos_a or not pos_b:
        return False
    starts = sorted(pos_b)
    for s in pos_a:
        k = bisect.bisect_left(starts, s)
        for j in (k - 1, k):
            if 0 <= j < len(starts):
                if max(starts[j] - (s + 2), s - (starts[j] + len_b)) <= width:
                    return True
    return False

def era_of(y):
    return "pre133" if y < 2001 else "fas133" if y <= 2008 else "fas161" if y <= 2012 else "offsetting" if y <= 2018 else "asu2017-12"

def main():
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
            register[r["accession"]] = {"state": state, "cik": int(r["cik"]), "fy": int(r["fiscal_year"])}
    con = sqlite3.connect(f"file:{FIXTURE_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute("SELECT accession, form, filing_date, report_date, body_sha256 FROM cases").fetchall()
    dctx = zstandard.ZstdDecompressor()
    form_docs = defaultdict(set)
    doc_meta = {}
    failures = []
    for idx, case in enumerate(cases):
        if idx % 200 == 0:
            print(f"progress {idx}/{len(cases)}", flush=True)
        acc = case["accession"]
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (case["body_sha256"],)).fetchone()
        if blob is None:
            failures.append(acc); continue
        try:
            raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        except Exception:
            failures.append(acc); continue
        text = html_to_text(raw)
        toks = TOKEN_RE.findall(text.lower())
        cik = int(acc.split("-")[0]); fy = int((case["report_date"] or "0000")[:4])
        doc_meta[acc] = {"cik": cik, "fy": fy, "era": era_of(fy),
                         "panel_ir": panel.get((cik, fy)),
                         "register": register.get(acc, {}).get("state")}
        fired = set()
        pos = {name: phrase_positions(toks, spec) for name, spec in PHRASES.items()}
        for name, pp in pos.items():
            if pp:
                fired.add(name)
        ir_pos = phrase_positions(toks, IR_TOKENS)
        swap_pos = [i for i, t in enumerate(toks) if t in ("swap", "swaps")]
        lock_pos = [i for i, t in enumerate(toks) if t in ("lock", "locks")]
        if near_fires(ir_pos, swap_pos, 6):
            fired.add("n_ir_swap_w6")
        if near_fires(ir_pos, lock_pos, 6):
            fired.add("n_ir_lock_w6")
        for name in fired:
            form_docs[name].add(acc)
    def price(docs):
        joined = {a: m for a, m in doc_meta.items() if m["panel_ir"] is not None}
        tp = sum(1 for a, m in joined.items() if a in docs and m["panel_ir"] == 1)
        fp = sum(1 for a, m in joined.items() if a in docs and m["panel_ir"] == 0)
        fn = sum(1 for a, m in joined.items() if a not in docs and m["panel_ir"] == 1)
        reg = Counter()
        for a, m in doc_meta.items():
            if m["register"]:
                reg[(m["register"], a in docs)] += 1
        return {"docs": len(docs),
                "panel": {"tp": tp, "fp": fp, "fn": fn,
                          "precision": round(tp / (tp + fp), 4) if tp + fp else None,
                          "recall": round(tp / (tp + fn), 4) if tp + fn else None},
                "register": {f"{k[0]}|{'fired' if k[1] else 'silent'}": v for k, v in sorted(reg.items())}}
    def U(*names):
        out = set()
        for n in names:
            out |= form_docs.get(n, set())
        return out
    C = U("n_ir_swap_w6") | U("ph_irs")
    tail = U("ph_irlock", "ph_irlockcommit", "n_ir_lock_w6")
    out = {"n_docs": len(doc_meta), "failures": failures,
           "register_docs": sum(1 for m in doc_meta.values() if m["register"]),
           "forms": {}, "carrier_repro": price(C)}
    for name in list(PHRASES) + ["n_ir_lock_w6"]:
        out["forms"][name] = price(U(name))
    out["tail_union (irlock forms)"] = price(tail)
    extra = tail - C
    out["tail_marginal_over_C"] = {
        "extra_docs": len(extra), **price(extra),
        "extra_register_named": {a: doc_meta[a]["register"] for a in sorted(extra) if doc_meta[a]["register"]},
        "extra_panel_tp_named": sorted(a for a in extra if doc_meta[a]["panel_ir"] == 1)}
    out["C | tail"] = price(C | tail)
    with open(OUT_JSON, "w") as fh:
        json.dump(out, fh, indent=1)
    for k, v in out["forms"].items():
        print(k, v["docs"], v["panel"], v["register"])
    print("tail marginal:", json.dumps(out["tail_marginal_over_C"]))
    print("C|tail:", json.dumps(out["C | tail"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
