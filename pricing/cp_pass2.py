#!/usr/bin/env python3
"""Lane 06 (CP cascade) — second pricing pass, VENUE form.

Combination pricing of the pass-1 kept set (SPEC S7: combinations are
priced before any elimination is adopted; pass 1 priced forms singly).
Self-contained: reads derivatives_data.csv, knowns.csv and fixture.sqlite
from its own directory (the run dir, where the job's uploads land and the
venue-side fixture copy is linked).

Per document, over the same tokenisation as pass 1:
- qualifying occurrence positions for every pass-1 form (for a NEAR form,
  an A-side occurrence qualifies when a B-side token sits within the
  width), each occurrence flagged when its +-30-token context matches the
  pass-1 non-use pattern set;
- raw fire = >=1 qualifying occurrence; negation-filtered fire = >=1
  qualifying occurrence NOT in a non-use context (the negation stage
  pass 1 proved necessary: no form is negation-safe on its own);
- collar conjunctions: zero-cost collar(s) occurrence within 20 tokens
  of a commodity token, and collar-phrase doc-AND anchor-union.

Combinations (unions/intersections of the kept forms) are priced raw and
negation-filtered on both references (neither is truth): (a) oracle panel
cp flag joined CIK x fiscal year (196 docs in pass 1); (b) gold register
CP states joined by accession. Era splits use the SPEC eras by fiscal
year. Writes cp_pass2_results.json beside itself and prints summaries.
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
# NEAR forms priced with qualifying occurrences in pass 2: the pass-1 kept
# NEARs. (sa, sb, width); sb may be the sentinel "FAIRVALUE" / "COMMODTOK".
NEARS = {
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
    ("0000060714-05-000014", "LSB FY2004 (acc per pass-1 miss list)", "ACTIVE_YE", "missed by all but broad instr-NEARs in pass 1"),
    ("0000023194-02-000012", "Comstock FY2001", "ACTIVE_YE", "missed by all three anchor NEARs in pass 1"),
]

ANCHORS = ["commod* NEAR20 designated", "commod* NEAR20 notional", "commod* NEAR20 fair value"]
PHRASE_SET = ["commodity contracts", "commodity derivatives", "commodity swaps",
              "natural gas swaps", "natural gas futures"]
RECALL_PAIR = ["derivative NEAR15 commod*", "commod* NEAR10 contract"]
COLLAR_NEAR = "zero-cost collar(s) NEAR20 commod-token"
COLLAR_ANCHOR = "zero-cost collar(s) AND anchor-union (doc)"
SINGLES = ANCHORS + PHRASE_SET + RECALL_PAIR + [
    "commodity price risk", "zero-cost collars", "zero-cost collar",
    COLLAR_NEAR, COLLAR_ANCHOR, "commod* NEAR20 outstanding",
]
COMBOS = {
    "A anchors (union)": ANCHORS,
    "P phrases (union)": PHRASE_SET,
    "R recall pair (union)": RECALL_PAIR,
    "A + P": ANCHORS + PHRASE_SET,
    "A + R": ANCHORS + RECALL_PAIR,
    "P + R": PHRASE_SET + RECALL_PAIR,
    "A + P + R": ANCHORS + PHRASE_SET + RECALL_PAIR,
    "A cap R (intersection)": None,  # special-cased
    "U full kept union": ANCHORS + PHRASE_SET + RECALL_PAIR + [COLLAR_NEAR, "commodity price risk"],
    "U + collar-anchor variant": ANCHORS + PHRASE_SET + RECALL_PAIR + [COLLAR_NEAR, COLLAR_ANCHOR, "commodity price risk"],
}
ERA_ORDER = ["pre-FAS133", "FAS133", "FAS161", "offsetting-ASU", "ASU2017-12"]


def era_of(year):
    if year is None:
        return None
    if year < 2001:
        return "pre-FAS133"
    if year <= 2008:
        return "FAS133"
    if year <= 2012:
        return "FAS161"
    if year <= 2018:
        return "offsetting-ASU"
    return "ASU2017-12"


def phrase_positions(tokens, pos, phrase):
    out = []
    n = len(phrase)
    for i in pos.get(phrase[0], ()):
        if tuple(tokens[i:i + n]) == phrase:
            out.append(i)
    return out


def qualifying(pa, pb, w):
    """A-side positions with a B-side token within +-w."""
    out = []
    for a in pa:
        j = bisect_left(pb, a - w)
        if j < len(pb) and pb[j] <= a + w:
            out.append(a)
    return out


def any_near(pa, pb, w):
    for a in pa:
        j = bisect_left(pb, a - w)
        if j < len(pb) and pb[j] <= a + w:
            return True
    return False


def doc_form_occs(tokens, pos):
    """{form: [occurrence positions]} of qualifying occurrences, one doc."""
    occs = {}
    for name, phrase in PHRASES.items():
        p = phrase_positions(tokens, pos, phrase)
        if p:
            occs[name] = p
    commstar = sorted(pos["commodity"] + pos["commodities"])
    fv_pos = phrase_positions(tokens, pos, ("fair", "value"))
    if commstar and fv_pos:
        q = qualifying(commstar, fv_pos, 20)
        if q:
            occs["commod* NEAR20 fair value"] = q
    for name, (sa, sb, w) in NEARS.items():
        pa = sorted(i for t in sa for i in pos[t])
        pb = sorted(i for t in sb for i in pos[t])
        if pa and pb:
            q = qualifying(pa, pb, w)
            if q:
                occs[name] = q
    # collar conjunctions
    collar_pos = sorted(occs.get("zero-cost collars", []) + occs.get("zero-cost collar", []))
    if collar_pos:
        comm_pos = sorted(i for t in COMMODITY for i in pos[t])
        if comm_pos:
            q = qualifying(collar_pos, comm_pos, 20)
            if q:
                occs[COLLAR_NEAR] = q
        if any(a in occs for a in ANCHORS):
            occs[COLLAR_ANCHOR] = collar_pos
    return occs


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

    # per-doc: raw fire sets, filtered fire sets (form names), occ audit
    doc_raw = {}
    doc_filt = {}
    doc_meta = {}
    occ_audit = defaultdict(lambda: [0, 0])  # form -> [occurrences, in-nonuse]
    other_hits = defaultdict(list)
    failures = []
    trap_detail = {}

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
        occs = doc_form_occs(tokens, pos)
        raw_set, filt_set = set(), set()
        for name, plist in occs.items():
            raw_set.add(name)
            kept = False
            for a in plist[:200]:
                ctx = " ".join(tokens[max(0, a - 30):a + 6])
                neg = bool(NONUSE_RE.search(ctx))
                occ_audit[name][0] += 1
                if neg:
                    occ_audit[name][1] += 1
                else:
                    kept = True
            if kept:
                filt_set.add(name)
        # harvest recall net (universe reference, bool only as in pass 1)
        instr_pos = sorted(i for t in INSTRUMENT for i in pos[t])
        comm_pos = sorted(i for t in COMMODITY for i in pos[t])
        if instr_pos and comm_pos and any_near(instr_pos, comm_pos, 10):
            raw_set.add("instr NEAR10 commodityword (recall net)")
        doc_raw[acc] = raw_set
        doc_filt[acc] = filt_set
        for name, rx in OTHER_PATTERNS.items():
            if rx.search(low):
                other_hits[name].append(acc)
        if acc in {t[0] for t in TRAPS}:
            trap_detail[acc] = (sorted(raw_set), sorted(filt_set))
        if idx % 250 == 0:
            print(f"  ...{idx}/1000", file=sys.stderr)

    def member_fire(firemap, acc, members):
        s = firemap[acc]
        return any(m in s for m in members)

    def price_set(firemap, members, inter=False):
        """Price a form/combo (set of member names) under one fire map."""
        def fires(acc):
            if inter:
                a_ok = any(m in firemap[acc] for m in ANCHORS)
                r_ok = any(m in firemap[acc] for m in RECALL_PAIR)
                return a_ok and r_ok
            return member_fire(firemap, acc, members)
        tp = fp = fn = tn = joined = 0
        for acc, (cik, fy, _, _) in doc_meta.items():
            if fy is None or (cik, fy) not in panel:
                continue
            joined += 1
            p = panel[(cik, fy)]
            f = fires(acc)
            if f and p:
                tp += 1
            elif f and not p:
                fp += 1
            elif not f and p:
                fn += 1
            else:
                tn += 1
        reg_pos = reg_inact = reg_miss = reg_docs = 0
        detail = []
        for acc, (state, cik, fy) in register.items():
            if acc not in doc_meta:
                continue
            reg_docs += 1
            if state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                continue
            f = fires(acc)
            pos_state = state in ("ACTIVE_YE", "EXITED_YE")
            if f and pos_state:
                reg_pos += 1
            elif f and not pos_state:
                reg_inact += 1
                detail.append((acc, state, "FIRED-on-INACTIVE"))
            elif not f and pos_state:
                reg_miss += 1
                detail.append((acc, state, "MISSED-positive"))
        return {
            "panel_joined": joined, "panel_tp": tp, "panel_fp": fp,
            "panel_fn": fn, "panel_tn": tn,
            "panel_precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "panel_recall": round(tp / (tp + fn), 3) if tp + fn else None,
            "register_docs": reg_docs, "reg_fire_on_positive": reg_pos,
            "reg_fire_on_inactive": reg_inact, "reg_missed_positive": reg_miss,
            "reg_detail": detail,
            "docs_fired": sum(1 for acc in doc_meta if fires(acc)),
        }

    def price_eras(members, inter=False):
        """Era splits on both bases, raw and filtered, for one combo."""
        out = {}
        for stage, firemap in (("raw", doc_raw), ("filtered", doc_filt)):
            def fires(acc):
                if inter:
                    return (any(m in firemap[acc] for m in ANCHORS)
                            and any(m in firemap[acc] for m in RECALL_PAIR))
                return member_fire(firemap, acc, members)
            reg_era = {}
            for acc, (state, cik, fy) in register.items():
                if acc not in doc_meta or state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                    continue
                e = era_of(int(fy))
                cell = reg_era.setdefault(e, {"pos": 0, "pos_fired": 0, "inact": 0, "inact_fired": 0})
                if state in ("ACTIVE_YE", "EXITED_YE"):
                    cell["pos"] += 1
                    cell["pos_fired"] += int(fires(acc))
                else:
                    cell["inact"] += 1
                    cell["inact_fired"] += int(fires(acc))
            pan_era = {}
            for acc, (cik, fy, _, _) in doc_meta.items():
                if fy is None or (cik, fy) not in panel:
                    continue
                e = era_of(fy)
                cell = pan_era.setdefault(e, {"n": 0, "tp": 0, "fp": 0, "fn": 0, "tn": 0})
                cell["n"] += 1
                p = panel[(cik, fy)]
                f = fires(acc)
                if f and p:
                    cell["tp"] += 1
                elif f and not p:
                    cell["fp"] += 1
                elif not f and p:
                    cell["fn"] += 1
                else:
                    cell["tn"] += 1
            for cell in pan_era.values():
                tp, fp, fn = cell["tp"], cell["fp"], cell["fn"]
                cell["precision"] = round(tp / (tp + fp), 3) if tp + fp else None
                cell["recall"] = round(tp / (tp + fn), 3) if tp + fn else None
            out[stage] = {"register": reg_era, "panel": pan_era}
        return out

    def filter_effect(members, inter=False):
        """What the negation stage removes, per combination."""
        def fires(firemap, acc):
            if inter:
                return (any(m in firemap[acc] for m in ANCHORS)
                        and any(m in firemap[acc] for m in RECALL_PAIR))
            return member_fire(firemap, acc, members)
        eff = {"reg_removed_inactive": [], "reg_lost_positive": [],
               "panel_removed_cp0": 0, "panel_lost_cp1": 0}
        for acc, (state, cik, fy) in register.items():
            if acc not in doc_meta or state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                continue
            if fires(doc_raw, acc) and not fires(doc_filt, acc):
                if state in ("ACTIVE_YE", "EXITED_YE"):
                    eff["reg_lost_positive"].append(acc)
                else:
                    eff["reg_removed_inactive"].append(acc)
        for acc, (cik, fy, _, _) in doc_meta.items():
            if fy is None or (cik, fy) not in panel:
                continue
            if fires(doc_raw, acc) and not fires(doc_filt, acc):
                if panel[(cik, fy)]:
                    eff["panel_lost_cp1"] += 1
                else:
                    eff["panel_removed_cp0"] += 1
        return eff

    results = {"singles": {}, "combos": {}, "eras": {}, "filter_effects": {}}
    for name in SINGLES:
        results["singles"][name] = {
            "raw": price_set(doc_raw, [name]),
            "filtered": price_set(doc_filt, [name]),
        }
    for name, members in COMBOS.items():
        inter = members is None
        mem = [] if inter else members
        results["combos"][name] = {
            "raw": price_set(doc_raw, mem, inter),
            "filtered": price_set(doc_filt, mem, inter),
        }
        results["filter_effects"][name] = filter_effect(members if not inter else [], inter)
    for name in ["A anchors (union)", "A + P", "A + P + R", "U full kept union"]:
        results["eras"][name] = price_eras(COMBOS[name])

    out = {
        "n_docs": len(doc_meta), "failures": failures,
        "panel_rows_with_cp_flag": len(panel),
        "register_cp_rows": len(register),
        "occ_audit": {k: {"occurrences_audited": v[0], "in_nonuse_context": v[1]}
                      for k, v in sorted(occ_audit.items())},
        "results": results,
        "other_class_specimens": {k: v for k, v in other_hits.items()},
        "traps": {acc: {"label": lbl, "state": st, "trap": tr,
                        "raw": trap_detail.get(acc, ([], []))[0],
                        "filtered": trap_detail.get(acc, ([], []))[1]}
                  for acc, lbl, st, tr in TRAPS},
    }
    with open(HERE / "cp_pass2_results.json", "w") as f:
        json.dump(out, f, indent=1)

    def line(name, r):
        return (f"{name:44s} fired={r['docs_fired']:4d} panelP={r['panel_precision']} "
                f"panelR={r['panel_recall']} regPos={r['reg_fire_on_positive']} "
                f"regInact={r['reg_fire_on_inactive']} regMiss={r['reg_missed_positive']}")
    print("=== SINGLES raw ===")
    for name in SINGLES:
        print(line(name, results["singles"][name]["raw"]))
    print("=== SINGLES negation-filtered ===")
    for name in SINGLES:
        print(line(name, results["singles"][name]["filtered"]))
    print("=== COMBOS raw ===")
    for name in COMBOS:
        print(line(name, results["combos"][name]["raw"]))
    print("=== COMBOS negation-filtered ===")
    for name in COMBOS:
        print(line(name, results["combos"][name]["filtered"]))
    print("=== FILTER EFFECTS (register: removed-INACTIVE / lost-positive; panel: removed-cp0 / lost-cp1) ===")
    for name, eff in results["filter_effects"].items():
        print(f"{name:44s} reg {len(eff['reg_removed_inactive'])}/{len(eff['reg_lost_positive'])} "
              f"panel {eff['panel_removed_cp0']}/{eff['panel_lost_cp1']}")
    print("other:", {k: len(v) for k, v in other_hits.items()})
    print("failures:", failures)


if __name__ == "__main__":
    main()
