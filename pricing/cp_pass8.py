#!/usr/bin/env python3
"""Lane 06 (CP cascade) — enlarged-register pass, VENUE form.

Pass 1/2 priced the kept forms over the 1,000 renderer fixtures against
the register as it then stood (40 CP docs, no pre-2001 rows). This pass
prices the same tree — plus the new vocabulary leaves the enlarged
register's misses name — over the bodies of EVERY register CP accession
(222 accessions, all eras, document sets as captured), against:
  (a) gold: the register's adjudicated CP states (accession-keyed);
  (b) the oracle panel's cp flag, as carried in each register row's
      panel_reading (the Campbell >=20-total / >=3-per-class threshold
      cascade's own output — priced per era as the threshold family).

Tree stages (QUERY-TREE-PLAN cascade order):
  A anchors (designated / notional / fair-value NEAR20 commod*)
  P exact + commodity-specific phrases
  R recall pair (derivative NEAR15 commod*, commod* NEAR10 contract)
  V new vocabulary leaves, one family at a time:
    V-var    VaR-by-category statement forms (Dean Witter FY1998 family)
    V-trans  SFAS 133 transition / cumulative-effect forms
    V-tr     total-return agreement forms (SunAmerica family; the
             battery's "total return swap" n-gram is priced beside the
             era form "total return agreements" it misses)
  Negation stage: pass-2's explicit-non-use occurrence filter, priced
  over every combination (Titan / Bonanza mechanism).
Subsidiary-statement positions (Newmont FY2000 family) are not a leaf:
they are the document-set union property of the population itself —
the captured body IS the document set, exhibit/subsidiary statements
included — and are priced through the specimen table.
Crypto and CFTC/exchange forms are counted as CONTEXT only: they can
never keep a CP unit (commission: crypto is its own class; a
commodity-futures / CFTC hit is a hit, not usage).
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
BODIES_DB = HERE / "regbodies.sqlite"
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
    # V-tr era forms (priced as phrases; occurrence counts reported)
    "total return agreements": ("total", "return", "agreements"),
    "total return agreement": ("total", "return", "agreement"),
    "total return swaps": ("total", "return", "swaps"),
    "total return swap": ("total", "return", "swap"),
}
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
    r"|does not (generally )?enter into|do not hold any|not engage in any|no derivative",
)
ANCHORS = ["commod* NEAR20 designated", "commod* NEAR20 notional", "commod* NEAR20 fair value"]
PHRASE_SET = ["commodity contracts", "commodity derivatives", "commodity swaps",
              "natural gas swaps", "natural gas futures"]
RECALL_PAIR = ["derivative NEAR15 commod*", "commod* NEAR10 contract"]
COLLAR_NEAR = "zero-cost collar(s) NEAR20 commod-token"
V_VAR = ["value-at-risk NEAR25 commod*", "commod* NEAR10 var"]
V_TRANS = ["transition NEAR20 deriv/commod*", "cumulative-effect NEAR20 deriv/commod*",
           "sfas NEAR20 deriv/commod*"]
V_TR = ["total return agreements", "total return agreement",
        "total return NEAR15 instrument"]
VOCAB = V_VAR + V_TRANS + V_TR
NEW_FORMS = ["futures stance", "futures stance+contested", "specific NEAR8 instrument",
             "energy-specific NEAR8 instrument", "metals-specific NEAR8 instrument",
             "ags-specific NEAR8 instrument", "specific-list(>=2) at instrument",
             "commodity futures"]
SINGLES = ANCHORS + PHRASE_SET + RECALL_PAIR + [
    "commodity price risk", COLLAR_NEAR, "commod* NEAR20 outstanding"] + VOCAB + NEW_FORMS
COMBOS = {
    "A anchors": ANCHORS,
    "P phrases": PHRASE_SET,
    "R recall pair": RECALL_PAIR,
    "V vocab (new leaves)": VOCAB,
    "A + P": ANCHORS + PHRASE_SET,
    "A + R": ANCHORS + RECALL_PAIR,
    "A + P + R": ANCHORS + PHRASE_SET + RECALL_PAIR,
    "U pass-2 kept union": ANCHORS + PHRASE_SET + RECALL_PAIR + [COLLAR_NEAR, "commodity price risk"],
    "U + V": ANCHORS + PHRASE_SET + RECALL_PAIR + [COLLAR_NEAR, "commodity price risk"] + VOCAB,
    "U + futures stance": ANCHORS + PHRASE_SET + RECALL_PAIR + [COLLAR_NEAR, "commodity price risk", "futures stance"],
    "U + specific-list": ANCHORS + PHRASE_SET + RECALL_PAIR + [COLLAR_NEAR, "commodity price risk", "specific-list(>=2) at instrument"],
    "U + stance + list": ANCHORS + PHRASE_SET + RECALL_PAIR + [COLLAR_NEAR, "commodity price risk", "futures stance", "specific-list(>=2) at instrument"],
    "A cap R": None,
}
SPECIMENS = [
    ("0000914121-99-000302", "Dean Witter FY1998 (737000)", "ACTIVE_YE", "VaR-by-category table, pre-133 prose"),
    ("0000927356-01-000391", "Newmont FY2000 (71824)", "ACTIVE_YE", "subsidiary (PTNNT) statements + SFAS 133 transition liability"),
    ("0000950123-00-002999", "AIG/SunAmerica FY1999 (5272)", "ACTIVE_YE", "total return agreements (register classes them cr; CP grounded via AIGTG)"),
    ("0000950123-01-002952", "AIG/SunAmerica FY2000 (5272)", "ACTIVE_YE", "total return agreements, second year"),
    ("0001354488-13-003986", "Bonanza Goldfields FY2012 (1439264)", "INACTIVE", "panel cp=1 FP: mining vocab + CFTC boilerplate vs express non-use"),
    ("0000899751-12-000018", "Titan FY2011", "INACTIVE", "negation-blind non-use sentence"),
    ("0000091142-21-000025", "A.O. Smith FY2020", "INACTIVE", "standing programme, none o/s at YE"),
    ("0000023194-02-000012", "Comstock FY2001", "ACTIVE_YE", "pass-2 carried residue: tabled undesignated gas swaps/floors/collars"),
    ("0000060714-05-000014", "LSB FY2004", "ACTIVE_YE", "pass-1/2 vocabulary miss"),
    ("0001383650-12-000012", "Cheniere FY2011", "ACTIVE_YE", "gas swaps in Item 7A table only"),
    ("0000052827-14-000060", "Rayonier FY2013", "ACTIVE_YE", "de minimis 38K bbl"),
    ("0000026172-17-000007", "Cummins FY2016", "ACTIVE_YE", "zero-cost collars"),
]
ERA_ORDER = ["pre-FAS133", "FAS133", "FAS161", "offsetting", "ASU2017-12"]


def era_of(year):
    if year < 2001:
        return "pre-FAS133"
    if year <= 2008:
        return "FAS133"
    if year <= 2012:
        return "FAS161"
    if year <= 2018:
        return "offsetting"
    return "ASU2017-12"


def phrase_positions(tokens, pos, phrase):
    out = []
    n = len(phrase)
    for i in pos.get(phrase[0], ()):
        if tuple(tokens[i:i + n]) == phrase:
            out.append(i)
    return out


def qualifying(pa, pb, w):
    out = []
    for a in pa:
        j = bisect_left(pb, a - w)
        if j < len(pb) and pb[j] <= a + w:
            out.append(a)
    return out


def any_near(pa, pb, w):
    return bool(qualifying(pa, pb, w))


STANCE_TOKENS = {
    "we", "our", "us", "entered", "enters", "entering", "held", "holds",
    "holding", "bought", "sold", "purchased", "purchases", "trades",
    "trade", "position", "positions", "outstanding", "margin", "margins",
    "deposits", "gains", "losses", "hedging", "hedges", "hedge", "hedged",
}
FRAME_TOKENS = {"cftc", "clearinghouse", "clearinghouses", "disciplinary",
                "registration", "registered"}
FRAME_PHRASES = [("trading", "commission"), ("futures", "commission", "merchant"),
                 ("contract", "market"), ("exchange", "membership")]
SPECIFIC_ENERGY = {"crude", "oil", "gasoline", "diesel", "propane", "butane",
                   "ethane", "ethanol", "electricity", "coal", "kerosene",
                   "petroleum", "distillates", "lng", "lpg", "heating"}
SPECIFIC_METALS = {"gold", "silver", "copper", "aluminum", "aluminium", "steel"}
SPECIFIC_AGS = {"corn", "soybean", "soybeans", "wheat", "rubber"}
SPECIFIC_ALL = SPECIFIC_ENERGY | SPECIFIC_METALS | SPECIFIC_AGS


def futures_stance_classes(tokens, pos):
    """Classify each 'commodity futures' occurrence by the filer's stance
    (FEATURES.md accounting note): stance = filer as party to the
    instrument; frame = CFTC frame (registration / regulation / clearing
    / exchange membership). Returns {class: [positions]}."""
    fut = phrase_positions(tokens, pos, ("commodity", "futures"))
    out = {"stance": [], "frame": [], "contested": [], "unmarked": []}
    frame_pos = []
    for ph in FRAME_PHRASES:
        frame_pos += phrase_positions(tokens, pos, ph)
    for p in fut:
        lo, hi = max(0, p - 25), min(len(tokens), p + 28)
        window = tokens[lo:hi]
        stance_hit = any(t in STANCE_TOKENS for t in window)
        frame_hit = (any(t in FRAME_TOKENS for t in window)
                     or any(lo <= fp < hi for fp in frame_pos))
        if stance_hit and frame_hit:
            out["contested"].append(p)
        elif stance_hit:
            out["stance"].append(p)
        elif frame_hit:
            out["frame"].append(p)
        else:
            out["unmarked"].append(p)
    return out


def specific_list_occs(tokens, pos):
    """Specific-commodity forms: a named commodity (not the generic word)
    near an instrument noun, and the list form — >=2 distinct specifics
    within 20 tokens before an instrument noun."""
    instr = sorted(i for t in INSTRUMENT | {"contract", "contracts", "options"} for i in pos[t])
    spec_pos = {}
    for t in SPECIFIC_ALL:
        for i in pos[t]:
            spec_pos[i] = t
    for i in phrase_positions(tokens, pos, ("natural", "gas")):
        spec_pos[i] = "natural gas"
    occs = {}
    any8, en8, me8, ag8, lst = [], [], [], [], []
    for ip in instr:
        near = {spec_pos[i] for i in spec_pos if ip - 8 <= i <= ip + 2}
        if near:
            any8.append(ip)
            if near & (SPECIFIC_ENERGY | {"natural gas"}):
                en8.append(ip)
            if near & SPECIFIC_METALS:
                me8.append(ip)
            if near & SPECIFIC_AGS:
                ag8.append(ip)
        wide = {spec_pos[i] for i in spec_pos if ip - 20 <= i <= ip + 2}
        if len(wide) >= 2:
            lst.append(ip)
    if any8: occs["specific NEAR8 instrument"] = any8
    if en8: occs["energy-specific NEAR8 instrument"] = en8
    if me8: occs["metals-specific NEAR8 instrument"] = me8
    if ag8: occs["ags-specific NEAR8 instrument"] = ag8
    if lst: occs["specific-list(>=2) at instrument"] = lst
    return occs


def doc_form_occs(tokens, pos):
    occs = {}
    for name, phrase in PHRASES.items():
        p = phrase_positions(tokens, pos, phrase)
        if p:
            occs[name] = p
    commstar = sorted(pos["commodity"] + pos["commodities"])
    comm_tok = sorted(i for t in COMMODITY for i in pos[t])
    deriv_tok = sorted(i for t in ("derivative", "derivatives") for i in pos[t])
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
    collar_pos = sorted(occs.get("zero-cost collars", []) + occs.get("zero-cost collar", []))
    if collar_pos and comm_tok:
        q = qualifying(collar_pos, comm_tok, 20)
        if q:
            occs[COLLAR_NEAR] = q
    # --- V leaves ---
    var_phrase = phrase_positions(tokens, pos, ("value", "at", "risk")) + sorted(pos["value-at-risk"])
    if var_phrase and comm_tok:
        q = qualifying(sorted(var_phrase), comm_tok, 25)
        if q:
            occs["value-at-risk NEAR25 commod*"] = q
    if commstar and pos["var"]:
        q = qualifying(commstar, sorted(pos["var"]), 10)
        if q:
            occs["commod* NEAR10 var"] = q
    dc = sorted(set(deriv_tok) | set(commstar))
    trans = sorted(pos["transition"] + pos["transitions"])
    if trans and dc:
        q = qualifying(trans, dc, 20)
        if q:
            occs["transition NEAR20 deriv/commod*"] = q
    ce = phrase_positions(tokens, pos, ("cumulative", "effect"))
    if ce and dc:
        q = qualifying(ce, dc, 20)
        if q:
            occs["cumulative-effect NEAR20 deriv/commod*"] = q
    if pos["sfas"] and dc:
        q = qualifying(sorted(pos["sfas"]), dc, 20)
        if q:
            occs["sfas NEAR20 deriv/commod*"] = q
    tr_phrase = phrase_positions(tokens, pos, ("total", "return"))
    instr_pos = sorted(i for t in INSTRUMENT for i in pos[t])
    if tr_phrase and instr_pos:
        q = qualifying(tr_phrase, instr_pos, 15)
        if q:
            occs["total return NEAR15 instrument"] = q
    # --- stance + specific-list forms (pass 2 enlarged) ---
    stance = futures_stance_classes(tokens, pos)
    if stance["stance"]:
        occs["futures stance"] = stance["stance"]
    if stance["stance"] or stance["contested"]:
        occs["futures stance+contested"] = sorted(stance["stance"] + stance["contested"])
    occs.update(specific_list_occs(tokens, pos))
    occs["_stance_classes"] = stance
    return occs


def main():
    register = {}
    panel = {}
    with open(KNOWNS_CSV) as f:
        for row in csv.DictReader(f):
            if row["risk_class"] != "cp":
                continue
            state = row["state"].split(" - ")[0].strip()
            register[row["accession"]] = (state, row["cik"], int(row["fiscal_year"]))
            m = re.search(r"cp=([01])", row["panel_reading"] or "")
            if m:
                panel[row["accession"]] = int(m.group(1))

    con = sqlite3.connect(BODIES_DB)
    con.row_factory = sqlite3.Row
    cases = con.execute("SELECT accession, body_sha256 FROM cases").fetchall()
    dctx = zstandard.ZstdDecompressor()

    doc_raw, doc_filt, doc_diag = {}, {}, {}
    failures = []
    for case in cases:
        acc = case["accession"]
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (case["body_sha256"],)).fetchone()
        if blob is None:
            failures.append(acc)
            continue
        try:
            raw = dctx.decompress(blob[0], max_output_size=96 * 1024 * 1024)
        except Exception:
            failures.append(acc)
            continue
        text = html_to_text(raw)
        low = text.lower()
        tokens = TOKEN_RE.findall(low)
        pos = defaultdict(list)
        for i, t in enumerate(tokens):
            pos[t].append(i)
        occs = doc_form_occs(tokens, pos)
        stance_cls = occs.pop("_stance_classes", {"stance": [], "frame": [], "contested": [], "unmarked": []})
        raw_set, filt_set = set(), set()
        for name, plist in occs.items():
            raw_set.add(name)
            kept = False
            for a in plist[:200]:
                ctx = " ".join(tokens[max(0, a - 30):a + 6])
                if not NONUSE_RE.search(ctx):
                    kept = True
                    break
            if kept:
                filt_set.add(name)
        instr_pos = sorted(i for t in INSTRUMENT for i in pos[t])
        comm_pos = sorted(i for t in COMMODITY for i in pos[t])
        net10 = bool(instr_pos and comm_pos and any_near(instr_pos, comm_pos, 10))
        # context-only counts (never keep)
        crypto_ctx = bool(re.search(r"bitcoin|cryptocurrenc", low)) and bool(
            re.search(r"derivative|futures|swap", low))
        doc_raw[acc] = raw_set
        doc_filt[acc] = filt_set
        doc_diag[acc] = {
            "subject_mentions": sum(len(v) for t, v in pos.items() if t.startswith(("derivat", "hedg"))),
            "net10_instr_commodity": net10,
            "commodityword_alone": bool(comm_pos),
            "explicit_nonuse_doc": bool(NONUSE_RE.search(" ".join(tokens))),
            "cftc_fire": bool(pos["cftc"]) or bool(phrase_positions(tokens, pos, ("commodity", "futures", "trading", "commission"))),
            "crypto_context": crypto_ctx,
            "tr_swap_occ": len(occs.get("total return swap", [])) + len(occs.get("total return swaps", [])),
            "tr_agreement_occ": len(occs.get("total return agreement", [])) + len(occs.get("total return agreements", [])),
            "futures_occ": sum(len(v) for v in stance_cls.values()),
            "futures_stance_occ": len(stance_cls["stance"]),
            "futures_frame_occ": len(stance_cls["frame"]),
            "futures_contested_occ": len(stance_cls["contested"]),
            "futures_unmarked_occ": len(stance_cls["unmarked"]),
            "n_tokens": len(tokens),
        }

    def fires(firemap, acc, members, inter=False):
        if inter:
            return (any(m in firemap[acc] for m in ANCHORS)
                    and any(m in firemap[acc] for m in RECALL_PAIR))
        return any(m in firemap[acc] for m in members)

    def price(firemap, members, inter=False):
        """Pooled + per-era P/R against gold and against panel."""
        def cell():
            return {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
        gold = {"ALL": cell()}
        pan = {"ALL": cell()}
        for e in ERA_ORDER:
            gold[e] = cell(); pan[e] = cell()
        for acc, (state, cik, fy) in register.items():
            if acc not in firemap or state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                continue
            e = era_of(fy)
            f = fires(firemap, acc, members, inter)
            g = state in ("ACTIVE_YE", "EXITED_YE")
            for book in (gold["ALL"], gold[e]):
                if f and g: book["tp"] += 1
                elif f: book["fp"] += 1
                elif g: book["fn"] += 1
                else: book["tn"] += 1
            if acc in panel:
                p = panel[acc] == 1
                for book in (pan["ALL"], pan[e]):
                    if f and p: book["tp"] += 1
                    elif f: book["fp"] += 1
                    elif p: book["fn"] += 1
                    else: book["tn"] += 1
        def finish(book):
            for c in book.values():
                c["precision"] = round(c["tp"] / (c["tp"] + c["fp"]), 3) if c["tp"] + c["fp"] else None
                c["recall"] = round(c["tp"] / (c["tp"] + c["fn"]), 3) if c["tp"] + c["fn"] else None
            return book
        return {"gold": finish(gold), "panel": finish(pan)}

    results = {"singles": {}, "combos": {}}
    for name in SINGLES:
        results["singles"][name] = {"raw": price(doc_raw, [name]), "filtered": price(doc_filt, [name])}
    for name, members in COMBOS.items():
        inter = members is None
        results["combos"][name] = {"raw": price(doc_raw, members or [], inter),
                                   "filtered": price(doc_filt, members or [], inter)}

    # Panel (Campbell threshold cascade) vs gold, per era — the threshold family
    thr = {}
    for e in ERA_ORDER + ["ALL"]:
        c = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
        for acc, (state, cik, fy) in register.items():
            if state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE") or acc not in panel:
                continue
            if e != "ALL" and era_of(fy) != e:
                continue
            p = panel[acc] == 1
            g = state in ("ACTIVE_YE", "EXITED_YE")
            if p and g: c["tp"] += 1
            elif p: c["fp"] += 1
            elif g: c["fn"] += 1
            else: c["tn"] += 1
        c["precision"] = round(c["tp"] / (c["tp"] + c["fp"]), 3) if c["tp"] + c["fp"] else None
        c["recall"] = round(c["tp"] / (c["tp"] + c["fn"]), 3) if c["tp"] + c["fn"] else None
        # missed positives named (threshold misses)
        c["missed"] = [acc for acc, (state, cik, fy) in register.items()
                       if state in ("ACTIVE_YE", "EXITED_YE") and acc in panel and panel[acc] == 0
                       and (e == "ALL" or era_of(fy) == e)]
        c["false_positives"] = [acc for acc, (state, cik, fy) in register.items()
                                if state == "INACTIVE" and acc in panel and panel[acc] == 1
                                and (e == "ALL" or era_of(fy) == e)]
        thr[e] = c

    # Residue of the full tree (U+V, negation-filtered)
    members = COMBOS["U + V"]
    residue_missed, residue_fired = [], []
    for acc, (state, cik, fy) in register.items():
        if acc not in doc_filt or state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
            continue
        f = fires(doc_filt, acc, members)
        d = doc_diag[acc]
        if state in ("ACTIVE_YE", "EXITED_YE") and not f:
            if d["subject_mentions"] <= 10:
                fam = "threshold/sparse-prose"
            elif d["net10_instr_commodity"]:
                fam = "vocabulary (broad net fires, no kept form)"
            else:
                fam = "vocabulary (no net: out-of-vocabulary statement form)"
            residue_missed.append({"accession": acc, "cik": cik, "fy": fy, "era": era_of(fy),
                                   "state": state, "family": fam, "panel_cp": panel.get(acc),
                                   "subject_mentions": d["subject_mentions"],
                                   "net10": d["net10_instr_commodity"]})
        if state == "INACTIVE" and f:
            residue_fired.append({"accession": acc, "cik": cik, "fy": fy, "era": era_of(fy),
                                  "fired_forms": sorted(doc_filt[acc] & set(members)),
                                  "explicit_nonuse_doc": d["explicit_nonuse_doc"],
                                  "cftc_fire": d["cftc_fire"], "panel_cp": panel.get(acc)})

    specimens = {}
    for acc, label, state, note in SPECIMENS:
        if acc in doc_raw:
            specimens[acc] = {"label": label, "register_state": state, "note": note,
                              "panel_cp": panel.get(acc),
                              "raw_fired": sorted(doc_raw[acc]), "filtered_fired": sorted(doc_filt[acc]),
                              "diag": doc_diag[acc]}
        else:
            specimens[acc] = {"label": label, "register_state": state, "note": note, "absent": True}

    # ---- Stance summary: futures occurrence classes by gold state ----
    stance_summary = {"docs_with_futures": 0, "occurrences": {"stance": 0, "frame": 0, "contested": 0, "unmarked": 0},
                      "frame_only_docs": [], "stance_docs_gold": {"pos": 0, "inact": 0},
                      "frame_only_gold": {"pos": 0, "inact": 0}}
    for acc, (state, cik, fy) in register.items():
        if acc not in doc_diag or state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
            continue
        d = doc_diag[acc]
        if d["futures_occ"]:
            stance_summary["docs_with_futures"] += 1
            stance_summary["occurrences"]["stance"] += d["futures_stance_occ"]
            stance_summary["occurrences"]["frame"] += d["futures_frame_occ"]
            stance_summary["occurrences"]["contested"] += d["futures_contested_occ"]
            stance_summary["occurrences"]["unmarked"] += d["futures_unmarked_occ"]
            g = "pos" if state in ("ACTIVE_YE", "EXITED_YE") else "inact"
            if d["futures_stance_occ"]:
                stance_summary["stance_docs_gold"][g] += 1
            else:
                stance_summary["frame_only_docs"].append(acc)
                stance_summary["frame_only_gold"][g] += 1

    # ---- Pass 2 (enlarged): fitted count thresholds on the counts frame ----
    counts = {}
    with open(HERE / "counts.csv") as f:
        for row in csv.DictReader(f):
            counts[(row["cik"], row["fiscal_year"])] = (
                int(row["total_hits"]), int(row["cp_hits"]))
    counted = {}  # accession -> (total, cp, state, era)
    for acc, (state, cik, fy) in register.items():
        if state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
            continue
        key = (cik, str(fy))
        if key in counts:
            counted[acc] = (counts[key][0], counts[key][1], state, era_of(fy))

    def cell_price(flags):
        """flags: accession -> bool, over the counted subset."""
        def cell():
            return {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
        books = {"ALL": cell()}
        for e in ERA_ORDER:
            books[e] = cell()
        for acc, (tot, cph, state, era) in counted.items():
            f = flags.get(acc, False)
            g = state in ("ACTIVE_YE", "EXITED_YE")
            for book in (books["ALL"], books[era]):
                if f and g: book["tp"] += 1
                elif f: book["fp"] += 1
                elif g: book["fn"] += 1
                else: book["tn"] += 1
        for c in books.values():
            c["precision"] = round(c["tp"] / (c["tp"] + c["fp"]), 3) if c["tp"] + c["fp"] else None
            c["recall"] = round(c["tp"] / (c["tp"] + c["fn"]), 3) if c["tp"] + c["fn"] else None
        return books

    grid = []
    for T in [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60]:
        for C in [0, 1, 2, 3, 5, 10, 25, 50, 100, 250, 500, 1000, 2000]:
            flags = {a: (t >= T and c >= C) for a, (t, c, s, e) in counted.items()}
            b = cell_price(flags)["ALL"]
            if b["tp"] + b["fp"] and b["precision"] is not None:
                grid.append({"T": T, "C": C, **b})
    def frontier(g, pmin):
        cand = [r for r in g if r["precision"] is not None and r["precision"] >= pmin]
        return max(cand, key=lambda r: (r["recall"], r["precision"])) if cand else None
    fit = {
        "counted_subset_n": len(counted),
        "counted_positives": sum(1 for v in counted.values() if v[2] in ("ACTIVE_YE", "EXITED_YE")),
        "imported_20_3": [r for r in grid if r["T"] == 20 and r["C"] == 3],
        "best_at_P90": frontier(grid, 0.90),
        "best_at_P80": frontier(grid, 0.80),
        "best_at_P70": frontier(grid, 0.70),
        "best_recall": max(grid, key=lambda r: (r["recall"], r["precision"])),
        "grid": grid,
    }
    # per-era price of the pooled best-at-P80 fit and of the imported point
    def era_price(T, C):
        flags = {a: (t >= T and c >= C) for a, (t, c, s, e) in counted.items()}
        return cell_price(flags)
    fit["imported_per_era"] = era_price(20, 3)
    if fit["best_at_P80"]:
        fit["bestP80_per_era"] = era_price(fit["best_at_P80"]["T"], fit["best_at_P80"]["C"])
    # combinations with the tree, on the counted subset — priced at the
    # imported point and at the best-recall fitted point, since no
    # fitted point reaches the P.80 gate the first draft keyed on
    for label, (T, C) in {"imported_20_3": (20, 3), "bestrecall_3_0": (3, 0)}.items():
        cf = {a: (t >= T and c >= C) for a, (t, c, s, e) in counted.items()}
        u_mem = COMBOS["U pass-2 kept union"]
        apr_mem = COMBOS["A + P + R"]
        def treeflag(acc, members):
            return acc in doc_filt and fires(doc_filt, acc, members)
        fit.setdefault("combos_at_points", {})[label] = {
            "counts alone": cell_price(cf),
            "U alone (counted subset)": cell_price({a: treeflag(a, u_mem) for a in counted}),
            "U OR counts": cell_price({a: treeflag(a, u_mem) or cf[a] for a in counted}),
            "U AND counts": cell_price({a: treeflag(a, u_mem) and cf[a] for a in counted}),
            "APR OR counts": cell_price({a: treeflag(a, apr_mem) or cf[a] for a in counted}),
            "APR AND counts": cell_price({a: treeflag(a, apr_mem) and cf[a] for a in counted}),
        }
        fit.setdefault("counts_missed_at_points", {})[label] = [
            a for a in counted if counted[a][2] in ("ACTIVE_YE", "EXITED_YE") and not cf[a]]
        fit.setdefault("counts_fired_at_points", {})[label] = [
            a for a in counted if counted[a][2] == "INACTIVE" and cf[a]]
    # combinations with the tree, on the counted subset
    if fit["best_at_P80"]:
        T, C = fit["best_at_P80"]["T"], fit["best_at_P80"]["C"]
        cf = {a: (t >= T and c >= C) for a, (t, c, s, e) in counted.items()}
        u_mem = COMBOS["U pass-2 kept union"]
        apr_mem = COMBOS["A + P + R"]
        def treeflag(acc, members):
            return acc in doc_filt and fires(doc_filt, acc, members)
        fit["combos_counted_subset"] = {
            "countsfit alone": cell_price(cf),
            "U alone (counted subset)": cell_price({a: treeflag(a, u_mem) for a in counted}),
            "U OR countsfit": cell_price({a: treeflag(a, u_mem) or cf[a] for a in counted}),
            "U AND countsfit": cell_price({a: treeflag(a, u_mem) and cf[a] for a in counted}),
            "APR OR countsfit": cell_price({a: treeflag(a, apr_mem) or cf[a] for a in counted}),
            "APR AND countsfit": cell_price({a: treeflag(a, apr_mem) and cf[a] for a in counted}),
        }
        fit["countsfit_missed_positives"] = [
            {"accession": a, "cik": counted[a] and register[a][1], "fy": register[a][2],
             "total": counted[a][0], "cp": counted[a][1], "era": counted[a][3],
             "tree_U_keeps": treeflag(a, u_mem)}
            for a in counted if counted[a][2] in ("ACTIVE_YE", "EXITED_YE") and not cf[a]]
        fit["countsfit_fired_inactive"] = [
            {"accession": a, "total": counted[a][0], "cp": counted[a][1], "era": counted[a][3],
             "tree_U_keeps": treeflag(a, u_mem)}
            for a in counted if counted[a][2] == "INACTIVE" and cf[a]]

    # ---- Pass 3 compliance: era-restricted fits + conflict register ----
    def grid_for(subset):
        g = []
        for T in [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60]:
            for C in [0, 1, 2, 3, 5, 10, 25, 50, 100, 250, 500, 1000, 2000]:
                tp = fp = fn = tn = 0
                for a, (t, c, s, e) in subset.items():
                    f = t >= T and c >= C
                    gold_pos = s in ("ACTIVE_YE", "EXITED_YE")
                    if f and gold_pos: tp += 1
                    elif f: fp += 1
                    elif gold_pos: fn += 1
                    else: tn += 1
                if tp + fp:
                    g.append({"T": T, "C": C, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                              "precision": round(tp / (tp + fp), 3),
                              "recall": round(tp / (tp + fn), 3) if tp + fn else None})
        return g
    def grid_summary(g):
        if not g:
            return {"n_points": 0}
        return {"n_points": len(g),
                "max_precision": max(g, key=lambda r: r["precision"]),
                "best_at_P90": frontier(g, 0.90), "best_at_P80": frontier(g, 0.80),
                "best_at_P70": frontier(g, 0.70),
                "imported_20_3": [r for r in g if r["T"] == 20 and r["C"] == 3]}
    pre133 = {a: v for a, v in counted.items() if v[3] == "pre-FAS133"}
    fy9697 = {a: v for a, v in pre133.items() if register[a][2] <= 1997}
    fy9800 = {a: v for a, v in pre133.items() if register[a][2] >= 1998}
    era_fits = {
        "pre133_pooled": {"n": len(pre133), "grid": grid_summary(grid_for(pre133))},
        "fy1996_97": {"n": len(fy9697), "grid": grid_summary(grid_for(fy9697))},
        "fy1998_2000": {"n": len(fy9800), "grid": grid_summary(grid_for(fy9800))},
    }
    # conflict register: panel vs gold, tree (U+list, filtered) vs gold
    ulist = COMBOS["U + specific-list"]
    conflicts = []
    for acc, (state, cik, fy) in register.items():
        if state not in ("ACTIVE_YE", "EXITED_YE", "INACTIVE") or acc not in doc_filt:
            continue
        gold_pos = state in ("ACTIVE_YE", "EXITED_YE")
        tree_pos = fires(doc_filt, acc, ulist)
        panel_pos = panel.get(acc)
        kinds = []
        if panel_pos is not None and bool(panel_pos) != gold_pos:
            kinds.append("panel_vs_gold")
        if tree_pos != gold_pos:
            kinds.append("tree_vs_gold")
        if kinds:
            conflicts.append({"accession": acc, "cik": cik, "fy": fy, "era": era_of(fy),
                              "gold": state, "panel_cp": panel_pos, "tree_Ulist_keeps": tree_pos,
                              "kinds": kinds,
                              "source": "register/knowns.csv panel_reading + lane06 tree (U+list, negation-filtered)"})

    # era-scoped combinations: pre-133 tree x fitted counts points
    def era_cell(flags, subset):
        tp = fp = fn = tn = 0
        for a, (t, c, s, e) in subset.items():
            f = flags.get(a, False)
            gpos = s in ("ACTIVE_YE", "EXITED_YE")
            if f and gpos: tp += 1
            elif f: fp += 1
            elif gpos: fn += 1
            else: tn += 1
        return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
                "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                "recall": round(tp / (tp + fn), 3) if tp + fn else None}
    era_combos = {}
    for label, (T, C) in {"fit_6_0": (6, 0), "fit_30_0": (30, 0), "imported_20_3": (20, 3)}.items():
        cf = {a: (t >= T and c >= C) for a, (t, c, s, e) in pre133.items()}
        tf = {a: fires(doc_filt, a, ulist) for a in pre133}
        era_combos[label] = {
            "counts alone": era_cell(cf, pre133),
            "tree alone (counted pre133)": era_cell(tf, pre133),
            "tree OR counts": era_cell({a: tf[a] or cf[a] for a in pre133}, pre133),
            "tree AND counts": era_cell({a: tf[a] and cf[a] for a in pre133}, pre133),
        }

    out = {
        "n_docs": len(doc_raw), "failures": failures,
        "stance_summary": stance_summary,
        "counts_fit": fit,
        "era_fits": era_fits,
        "era_combos_pre133": era_combos,
        "conflicts": conflicts,
        "register_cp_accessions": len(register),
        "panel_joined": len(panel),
        "results": results,
        "panel_threshold_vs_gold": thr,
        "residue_UplusV_filtered": {"missed_positives": residue_missed, "fired_inactive": residue_fired},
        "specimens": specimens,
        "diag": doc_diag,
    }
    with open(HERE / "cp_pass8_results.json", "w") as f:
        json.dump(out, f, indent=1)

    def line(name, r):
        g = r["gold"]["ALL"]; p = r["panel"]["ALL"]
        return (f"{name:38s} goldP={g['precision']} goldR={g['recall']} "
                f"(tp{g['tp']} fp{g['fp']} fn{g['fn']}) panelP={p['precision']} panelR={p['recall']}")
    print("=== SINGLES raw (gold) ===")
    for n in SINGLES:
        print(line(n, results["singles"][n]["raw"]))
    print("=== COMBOS raw ===")
    for n in COMBOS:
        print(line(n, results["combos"][n]["raw"]))
    print("=== COMBOS negation-filtered ===")
    for n in COMBOS:
        print(line(n, results["combos"][n]["filtered"]))
    print("=== PANEL THRESHOLD vs GOLD ===")
    for e in ERA_ORDER + ["ALL"]:
        c = thr[e]
        print(f"{e:12s} P={c['precision']} R={c['recall']} tp={c['tp']} fp={c['fp']} fn={c['fn']} tn={c['tn']}")
    print("residue U+V filtered: missed positives", len(residue_missed), "fired INACTIVE", len(residue_fired))
    print("failures:", failures)
    print("=== COUNTS FIT (counted subset n=%d, positives=%d) ===" % (fit["counted_subset_n"], fit["counted_positives"]))
    print("imported (20,3):", fit["imported_20_3"])
    print("best@P.90:", fit["best_at_P90"])
    print("best@P.80:", fit["best_at_P80"])
    print("best@P.70:", fit["best_at_P70"])
    print("best recall:", fit["best_recall"])
    for k, v in fit.get("combos_counted_subset", {}).items():
        print("combo", k, v["ALL"])


if __name__ == "__main__":
    main()
