#!/usr/bin/env python3
"""Lane 09 boil pass 2: per-class stem frames, combination pricing,
own-surface candidate pricing, exhibit-index window class, the NPNS
occurrence re-form, and the staged stage-accounting.

Builds on pass 1's machinery (same stores, same register join, same
boil.* form set imported from boil_pass1.py). All body work is over
register filings only (the 219 adjudicated filings), both stores.
Window = +-350 chars around a stem hit, as pass 1.

Per class c: frame = windows around class-stem hits; a window is pure
for c if a boil form fires in it and no position anchor (variant A0)
fires; share_c = pure / all class windows; the strip test per class
row is share_c >= t AND zero anchored windows in the class frame.
Combination pricing varies the anchor (A0 pass-1 set; A1 + designation
/ AOCI language; A2 + maturity language) x threshold.
"""
import csv, json, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from boil_pass1 import FORMS, NEARS, html_to_text, era_of  # noqa: E402

CLASSES = ["ir", "fx", "cp", "cr", "eq"]
CLASS_STEMS = {
    "ir": re.compile(r"\b(?:interest rates?|rate swaps?|libor|sofr|eurodollar|treasury locks?|interest rate (?:swaps?|caps?|floors?|collars?|contracts?))\b", re.I),
    "fx": re.compile(r"\b(?:foreign currency|foreign exchange|currency (?:contracts?|forwards?|options?|swaps?)|exchange rates?|currency exchange)\b", re.I),
    "cp": re.compile(r"\b(?:commodit\w+|futures?|natural gas|crude oil|crude|heating oil|gasoline|propane|electricity|gold|silver|copper|aluminum|corn|wheat|soybeans?)\b", re.I),
    "cr": re.compile(r"\b(?:credit default|credit swaps?|credit protection|reference entit\w+|credit deriv\w*|total return swaps?)\b", re.I),
    "eq": re.compile(r"\b(?:equity (?:contracts?|forwards?|swaps?|options?|deriv\w*)|stock index|index options?|warrants?)\b", re.I),
}
STEM_RE = re.compile(r"\b(?:deriv\w*|hedg\w*|swaps?)\b", re.I)
ANCHORS = {
    "A0": re.compile(r"outstanding|notional|fair values? of|aggregate|carr(?:y|ied|ying) (?:amount|value)|balance sheet|\$\s?\d", re.I),
    "A1": re.compile(r"outstanding|notional|fair values? of|aggregate|carr(?:y|ied|ying) (?:amount|value)|balance sheet|\$\s?\d|designated|hedge accounting|accumulated other comprehensive", re.I),
    "A2": re.compile(r"outstanding|notional|fair values? of|aggregate|carr(?:y|ied|ying) (?:amount|value)|balance sheet|\$\s?\d|designated|hedge accounting|accumulated other comprehensive|maturit\w+|expir\w+|terminat\w+", re.I),
}
EXHIBIT_RE = re.compile(r"exhibit\s+(?:index|\d)|item\s+15\.|index to exhibits|exhibits and financial statement schedules|list of exhibits", re.I)
NPNS_RE = re.compile(r"normal purchases and normal sales|\bNPNS\b|own[-\s]use|physical(?:ly)?\s+(?:delivery|settlement)|normal\s+purchase", re.I)
FWD_RE = re.compile(r"\bforwards?\b", re.I)

CANDIDATES = {
    "cand_regulatory_assets": re.compile(r"regulatory assets", re.I),
    "cand_reference_to_exhibit": re.compile(r"reference to exhibit", re.I),
    "cand_component_equity": re.compile(r"component of stockholders' equity", re.I),
    "cand_cashflow_hedges_are": re.compile(r"cash flow hedges are", re.I),
    "cand_pslra": re.compile(r"private securities litigation|litigation reform act|securities litigation reform", re.I),
    "cand_incorp_reference": re.compile(r"incorporated herein|herein by reference|filed as exhibit", re.I),
    "cand_fiscal_year_ended": re.compile(r"fiscal year ended", re.I),
    "cand_asc480": re.compile(r"\bASC\s*(?:Topic\s*)?480\b", re.I),
    "cand_fas150": re.compile(r"\b(?:SFAS|FAS)\s*(?:No\.?\s*)?150\b|Statement of Financial Accounting Standards\s*(?:No\.?\s*)?150\b", re.I),
    "cand_ifrs9": re.compile(r"\bIFRS\s*9\b", re.I),
    "cand_ias39_32": re.compile(r"\bIAS\s*(?:39|32)\b", re.I),
    "cand_bsm": re.compile(r"\bBSM\b", re.I),
    "cand_option_pricing_phrase": re.compile(r"option[-\s]pricing model", re.I),
}
FORM_RES = [rx for _, rx in FORMS.values()]

