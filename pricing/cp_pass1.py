#!/usr/bin/env python3
"""Lane 06 (CP cascade) — first pricing pass, VENUE form (pass of record).

Self-contained: reads derivatives_data.csv, knowns.csv and fixture.sqlite
from its own directory (the run dir, where the job's uploads land).
Prices candidate CP phrase forms (derived from the derivative-user
programme's battery/cp.json generated commodity x suffix families) and NEAR
variants over the 1,000 renderer 10-K fixture bodies, read as prose text.
References, neither treated as truth: (a) oracle panel cp flag, joined
CIK x fiscal year (report_date year); (b) gold register CP states, joined
by accession. Writes cp_pass1_results.json beside itself and prints the
summary plus the trap-specimen table.
"""
import csv
import json
import re
import sqlite3
import sys
from bisect import bisect_left
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
FIXTURE_DB = HERE / "fixture.sqlite"
PANEL_CSV = HERE / "derivatives_data.csv"
KNOWNS_CSV = HERE / "knowns.csv"


class TextExtractor(HTMLParser):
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
    text = raw.decode("utf-8", errors="replace")
    parser = TextExtractor()
    parser.feed(text)
    return " ".join("".join(parser.parts).split())


TOKEN_RE = re.compile(r"[a-z][a-z0-9'’.-]*")
COMMODITY = {
    "commodity", "commodities", "natural", "crude", "oil", "gasoline",
    "diesel", "heating", "propane", "butane", "ethane", "ethanol",
    "electricity", "power", "coal", "corn", "soybean", "soybeans",
    "wheat", "copper", "aluminum", "aluminium", "gold", "silver",
    "steel", "rubber", "fuel", "fuels", "energy", "lng", "lpg",
    "kerosene", "petroleum", "distillates",
}
INSTRUMENT = {
    "swap", "swaps", "futures", "forward", "forwards", "collar",
    "collars", "cap", "caps", "floor", "floors",
}
PHRASES = {
    "commodity swaps": ("commodity", "swaps"),
    "commodity swap": ("commodity", "swap"),
    "commodity futures": ("commodity", "futures"),
    "commodity contracts": ("commodity", "contracts"),
    "commodity derivatives": ("commodity", "derivatives"),
    "commodity derivative instruments": ("commodity", "derivative", "instruments"),
    "derivative commodity instruments": ("derivative", "commodity", "instruments"),
    "commodity options": ("commodity", "options"),
    "commodity hedging": ("commodity", "hedging"),
    "natural gas swaps": ("natural", "gas", "swaps"),
    "natural gas futures": ("natural", "gas", "futures"),
    "natural gas forward": ("natural", "gas", "forward"),
    "natural gas contracts": ("natural", "gas", "contracts"),
    "crude oil swaps": ("crude", "oil", "swaps"),
    "crude oil futures": ("crude", "oil", "futures"),
    "zero-cost collars": ("zero-cost", "collars"),
    "zero-cost collar": ("zero-cost", "collar"),
    "commodity price risk": ("commodity", "price", "risk"),
    "commodity notional": ("commodity", "notional"),
}
NEARS = {
    "instr NEAR25 commodityword": (INSTRUMENT, COMMODITY, 25),
    "instr NEAR10 commodityword": (INSTRUMENT, COMMODITY, 10),
    "commod* NEAR20 designated": ({"commodity", "commodities"}, {"designated"}, 20),
    "commod* NEAR20 notional": ({"commodity", "commodities"}, {"notional"}, 20),
    "commod* NEAR20 outstanding": ({"commodity", "commodities"}, {"outstanding"}, 20),
    "derivative NEAR15 commod*": ({"derivative", "derivatives"}, {"commodity", "commodities"}, 15),
    "commod* NEAR10 contract": ({"commodity", "commodities"}, {"contract", "contracts"}, 10),
}
NONUSE_RE = re.compile(
    r"(does|do|did|will) not (generally )?(use|enter into|engage in|hold|utili[sz]e)"
    r"|not use |never (use|enter)|no outstanding|no .*contracts (were |are )?outstanding"
    r"|does not (generally )?enter into",
)
OTHER_PATTERNS = {
    "weather derivative": re.compile(r"weather derivative"),
    "forward freight": re.compile(r"forward freight|freight (rate )?(derivative|forward)"),
    "emission/carbon derivative": re.compile(
        r"(emission|carbon)[^.]{0,60}derivative|derivative[^.]{0,60}(emission|carbon credit)"
    ),
}
TRAPS = [
    ("0000899751-12-000018", "Titan FY2011", "INACTIVE", "negation-blind non-use sentence"),
    ("0000052827-14-000060", "Rayonier FY2013", "ACTIVE_YE", "de minimis position 38K bbl"),
    ("0000026172-17-000007", "Cummins FY2016", "ACTIVE_YE", "zero-cost collars vocab"),
    ("0000018230-03-000130", "Caterpillar FY2002", "INACTIVE", "commodity=macro outlook"),
    ("0000897723-11-000023", "Sanmina FY2011", "INACTIVE", "single risk-factor mention"),
    ("0000046080-20-000028", "Hasbro FY2019", "INACTIVE", "commodity=macro risk prose"),
    ("0000788965-10-000009", "Hallador FY2009", "INACTIVE", "coal futures=market commentary"),
    ("0001219601-09-000010", "Crown FY2008", "ACTIVE_YE", "aluminum forwards $214M"),
    ("0001383650-12-000012", "Cheniere FY2011", "ACTIVE_YE", "gas swaps in Item 7A table"),
    ("0000823277-16-000065", "CHS FY2016", "ACTIVE_YE", "large exchange-traded book"),
    ("0000030554-13-000006", "DuPont FY2012", "ACTIVE_YE", "OTC+exchange, desig + not"),
    ("0000091142-21-000025", "A.O. Smith FY2020", "INACTIVE", "standing programme, none o/s at YE"),
]


