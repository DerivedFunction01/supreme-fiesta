#!/usr/bin/env python3
"""Gemini delta package — offline pricing on the register
basis (lane 13 commission, 2026-12-01; intake at
pricing/gemini-delta-intake.md).

Three families from efts_delta_chained_near_0_jolr.zip,
priced fresh — none of the package's figures is a
register measurement (its labels ride the discharged
(resolution_date, resolving_lane) dedupe over an
N=628 pool its own scripts do not share). Labels here:
file-order heads keyed (cik, fiscal_year, risk_class)
over the current gold register snapshot passed as
--knowns (last row in file order per key), decided
states ACTIVE_YE / INACTIVE / EXITED_YE. Bodies: the
seen-pass1 packet store (packet.txt > 500 bytes),
tokenized in the package's form (lowercase,
whitespace-collapsed, [a-z0-9]+(?:[.,][0-9]+)*).
Eras: the mining era_of split (pre2001 / fas133 /
fas161 / offsetting / asu).

FAMILY 1 — chained-NEAR leaves, priced in TWO forms
(lane 13 ruling on lane 02's EFTS-semantics verify,
2026-12-01): EFTS composes chained NEARs as
independent NEARs, so the COMPOSED form
(NEAR(A,B,w1) AND NEAR(B,C,w2), middle occurrences
independent) is what EFTS executes and is the
candidate; the SHARED-middle form (the package's
has_chain_near: one middle occurrence within w1 of
an A and w2 of a C) is the stricter offline variant,
reported alongside. Every staged leaf carries the
composed form's price. Constructions (sets and gates
verbatim from chained_near_cascade.py):
ch_deriv / ch_fv / ch_cpcr / ch_not / ch_val /
ch_not+ch_val / ch_neg / ch_asu / ch_exit, per
construction x era x class (ir / fx / cp — the
classes the package defines sets for). Gates
(f_tn, f_fwd, hp) port the cascade's forms, with
has_triple_near in the register's cured pairwise
form (mining/section_anchors.py).

FAMILY 2 — refusal seats (certify_ir_90_90.py's set),
priced as nonuse-family SCREENS over ir keys: a seat
prices the population it clears (INACTIVE + EXITED
firings) against its errors (ACTIVE_YE firings),
with the script's own guards. The fixed-to-fixed
CCIRS seat also counts its firings on fx keys as a
secondary line. The on-occasion / from-time-to-time
seat is priced FIRST and separately (its own output
section, era-split, every firing listed with its
anchor flags and the two core specimens 1275101 /
313337 flagged): it is a new claim against the
tagger's Policy-tier reading and seats nothing —
it is returned unseated for lane 13's staging
decision, never in the candidate set.

FAMILY 3 — zone beacons (phase_ngram_beacons.py's
curated test set), priced as ROUTING / burden
evidence only: per beacon x class, document-AND
counts by label (beacon present with a risk-class
phrase in the same filing), W=150 proximity counts
by label, beacon document frequency, and zone
presence per zone definition. No beacon is emitted
as a leaf candidate.

Outputs: --out-json (full priced data) and
--candidates-json (staged candidate sets for
lane 13: composed-form chain leaves meeting the
precision shape — ACTIVE support >= 3 and ACTIVE
share of firings >= 0.90 — each carrying both
forms' prices; refusal screens with their cleared /
error counts, on-occasion excluded and listed
separately as unseated; beacons: none).
"""
from __future__ import annotations

import argparse
import bisect
import csv
import json
import re
import time
from collections import defaultdict
from pathlib import Path

ERAS = ("pre2001", "fas133", "fas161", "offsetting", "asu")
CLASSES = ("ir", "fx", "cp")
SPECIMENS = {"1275101", "313337"}


def era_of(fy: int) -> str:
    if fy <= 2000:
        return "pre2001"
    if fy <= 2008:
        return "fas133"
    if fy <= 2012:
        return "fas161"
    if fy <= 2018:
        return "offsetting"
    return "asu"