def boil_hit(win):
    if any(rx.search(win) for rx in FORM_RES):
        return True
    return any(ra.search(win) and rb.search(win) for _, _, ra, rb, _ in NEARS)

def load_register():
    filings = {}
    with open(HERE / "knowns.csv") as fh:
        for r in csv.DictReader(fh):
            acc = r["accession"]
            st = r["state"]
            state = ("ACTIVE_YE" if st.startswith("ACTIVE_YE") else
                     "INACTIVE" if st.startswith("INACTIVE") else
                     "EXITED_YE" if st.startswith("EXITED_YE") else "UNRESOLVED")
            f = filings.setdefault(acc, {"cik": int(r["cik"]), "fy": int(r["fiscal_year"]),
                                         "classes": {}, "any_active": False})
            f["classes"][r["risk_class"]] = state
            if state == "ACTIVE_YE":
                f["any_active"] = True
    return filings

def frame_stats(text, stem_rx, cap=200):
    """Per anchor variant: (windows, pure, anchored) + exhibit counts."""
    hits = [(m.start(), m.end()) for m in stem_rx.finditer(text)][:cap]
    res = {a: [0, 0, 0] for a in ANCHORS}  # windows, pure, anchored
    exh = [0, 0]  # exhibit windows, exhibit pure (A0)
    for s, e in hits:
        win = text[max(0, s - 350): e + 350]
        bh = boil_hit(win)
        is_exh = bool(EXHIBIT_RE.search(win))
        for a, arx in ANCHORS.items():
            anch = bool(arx.search(win))
            res[a][0] += 1
            if anch:
                res[a][2] += 1
            elif bh:
                res[a][1] += 1
        if is_exh:
            exh[0] += 1
            if bh and not ANCHORS["A0"].search(win):
                exh[1] += 1
    return res, exh, len(hits)