def phrase_positions(tokens, pos, phrase):
    out = []
    n = len(phrase)
    for i in pos.get(phrase[0], ()):
        if tuple(tokens[i:i + n]) == phrase:
            out.append(i)
    return out


def near_fire(pos_a, pos_b, w):
    for a in pos_a:
        j = bisect_left(pos_b, a - w)
        if j < len(pos_b) and pos_b[j] <= a + w:
            return True
    return False


def doc_forms(tokens, pos):
    """Return {form_name: occurrence positions or []} for one document."""
    hits = {}
    for name, phrase in PHRASES.items():
        p = phrase_positions(tokens, pos, phrase)
        if p:
            hits[name] = p
    instr_pos = sorted(i for t in INSTRUMENT for i in pos[t])
    comm_pos = sorted(i for t in COMMODITY for i in pos[t])
    if comm_pos:
        hits["commodityword alone (any)"] = comm_pos
    fv_pos = phrase_positions(tokens, pos, ("fair", "value"))
    if instr_pos and fv_pos and near_fire(instr_pos, fv_pos, 25):
        hits["instr NEAR25 fair value"] = instr_pos
    commstar = sorted(pos["commodity"] + pos["commodities"])
    if commstar and fv_pos and near_fire(commstar, fv_pos, 20):
        hits["commod* NEAR20 fair value"] = commstar
    for name, (sa, sb, w) in NEARS.items():
        pa = sorted(i for t in sa for i in pos[t])
        pb = sorted(i for t in sb for i in pos[t])
        if pa and pb and near_fire(pa, pb, w):
            hits[name] = pa
    return hits