def has_near(toks, a_set, b_set, w):
    # mining/section_anchors.py's form (the register's
    # standing has_near): any |i-j| <= w.
    pa = [i for i, t in enumerate(toks) if t in a_set]
    if not pa:
        return False
    pb = [i for i, t in enumerate(toks) if t in b_set]
    if not pb:
        return False
    i = j = 0
    while i < len(pa) and j < len(pb):
        if abs(pa[i] - pb[j]) <= w:
            return True
        if pa[i] < pb[j]:
            i += 1
        else:
            j += 1
    return False


def has_triple_near(toks, pfx, inst, slot, w1, w2, w3):
    # The register's cured pairwise form
    # (mining/section_anchors.py, cure 2026-11-30):
    # (pfx NEAR w1 inst) AND (inst NEAR w2 slot) AND
    # (pfx NEAR w3 slot).
    return (has_near(toks, pfx, inst, w1)
            and has_near(toks, inst, slot, w2)
            and has_near(toks, pfx, slot, w3))


def has_chain_shared(tk, set_a, set_b, set_c, w1, w2):
    # The package's has_chain_near, verbatim
    # (chained_near_cascade.py): one SHARED middle
    # occurrence within w1 of an A and w2 of a C.
    pa = [i for i, t in enumerate(tk) if t in set_a]
    if not pa:
        return False
    pb = [i for i, t in enumerate(tk) if t in set_b]
    if not pb:
        return False
    pc = [i for i, t in enumerate(tk) if t in set_c]
    if not pc:
        return False
    ia = 0
    na = len(pa)
    pb_ok = []
    for j in pb:
        while ia < na and pa[ia] < j - w1:
            ia += 1
        if ia < na and pa[ia] <= j + w1:
            pb_ok.append(j)
    if not pb_ok:
        return False
    ic = 0
    nc = len(pc)
    for j in pb_ok:
        while ic < nc and pc[ic] < j - w2:
            ic += 1
        if ic < nc and pc[ic] <= j + w2:
            return True
    return False


def has_chain_composed(tk, set_a, set_b, set_c, w1, w2):
    # The EFTS-executable form (lane 02 verify,
    # 2026-12-01): the two NEAR legs compose as
    # independent NEARs; middle occurrences need
    # not coincide.
    return (has_near(tk, set_a, set_b, w1)
            and has_near(tk, set_b, set_c, w2))


CHAIN_FORMS = {"shared": has_chain_shared,
               "composed": has_chain_composed}

# --- class sets, verbatim from chained_near_cascade.py ---
POS = {"notional", "outstanding", "principal"}
VAL = {"fair", "carrying", "valuation"}
MAT = {"expire", "expires", "expiring", "mature", "matures",
       "maturing", "maturity", "maturities", "through", "ending"}
TERM = {"terminated", "matured", "expired", "settled",
        "unwound", "closed"}
NEG = {"not", "never", "neither", "nor", "no"}
MIT = {"hedge", "hedges", "hedging", "mitigate", "mitigates",
       "mitigating", "hold", "use", "party"}
B_FV = {"hierarchy", "observable", "unobservable", "recurring"}
B_DERIV = {"ineffectiveness", "netting", "isda", "reclassified"}
B_CPCR = {"counterparty", "counterparties"}
B_ASU = {"pronouncements", "retrospective", "prospective"}

