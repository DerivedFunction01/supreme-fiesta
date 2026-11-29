#!/usr/bin/env python3
"""Lane 04 — prefixed usage-verb anchor family scan (SPEC S7 amendment,
0425471). Finds the positive usage-verb forms in first-person /
self-reference forms over the fixture corpus: subject (we / the
company / the registrant / the partnership / the bank / the fund) +
usage verb, with subject-verb agreement, and prices their spotting:
documents where a form fires within 35 tokens of an IR instrument
token, on the panel and register bases of passes 1-3. Venue fire
only; fixture assembled from the staged parts, sha256-verified.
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

FIXTURE_DB = _first([os.environ.get("IR_FIXTURE_DB"), SCRIPT_DIR / "fixture.sqlite", Path.cwd() / "fixture.sqlite"])
PANEL_CSV = _first([SCRIPT_DIR / "derivatives_data.csv", REPO / "data/oracle/derivatives_data.csv", Path.cwd() / "derivatives_data.csv"])
REGISTER_CSV = _first([SCRIPT_DIR / "knowns.csv", REPO / "register/knowns.csv", Path.cwd() / "knowns.csv"])
OUT_JSON = Path(os.environ.get("IR_OUT", SCRIPT_DIR / "ir-verbs-data.json"))

class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []; self._skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"): self._skip += 1
        if tag in ("p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th"): self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip: self._skip -= 1
    def handle_data(self, data):
        if not self._skip: self.parts.append(data)

def html_to_text(raw: bytes) -> str:
    p = _TextExtractor(); p.feed(raw.decode("utf-8", errors="replace"))
    return " ".join("".join(p.parts).split())

TOKEN_RE = re.compile(r"[a-z]+")

SUBJECTS = {"we": ("we",), "company": ("the", "company"), "registrant": ("the", "registrant"),
            "partnership": ("the", "partnership"), "bank": ("the", "bank"), "fund": ("the", "fund")}
# verb family: (we-form tokens, third-person tokens)
VERBS = {
    "use": (("use",), ("uses",)), "used": (("used",), ("used",)),
    "utilize": (("utilize",), ("utilizes",)), "utilized": (("utilized",), ("utilized",)),
    "employ": (("employ",), ("employs",)), "employed": (("employed",), ("employed",)),
    "maintain": (("maintain",), ("maintains",)), "maintained": (("maintained",), ("maintained",)),
    "hold": (("hold",), ("holds",)), "held": (("held",), ("held",)),
    "enter_into": (("enter", "into"), ("enters", "into")),
    "entered_into": (("entered", "into"), ("entered", "into")),
    "have_entered_into": (("have", "entered", "into"), ("has", "entered", "into")),
    "engage_in": (("engage", "in"), ("engages", "in")),
    "engaged_in": (("engaged", "in"), ("engaged", "in")),
}
FORMS = {}  # form name -> token tuple
for sname, stoks in SUBJECTS.items():
    for vname, (we_f, tp_f) in VERBS.items():
        vtoks = we_f if sname == "we" else tp_f
        FORMS[f"{sname}_{vname}"] = stoks + vtoks

INSTR = {"swap", "swaps", "cap", "caps", "floor", "floors", "collar", "collars", "swaption", "swaptions"}

def phrase_positions(tokens, spec):
    k = len(spec)
    return [i for i in range(len(tokens) - k + 1) if tuple(tokens[i:i + k]) == spec]

def near_any(pos_a, pos_b, width):
    import bisect
    if not pos_a or not pos_b: return False
    sb = sorted(pos_b)
    for s in pos_a:
        k = bisect.bisect_left(sb, s)
        for j in (k - 1, k):
            if 0 <= j < len(sb) and abs(sb[j] - s) <= width: return True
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
            if r["risk_class"] != "ir": continue
            st = r["state"]
            state = ("ACTIVE_YE" if st.startswith("ACTIVE_YE") else "INACTIVE" if st.startswith("INACTIVE")
                     else "EXITED_YE" if st.startswith("EXITED_YE") else "UNRESOLVED")
            register[r["accession"]] = state
    con = sqlite3.connect(f"file:{FIXTURE_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute("SELECT accession, report_date, body_sha256 FROM cases").fetchall()
    dctx = zstandard.ZstdDecompressor()
    doc_forms = {}   # acc -> set of forms firing anywhere
    doc_near = {}    # acc -> set of forms within 35 of an instrument token
    meta = {}
    failures = []
    for idx, case in enumerate(cases):
        if idx % 250 == 0: print(f"progress {idx}/{len(cases)}", flush=True)
        acc = case["accession"]
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?", (case["body_sha256"],)).fetchone()
        if blob is None: failures.append(acc); continue
        try: raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        except Exception: failures.append(acc); continue
        toks = TOKEN_RE.findall(html_to_text(raw).lower())
        cik = int(acc.split("-")[0]); fy = int((case["report_date"] or "0000")[:4])
        meta[acc] = {"cik": cik, "fy": fy, "era": era_of(fy), "panel_ir": panel.get((cik, fy)), "register": register.get(acc)}
        instr_pos = [i for i, t in enumerate(toks) if t in INSTR]
        fired, near = set(), set()
        for name, spec in FORMS.items():
            pp = phrase_positions(toks, spec)
            if pp:
                fired.add(name)
                if near_any(pp, instr_pos, 35): near.add(name)
        doc_forms[acc] = fired; doc_near[acc] = near
    def price(docset):
        tp = sum(1 for a, m in meta.items() if a in docset and m["panel_ir"] == 1)
        fp = sum(1 for a, m in meta.items() if a in docset and m["panel_ir"] == 0)
        fn = sum(1 for a, m in meta.items() if a not in docset and m["panel_ir"] == 1)
        reg = Counter()
        for a, m in meta.items():
            if m["register"]: reg[(m["register"], a in docset)] += 1
        return {"docs": len(docset), "panel": {"tp": tp, "fp": fp, "fn": fn,
                "precision": round(tp / (tp + fp), 4) if tp + fp else None,
                "recall": round(tp / (tp + fn), 4) if tp + fn else None},
                "register": {f"{k[0]}|{'fired' if k[1] else 'silent'}": v for k, v in sorted(reg.items())}}
    out = {"n_docs": len(meta), "failures": failures, "forms": {}, "forms_near35": {}}
    for name in FORMS:
        out["forms"][name] = price({a for a, s in doc_forms.items() if name in s})
        out["forms_near35"][name] = price({a for a, s in doc_near.items() if name in s})
    out["family_union_anywhere"] = price({a for a, s in doc_forms.items() if s})
    out["family_union_near35"] = price({a for a, s in doc_near.items() if s})
    # verb-family unions near35 (subject-agnostic)
    fam = {}
    for vname in VERBS:
        fam[vname] = price({a for a, s in doc_near.items() if any(n.endswith("_" + vname) for n in s)})
    out["verb_family_near35"] = fam
    with open(OUT_JSON, "w") as fh: json.dump(out, fh, indent=1)
    print("family union near35:", json.dumps(out["family_union_near35"]))
    for name, v in sorted(out["forms_near35"].items(), key=lambda kv: -kv[1]["docs"])[:15]:
        print("near35", name, v["docs"], v["panel"], v["register"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