def main():
    register = load_register()
    labels = {}
    spans = []
    for fn in ("labels_a.json", "labels_b.json"):
        for row in json.loads((HERE / fn).read_text()):
            labels[row["span_key"]] = row["gold_label"]
    spans = json.loads((HERE / "spans.json").read_text())
    out = {"filings": [], "candidates": {}, "npns": {}, "span_candidates": {}}
    cand = {k: {"docs": 0, "occ": 0, "reg_active_docs": 0, "reg_nonactive_docs": 0,
                "win_pure": 0, "win_mixed": 0} for k in CANDIDATES}
    npns_body = Counter()
    dctx = zstandard.ZstdDecompressor()
    for dbname in ("fixture.sqlite", "pre2001.sqlite"):
        db = HERE / dbname
        if not db.exists():
            continue
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        cases = con.execute("SELECT accession, form, filing_date, report_date, body_sha256 FROM cases").fetchall()
        for case in cases:
            acc = case["accession"]
            reg = register.get(acc)
            if reg is None:
                continue
            blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                               (case["body_sha256"],)).fetchone()
            if not blob:
                continue
            text = html_to_text(dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024))
            rec = {"accession": acc, "cik": reg["cik"], "fy": reg["fy"],
                   "era": "pre2001" if reg["fy"] < 2001 else "post2001",
                   "classes": reg["classes"], "frames": {}}
            gres, gexh, gn = frame_stats(text, STEM_RE)
            rec["frames"]["generic"] = {"res": gres, "exhibit": gexh, "stems": gn}
            for c in CLASSES:
                res, exh, n = frame_stats(text, CLASS_STEMS[c])
                rec["frames"][c] = {"res": res, "exhibit": exh, "stems": n}
            out["filings"].append(rec)
            for k, rx in CANDIDATES.items():
                hits = [(m.start(), m.end()) for m in rx.finditer(text)]
                if not hits:
                    continue
                cd = cand[k]
                cd["docs"] += 1
                cd["occ"] += len(hits)
                cd["reg_active_docs" if reg["any_active"] else "reg_nonactive_docs"] += 1
                for s, e in hits[:50]:
                    win = text[max(0, s - 350): e + 350]
                    if ANCHORS["A0"].search(win):
                        cd["win_mixed"] += 1
                    else:
                        cd["win_pure"] += 1
            # NPNS: window form (+-200) vs occurrence form (+-60)
            for m in FWD_RE.finditer(text):
                s, e = m.start(), m.end()
                npns_body["fwd_occ"] += 1
                if NPNS_RE.search(text[max(0, s - 200): e + 200]):
                    npns_body["win_stripped"] += 1
                if NPNS_RE.search(text[max(0, s - 60): e + 60]):
                    npns_body["occ_stripped"] += 1
        con.close()
    out["candidates"] = cand
    out["npns"]["body"] = dict(npns_body)
    # NPNS on spans + candidate span gold
    npns_span = Counter()
    span_cand = {k: Counter() for k in CANDIDATES}
    for sp in spans:
        gold = labels.get(sp["span_key"])
        if gold is None:
            continue
        text = sp["excerpt"]
        for k, rx in CANDIDATES.items():
            if rx.search(text):
                span_cand[k][gold] += 1
        fwd = [(m.start(), m.end()) for m in FWD_RE.finditer(text)]
        if fwd:
            win_all = all(NPNS_RE.search(text[max(0, s - 200): e + 200]) for s, e in fwd)
            occ_all = all(NPNS_RE.search(text[max(0, s - 60): e + 60]) for s, e in fwd)
            npns_span[f"spans_with_fwd"] += 1
            if win_all:
                npns_span[f"win_strip_{gold}"] += 1
            if occ_all:
                npns_span[f"occ_strip_{gold}"] += 1
    out["npns"]["spans"] = dict(npns_span)
    out["span_candidates"] = {k: dict(v) for k, v in span_cand.items()}
    # ---- strip pricing: per class x anchor x threshold ----
    pricing = {}
    for anchor in ANCHORS:
        for t in (0.8, 0.9, 1.0):
            cells = {}
            for c in CLASSES + ["generic"]:
                cost = value = cost_pre = value_pre = cost_post = value_post = 0
                for rec in out["filings"]:
                    fr = rec["frames"][c]
                    wins, pure, anch = fr["res"][anchor]
                    if not wins:
                        continue
                    share = pure / wins
                    if share >= t and anch == 0:
                        st = rec["classes"].get(c) if c != "generic" else ("ACTIVE_YE" if rec["classes"] and any(v == "ACTIVE_YE" for v in rec["classes"].values()) else "INACTIVE")
                        if st == "ACTIVE_YE":
                            cost += 1
                            if rec["era"] == "pre2001": cost_pre += 1
                            else: cost_post += 1
                        elif st == "INACTIVE":
                            value += 1
                            if rec["era"] == "pre2001": value_pre += 1
                            else: value_post += 1
                cells[c] = {"cost": cost, "value": value, "cost_pre": cost_pre,
                            "value_pre": value_pre, "cost_post": cost_post, "value_post": value_post}
            pricing[f"{anchor}|{t}"] = cells
    out["pricing"] = pricing
    # 49648 detail
    out["specimen_49648"] = [r for r in out["filings"] if r["cik"] == 49648]
    # exhibit account (generic frame, A0)
    exh_tot = [0, 0, 0, 0]  # windows, pure, exhibit windows, exhibit pure
    for rec in out["filings"]:
        fr = rec["frames"]["generic"]
        exh_tot[0] += fr["res"]["A0"][0]
        exh_tot[1] += fr["res"]["A0"][1]
        exh_tot[2] += fr["exhibit"][0]
        exh_tot[3] += fr["exhibit"][1]
    out["exhibit_account"] = {"windows": exh_tot[0], "pure": exh_tot[1],
                              "exhibit_windows": exh_tot[2], "exhibit_pure": exh_tot[3]}
    (HERE / "boil-pass2-data.json").write_text(json.dumps(out, indent=1))
    print("WROTE boil-pass2-data.json filings:", len(out["filings"]))
    for k in ("A0|0.9", "A1|0.9", "A2|0.9"):
        print(k, {c: (v["cost"], v["value"]) for c, v in pricing[k].items()})
    print("exhibit:", out["exhibit_account"])
    print("npns body:", out["npns"]["body"], "spans:", out["npns"]["spans"])

if __name__ == "__main__":
    sys.exit(main())