CLASS_SETS = {
    "ir": {
        "PFX": {"rate", "rates", "interest"},
        "PFX_TIGHT": {"rate", "rates"},
        "PFX_W": {"rate", "rates", "interest", "libor", "sofr",
                  "treasury"},
        "INST": {"swap", "swaps", "lock", "locks", "cap", "caps",
                 "collar", "collars", "floor", "floors",
                 "swaption", "swaptions"},
        "INST_W": {"swap", "swaps", "lock", "locks", "cap", "caps",
                   "collar", "collars", "floor", "floors",
                   "swaption", "swaptions", "contract", "contracts",
                   "agreement", "agreements"},
    },
    "fx": {
        "PFX": {"currency", "currencies", "foreign", "fx"},
        "PFX_TIGHT": {"currency", "currencies", "foreign", "fx"},
        "PFX_W": {"currency", "currencies", "foreign", "fx",
                  "euro", "yen", "pound", "canadian"},
        "INST": {"forward", "forwards", "swap", "swaps",
                 "option", "options", "future", "futures"},
        "INST_W": {"forward", "forwards", "swap", "swaps",
                   "option", "options", "future", "futures",
                   "contract", "contracts", "derivative",
                   "derivatives"},
    },
    "cp": {
        "PFX": {"commodity", "commodities", "gas", "oil", "crude",
                "fuel", "energy", "gold", "silver", "copper",
                "aluminum", "coffee", "sugar", "wheat", "corn",
                "coal", "propane", "diesel", "jet"},
        "PFX_TIGHT": {"commodity", "commodities", "gas", "oil",
                      "crude", "fuel", "energy", "gold", "silver",
                      "copper", "aluminum", "coffee", "sugar",
                      "wheat", "corn", "coal", "propane", "diesel",
                      "jet"},
        "PFX_W": {"commodity", "commodities", "gas", "oil", "crude",
                  "fuel", "energy", "gold", "silver", "copper",
                  "aluminum", "coffee", "sugar", "wheat", "corn",
                  "coal", "propane", "diesel", "jet", "electricity",
                  "petroleum", "heating", "metal", "metals",
                  "natural", "soybeans", "lumber"},
        "INST": {"swap", "swaps", "forward", "forwards", "future",
                 "futures", "option", "options", "collar", "collars"},
        "INST_W": {"swap", "swaps", "forward", "forwards", "future",
                   "futures", "option", "options", "collar",
                   "collars", "contract", "contracts", "hedge",
                   "hedges", "hedging"},
    },
}

HP_PHRASES = {
    "ir": ("interest rate swap", "rate swap", "rate-swap",
           "interest rate lock", "interest rate contract",
           "interest rate cap", "interest rate collar",
           "interest rate floor", "interest collar",
           "interest-rate protection", "interest rate protection",
           "swaption", "treasury lock", "treasury rate lock",
           "cross-currency interest rate",
           "cross currency interest rate", "cross-currency swap",
           "cross currency swap"),
    "fx": ("foreign currency forward", "foreign exchange forward",
           "forward exchange contract", "currency swap",
           "foreign currency swap", "foreign currency option",
           "foreign currency contract", "foreign exchange contract",
           "foreign exchange derivative",
           "foreign currency derivative", "currency future",
           "currency futures", "currency forward", "cross-currency",
           "cross currency"),
    "cp": ("commodity swap", "commodity future", "commodity forward",
           "commodity option", "commodity collar",
           "commodity contract", "commodity derivative",
           "commodity hedge", "commodity hedging", "gas swap",
           "oil swap", "fuel swap", "energy swap",
           "electric power swap", "power swap", "gold swap",
           "gas future", "oil future", "fuel hedge",
           "coffee future", "coffee option",
           "price risk management", "energy trading",
           "weather derivative", "weather derivatives"),
}
HP_NEAR = {
    "ir": ({"fixed", "floating", "variable", "libor", "sofr"},
           {"swap", "swaps"}, 4),
    "fx": None,  # fx hp uses PFX_W NEAR(6) INST_W (below)
    "cp": None,  # cp hp uses PFX NEAR(5) INST_W (below)
}


def hp_of(cls, tl, tk):
    if any(q in tl for q in HP_PHRASES[cls]):
        return True
    s = CLASS_SETS[cls]
    if cls == "ir":
        a, b, w = HP_NEAR["ir"]
        return has_near(tk, a, b, w)
    if cls == "fx":
        return has_near(tk, s["PFX_W"], s["INST_W"], 6)
    return has_near(tk, s["PFX"], s["INST_W"], 5)