def main():
    panel = {}
    with open(PANEL_CSV) as f:
        for row in csv.DictReader(f):
            cp = row["cp_user"].strip()
            if cp in ("0", "1"):
                panel[(int(row["cik"]), int(row["year"]))] = int(cp)
    register = {}
    with open(KNOWNS_CSV) as f:
        for row in csv.DictReader(f):
            if row["risk_class"] == "cp":
                register[row["accession"]] = (
                    row["state"].split(" - ")[0].strip(), row["cik"], row["fiscal_year"])

    con = sqlite3.connect(FIXTURE_DB)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, form, filing_date, report_date, body_sha256 FROM cases"
    ).fetchall()
    dctx = zstandard.ZstdDecompressor()

    form_names = list(PHRASES) + list(NEARS) + [
        "commodityword alone (any)", "instr NEAR25 fair value",
        "commod* NEAR20 fair value"]
    fired = {name: set() for name in form_names}
    occ_neg = defaultdict(lambda: [0, 0])
    digit_near = defaultdict(lambda: [0, 0])
    subj_sparse_fire = defaultdict(int)
    other_hits = defaultdict(list)
    doc_meta = {}
    failures = []
    trap_tokens = {}

    for idx, case in enumerate(cases):
        acc = case["accession"]
        blob = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
            (case["body_sha256"],)).fetchone()
        if blob is None:
            failures.append(acc)
            continue
        try:
            raw = dctx.decompress(blob[0], max_output_size=64 * 1024 * 1024)
        except Exception:
            failures.append(acc)
            continue
        text = html_to_text(raw)
        low = text.lower()
        tokens = TOKEN_RE.findall(low)
        cik = int(acc.split("-")[0])
        fy = int((case["report_date"] or "0000")[:4]) if case["report_date"] else None
        doc_meta[acc] = (cik, fy, case["form"], case["filing_date"])
        pos = defaultdict(list)
        for i, t in enumerate(tokens):
            pos[t].append(i)
        subj_mentions = sum(len(v) for t, v in pos.items()
                            if t.startswith(("derivat", "hedg")))
        hits_here = doc_forms(tokens, pos)
        for name, p in hits_here.items():
            fired[name].add(acc)
            if name in PHRASES:
                for a in p:
                    digit_near[name][0] += 1
                    window = tokens[max(0, a - 15):a + len(PHRASES[name]) + 15]
                    if any(any(ch.isdigit() for ch in w) for w in window):
                        digit_near[name][1] += 1
            for a in p[:200]:
                ctx = " ".join(tokens[max(0, a - 30):a + 6])
                occ_neg[name][0] += 1
                if NONUSE_RE.search(ctx):
                    occ_neg[name][1] += 1
            if subj_mentions <= 2:
                subj_sparse_fire[name] += 1
        for name, rx in OTHER_PATTERNS.items():
            if rx.search(low):
                other_hits[name].append(acc)
        if acc in {t[0] for t in TRAPS}:
            trap_tokens[acc] = hits_here
        if idx % 250 == 0:
            print(f"  ...{idx}/1000", file=sys.stderr)

    def price(name):
        docs = fired[name]
        tp = fp = fn = tn = joined = 0
        for acc, (cik, fy, _, _) in doc_meta.items():
            if fy is None or (cik, fy) not in panel:
                continue
            joined += 1
            p = panel[(cik, fy)]
            f = acc in docs
            if f and p:
                tp += 1
            elif f and not p:
                fp += 1
            elif not f and p:
                fn += 1
            else:
                tn += 1
        reg_hit_pos = reg_hit_neg = reg_miss_pos = reg_docs = 0
        reg_detail = []
        for acc, (state, cik, fy) in register.items():
            if acc not in doc_meta:
                continue
            reg_docs += 1
            if state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                continue
            f = acc in docs
            pos_state = state in ("ACTIVE_YE", "EXITED_YE")
            if f and pos_state:
                reg_hit_pos += 1
            elif f and not pos_state:
                reg_hit_neg += 1
                reg_detail.append((acc, state, "FIRED-on-INACTIVE"))
            elif not f and pos_state:
                reg_miss_pos += 1
                reg_detail.append((acc, state, "MISSED-positive"))
        return {
            "docs_fired": len(docs),
            "panel_joined": joined, "panel_tp": tp, "panel_fp": fp,
            "panel_fn": fn, "panel_tn": tn,
            "panel_precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "panel_recall": round(tp / (tp + fn), 3) if tp + fn else None,
            "register_docs": reg_docs, "reg_fire_on_positive": reg_hit_pos,
            "reg_fire_on_inactive": reg_hit_neg, "reg_missed_positive": reg_miss_pos,
            "reg_detail": reg_detail,
            "occurrences_audited": occ_neg[name][0],
            "occurrences_in_nonuse_context": occ_neg[name][1],
            "sparse_subject_fired_docs": subj_sparse_fire[name],
        }

    results = {name: price(name) for name in form_names}
    for name in PHRASES:
        results[name]["occurrences"] = digit_near[name][0]
        results[name]["occ_with_digit_within15"] = digit_near[name][1]

    out = {
        "n_docs": len(doc_meta), "failures": failures,
        "panel_rows_with_cp_flag": len(panel),
        "register_cp_rows": len(register),
        "forms": results,
        "other_class_specimens": {k: v for k, v in other_hits.items()},
    }
    with open(HERE / "cp_pass1_results.json", "w") as f:
        json.dump(out, f, indent=1)
    for name in form_names:
        r = results[name]
        print(f"{name:38s} fired={r['docs_fired']:4d} panelP={r['panel_precision']} "
              f"panelR={r['panel_recall']} regFirePos={r['reg_fire_on_positive']} "
              f"regFireInact={r['reg_fire_on_inactive']} regMissPos={r['reg_missed_positive']} "
              f"nonuseOcc={r['occurrences_in_nonuse_context']}/{r['occurrences_audited']}")
    print("other:", {k: len(v) for k, v in other_hits.items()})
    print()
    print("TRAP TABLE (FIRE = form fires on the specimen)")
    hdr = ["specimen", "register"] + form_names
    print(" | ".join(hdr))
    for acc, label, state, trap in TRAPS:
        hits = trap_tokens.get(acc)
        if hits is None:
            print(f"{label} | {state} | NOT IN FIXTURE STORE")
            continue
        cells = ["FIRE" if n in hits else "." for n in form_names]
        print(" | ".join([f"{label} ({trap})", state] + cells))


if __name__ == "__main__":
    main()