def chains_of(cls, form, tl, tk, t, f_tn, f_fwd):
    chain = CHAIN_FORMS[form]
    s = CLASS_SETS[cls]
    PFX, INST, INST_W = s["PFX"], s["INST"], s["INST_W"]
    Y_CUR = {str(t)}
    ch_fv = int(t >= 2008 and chain(tk, PFX, INST, B_FV, 3, 40))
    ch_deriv = int(t >= 2001
                   and chain(tk, PFX, INST, B_DERIV, 3, 40))
    ch_cpcr = int(t >= 2001
                  and chain(tk, PFX, INST, B_CPCR, 3, 40))
    ch_not = int(chain(tk, PFX, INST, {"notional"}, 3, 15))
    ch_val = int(chain(tk, PFX, INST, VAL, 3, 20))
    ch_neg = int(chain(tk, NEG, MIT, PFX, 4, 10)
                 and not f_tn and not ch_deriv and not ch_fv)
    ch_asu = int(t >= 2001
                 and chain(tk, PFX, INST_W, B_ASU, 3, 40)
                 and not f_tn and not ch_deriv and not ch_fv)
    ch_exit = int(chain(tk, PFX, INST, TERM, 3, 15)
                  and has_near(tk, TERM, Y_CUR, 8)
                  and not f_fwd and not ch_fv)
    return {
        "ch_deriv": ch_deriv, "ch_fv": ch_fv, "ch_cpcr": ch_cpcr,
        "ch_not": ch_not, "ch_val": ch_val,
        "ch_not_val": int(ch_not and ch_val),
        "ch_neg": ch_neg, "ch_asu": ch_asu, "ch_exit": ch_exit,
    }


def seats_of(tl, tk, t, f_fwd, ch_not_shared):
    # certify_ir_90_90.py's seat definitions, verbatim
    # (guards ride the script's shared-form ch_not).
    s_f2f = int(("fixed-to-fixed" in tl or "fixed to fixed" in tl)
                and ("cross-currency" in tl
                     or "cross currency" in tl)
                and not has_chain_shared(
                    tk, {"rate", "interest"}, {"swap", "swaps"},
                    {"floating", "variable", "libor", "sofr"},
                    3, 25))
    s_notparty = int("not a party to any interest rate" in tl
                     and not f_fwd and not ch_not_shared)
    s_notantic = int("not currently anticipate entering into" in tl
                     and not ch_not_shared)
    s_orenter = int("or entering into interest rate" in tl
                    and not ch_not_shared and not f_fwd)
    s_optionno = int("option, but not the obligation" in tl
                     and not ch_not_shared and not f_fwd)
    s_onocc_raw = int("on occasion, enter into interest rate" in tl
                      or "from time to time, use interest rate" in tl)
    s_onocc = int(s_onocc_raw and not ch_not_shared and not f_fwd)
    s_priorrep = int("prior to the" in tl
                     and has_near(tk, {"prior"},
                                  {"repayment", "repaid"}, 10)
                     and has_near(tk, {"prior"},
                                  {"swap", "swaps"}, 20)
                     and not f_fwd)
    return {
        "f2f_ccirs": s_f2f, "not_party": s_notparty,
        "not_anticipate": s_notantic, "or_entering": s_orenter,
        "option_not_obligation": s_optionno,
        "on_occasion": s_onocc, "on_occasion_raw": s_onocc_raw,
        "prior_repayment": s_priorrep,
    }


# --- family 3: beacons (phase_ngram_beacons.py) ---
RC_PHRASES = {
    "ir": ["interest rate swap", "interest rate swaps",
           "interest rate cap", "interest rate collar",
           "interest rate derivative", "interest rate derivatives",
           "interest rate hedge", "interest rate hedges",
           "interest rate hedging", "interest rate agreement",
           "interest rate agreements", "interest rate lock",
           "treasury lock", "cross-currency interest rate"],
    "fx": ["foreign currency forward", "foreign exchange forward",
           "currency forward", "foreign currency swap",
           "foreign exchange swap", "cross-currency swap",
           "foreign currency option", "foreign exchange option",
           "foreign currency contract", "foreign exchange contract",
           "foreign currency derivative",
           "foreign exchange derivative", "foreign currency hedge",
           "foreign exchange hedge"],
    "cp": ["commodity swap", "commodity swaps", "commodity forward",
           "commodity future", "commodity option",
           "commodity derivative", "commodity contract",
           "commodity hedge", "fuel swap", "fuel hedge",
           "fuel derivative", "natural gas swap", "crude oil swap",
           "oil and gas derivative", "energy derivative",
           "metal swap", "aluminum swap", "copper swap"],
}
ZONE_DEFS = {
    "Z_ITEM8": (["financial statements and supplementary data",
                 "item 8."], 250),
    "Z_FV_NOTE": (["fair value of financial instruments",
                   "fair values of financial instruments",
                   "fair value measurements"], 450),
    "Z_DERIV_NOTE": (["derivative instruments and hedging activities",
                      "derivative financial instruments",
                      "derivatives and hedging"], 550),
    "Z_ASU_POLICY": (["accounting standards update",
                      "recently issued accounting pronouncements",
                      "new accounting pronouncements"], 350),
}
TEST_BEACONS = {
    "Z_FV_NOTE": [
        "fair value hierarchy",
        "significant other observable inputs",
        "significant unobservable inputs",
        "measured at fair value on a recurring basis",
        "fair value of financial instruments",
        "quoted prices in active markets",
    ],
    "Z_DERIV_NOTE": [
        "derivative instruments and hedging activities",
        "hedge ineffectiveness",
        "master netting arrangements",
        "credit risk related contingent features",
        "cash flow hedges",
        "designated as cash flow hedges",
        "reclassified from accumulated other comprehensive",
        "counterparty credit risk",
    ],
    "Z_ASU_POLICY": [
        "accounting standards update",
        "recently issued accounting pronouncements",
        "does not expect the adoption",
        "evaluating the impact of this",
        "material impact on its consolidated financial statements",
    ],
    "Z_ITEM8": [
        "financial statements and supplementary data",
        "report of independent registered public accounting firm",
    ],
}


def tokenize_with_offsets(tl):
    toks, starts = [], []
    for m in re.finditer(r"[a-z]+", tl):
        toks.append(m.group(0))
        starts.append(m.start())
    return toks, starts


def phrase_positions(tl, starts, phrases):
    pos = []
    for ph in phrases:
        for m in re.finditer(re.escape(ph), tl):
            pos.append(max(0, bisect.bisect_right(starts,
                                                   m.start()) - 1))
    return sorted(set(pos))


def has_phrase_near(pos_a, pos_b, w):
    if not pos_a or not pos_b:
        return False
    i = j = 0
    while i < len(pos_a) and j < len(pos_b):
        if -w <= pos_a[i] - pos_b[j] <= w:
            return True
        if pos_a[i] < pos_b[j]:
            i += 1
        else:
            j += 1
    return False


def zone_present(tl, toks, starts, toc_pos, phrases, zlen):
    p_pos = phrase_positions(tl, starts, phrases)
    for p in p_pos:
        j = bisect.bisect_left(toc_pos, p - 60)
        if j < len(toc_pos) and toc_pos[j] <= p + 60:
            continue
        return True
    return False


def blank():
    return {"act": 0, "inact": 0, "ex": 0}


def bump(cell, state):
    if state == "ACTIVE_YE":
        cell["act"] += 1
    elif state == "INACTIVE":
        cell["inact"] += 1
    else:
        cell["ex"] += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--packets", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--candidates-json", required=True)
    args = ap.parse_args()
    t0 = time.time()

    heads = {}
    for r in csv.DictReader(open(args.knowns)):
        heads[(r["cik"], int(r["fiscal_year"]),
               r["risk_class"])] = r["state"]
    decided = {k: v for k, v in heads.items()
               if v in ("ACTIVE_YE", "INACTIVE", "EXITED_YE")}
    filings = sorted({(c, f) for c, f, _ in decided})

    chains = defaultdict(lambda: defaultdict(
        lambda: defaultdict(blank)))  # form -> (name,cls) -> era
    chains_tot = defaultdict(lambda: defaultdict(blank))
    seats = defaultdict(lambda: defaultdict(blank))
    seats_tot = defaultdict(blank)
    seats_fx = defaultdict(blank)
    onocc_rows = []
    beacons = defaultdict(lambda: defaultdict(
        lambda: {"and": blank(), "w150": blank()}))
    beacon_docs = defaultdict(int)
    zone_counts = defaultdict(int)
    pop = defaultdict(blank)
    n_docs = 0

    packets = Path(args.packets)
    for cik, fy in filings:
        p = packets / f"{cik}_{fy}" / "packet.txt"
        if not (p.exists() and p.stat().st_size > 500):
            continue
        labels = {cls: decided.get((cik, fy, cls))
                  for cls in ("ir", "fx", "cp", "cr", "eq")}
        if all(v is None for v in labels.values()):
            continue
        n_docs += 1
        raw = p.read_text(errors="replace").lower()
        tl = re.sub(r"\s+", " ", raw)
        tk = re.findall(r"[a-z0-9]+(?:[.,][0-9]+)*", tl)
        era = era_of(fy)
        Y_FUT = {str(y) for y in range(fy + 1, fy + 16)}

        per_cls = {}
        for cls in CLASSES:
            st = labels[cls]
            if st is None:
                continue
            bump(pop[(cls, era)], st)
            s = CLASS_SETS[cls]
            hp = hp_of(cls, tl, tk)
            f_tn = int(hp and has_triple_near(
                tk, s["PFX_TIGHT"], s["INST_W"], {"notional"},
                4, 10, 12))
            f_fwd = int(hp and has_triple_near(
                tk, s["PFX_W"], s["INST_W"], Y_FUT, 5, 20, 24)
                and has_near(tk, MAT, Y_FUT, 10))
            res = {}
            for form in ("shared", "composed"):
                res[form] = chains_of(cls, form, tl, tk, fy,
                                      f_tn, f_fwd)
                for name, v in res[form].items():
                    if v:
                        bump(chains[form][(name, cls)][era], st)
                        bump(chains_tot[form][(name, cls)], st)
            per_cls[cls] = (res, f_tn, f_fwd, hp)

        # family 2: seats on ir keys (+ f2f count on fx keys)
        if labels["ir"] is not None and "ir" in per_cls:
            res, f_tn, f_fwd, hp = per_cls["ir"]
            st = labels["ir"]
            sv = seats_of(tl, tk, fy, f_fwd,
                          res["shared"]["ch_not"])
            for name, v in sv.items():
                if v:
                    bump(seats[name][era], st)
                    bump(seats_tot[name], st)
            if sv["on_occasion_raw"]:
                onocc_rows.append({
                    "cik": cik, "fy": fy, "era": era,
                    "label": st, "seat_fires": bool(sv["on_occasion"]),
                    "ch_not_shared": bool(res["shared"]["ch_not"]),
                    "ch_not_composed": bool(res["composed"]["ch_not"]),
                    "f_fwd": bool(f_fwd), "f_tn": bool(f_tn),
                    "hp": bool(hp),
                    "specimen": cik in SPECIMENS,
                })
            if labels["fx"] is not None and sv["f2f_ccirs"]:
                bump(seats_fx["f2f_ccirs_on_fx"], labels["fx"])

        # family 3: beacons (routing evidence only)
        toks_a, starts = tokenize_with_offsets(tl)
        toc_pos = [i for i, t in enumerate(toks_a) if t == "contents"]
        for zname, (phrases, zlen) in ZONE_DEFS.items():
            if zone_present(tl, toks_a, starts, toc_pos,
                            phrases, zlen):
                zone_counts[zname] += 1
        rc_pos = {cls: phrase_positions(tl, starts, RC_PHRASES[cls])
                  for cls in CLASSES}
        for zname, phrases in TEST_BEACONS.items():
            for bph in phrases:
                if bph not in tl:
                    continue
                beacon_docs[bph] += 1
                bp = phrase_positions(tl, starts, [bph])
                for cls in CLASSES:
                    st = labels[cls]
                    if st is None or not rc_pos[cls]:
                        continue
                    bump(beacons[bph][cls]["and"], st)
                    if has_phrase_near(bp, rc_pos[cls], 150):
                        bump(beacons[bph][cls]["w150"], st)

    def cell_out(cell):
        tot = cell["act"] + cell["inact"] + cell["ex"]
        return {**cell, "precision_act": (
            round(cell["act"] / tot, 4) if tot else None)}

    out = {
        "population": {
            "decided_filings_register": len(filings),
            "packet_covered_filings": n_docs,
            "keys_by_class_era": {
                f"{cls}|{era}": cell_out(pop[(cls, era)])
                for cls in CLASSES for era in ERAS
                if pop[(cls, era)] != blank()},
        },
        "chains": {
            form: {
                f"{name}|{cls}": {
                    "total": cell_out(chains_tot[form][(name, cls)]),
                    "eras": {era: cell_out(
                        chains[form][(name, cls)][era])
                        for era in ERAS},
                }
                for (name, cls) in sorted(chains_tot[form])
            } for form in ("shared", "composed")
        },
        "seats": {
            name: {"total": cell_out(seats_tot[name]),
                   "eras": {era: cell_out(seats[name][era])
                            for era in ERAS}}
            for name in sorted(seats_tot)
        },
        "seats_fx_secondary": {k: cell_out(v)
                               for k, v in seats_fx.items()},
        "on_occasion_rows": onocc_rows,
        "beacons": {
            bph: {"docs": beacon_docs[bph],
                  "classes": {cls: beacons[bph][cls]
                              for cls in CLASSES}}
            for bph in sorted(beacon_docs)
        },
        "zone_presence": dict(zone_counts),
        "wall_s": round(time.time() - t0, 1),
    }
    json.dump(out, open(args.out_json, "w"), indent=1)

    cands = {"chain_leaves_composed": [], "refusal_screens": [],
             "on_occasion_unseated": None, "beacons": []}
    for (name, cls) in sorted(chains_tot["composed"]):
        tot = chains_tot["composed"][(name, cls)]
        n = tot["act"] + tot["inact"] + tot["ex"]
        if tot["act"] >= 3 and n and tot["act"] / n >= 0.90:
            cands["chain_leaves_composed"].append({
                "construction": name, "class": cls,
                "composed": cell_out(tot),
                "shared": cell_out(chains_tot["shared"][(name, cls)]),
            })
    for name in sorted(seats_tot):
        if name in ("on_occasion", "on_occasion_raw"):
            continue
        tot = seats_tot[name]
        cands["refusal_screens"].append({
            "seat": name,
            "cleared_inact_ex": tot["inact"] + tot["ex"],
            "errors_act": tot["act"],
            "total": cell_out(tot),
        })
    oo = seats_tot.get("on_occasion", blank())
    cands["on_occasion_unseated"] = {
        "seat": "on_occasion", "total": cell_out(oo),
        "raw_total": cell_out(seats_tot.get("on_occasion_raw",
                                            blank())),
        "rows": onocc_rows,
    }
    json.dump(cands, open(args.candidates_json, "w"), indent=1)
    print(f"docs {n_docs} chains composed staged "
          f"{len(cands['chain_leaves_composed'])} "
          f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
