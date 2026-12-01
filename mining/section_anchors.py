#!/usr/bin/env python3
"""Section anchors (Gemini package commission, item 3):
the 14 structural 10-K anchorings of the package's
structural_anchors_test.py, chained to instrument
forms and priced per era x class over the held gold
bodies (both fixture stores).

The anchor definitions port the package's forms
verbatim (section-phrase presence + the anchor's NEAR
leg + the class prefix NEAR(5) instrument leg; a01
Item 7A uses the package's triple-NEAR and is carried
as the baseline comparator — the commissioned family
is the 14 anchorings a01-a14 with a01 as baseline).
PFX/INST sets port verbatim for ir and fx (the
package's own); for cp/cr/eq the package carries no
sets (its CLASS_CFG module is not in the package), so
the sets derive from the battery in the same shape —
class prefix tokens and instrument tokens from the
sliding-window anchor derivation — and the derivation
is named here and on the report's face.

Each anchor prices as a feature: bodies firing, split
ACTIVE_YE / INACTIVE per era x class (EXITED outside
both rates). The a14 combined-filing disambiguation
anchor prices on its face, including its negative
result where it prices badly. Anchors are a feature
family — combination material for lane 13's pricing,
never verdicts alone.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from collections import defaultdict

import kmeans_extract as km

POS = {"notional", "outstanding", "principal"}
VAL = {"fair", "carrying", "valuation"}

SETS = {
    "ir": ({"rate", "rates"},
           {"swap", "swaps", "lock", "locks", "contract",
            "contracts", "cap", "caps", "collar", "collars",
            "floor", "floors", "swaption", "swaptions"}),
    "fx": ({"currency", "currencies", "foreign", "fx"},
           {"forward", "forwards", "swap", "swaps",
            "option", "options", "contract", "contracts",
            "future", "futures", "derivative",
            "derivatives"}),
    # derived in the package's shape (see header);
    # bare "power" excluded per the package's own token
    # hygiene (voting/buying power bleed) — cure
    # 2026-11-30
    "cp": ({"commodity", "commodities", "energy", "oil",
            "gas"},
           {"swap", "swaps", "forward", "forwards",
            "option", "options", "contract", "contracts",
            "future", "futures", "derivative",
            "derivatives", "collar", "collars"}),
    "cr": ({"credit", "credits"},
           {"swap", "swaps", "contract", "contracts",
            "derivative", "derivatives", "guarantee",
            "guarantees"}),
    "eq": ({"equity", "stock", "share", "shares"},
           {"option", "options", "warrant", "warrants",
            "contract", "contracts", "forward", "forwards",
            "derivative", "derivatives", "swap", "swaps"}),
}


def has_near(toks, a_set, b_set, w):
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
    # the package's form (audit_anchor_bleed.py): the
    # 3-way pairwise conjunction — (pfx NEAR w1 inst)
    # AND (inst NEAR w2 slot) AND (pfx NEAR w3 slot).
    # The same-inst span form is the package's separate
    # has_span_coloc and is not this function (cure
    # 2026-11-30).
    return (has_near(toks, pfx, inst, w1)
            and has_near(toks, inst, slot, w2)
            and has_near(toks, pfx, slot, w3))


def anchors(tl, tk, PFX, INST):
    out = {}
    out["a01_item7a"] = (
        ("quantitative and qualitative" in tl
         or "item 7a" in tl)
        and has_triple_near(tk, PFX, INST, POS | VAL,
                            5, 18, 22))
    out["a02_debt_note"] = (
        any(q in tl for q in (
            "long-term debt", "credit facility",
            "credit facilities", "senior notes",
            "revolving credit", "notes payable"))
        and has_near(tk, {"debt", "facility", "facilities",
                          "notes", "borrowings", "loans"},
                     INST, 20)
        and has_near(tk, PFX, INST, 5))
    out["a03_ar_ap_interco"] = (
        any(q in tl for q in (
            "accounts receivable", "accounts payable",
            "intercompany", "firm commitments",
            "forecasted"))
        and has_near(tk, {"receivable", "receivables",
                          "payable", "payables",
                          "intercompany", "commitments",
                          "forecasted", "backlog"}, INST, 25)
        and has_near(tk, PFX, INST, 5))
    out["a04_bs_line"] = (
        any(q in tl for q in (
            "other current assets", "other assets",
            "accrued liabilities", "other liabilities",
            "other noncurrent", "prepaid expenses",
            "derivative assets", "derivative liabilities"))
        and has_near(tk, {"assets", "liabilities",
                          "accrued", "prepaid"}, INST, 20)
        and has_near(tk, PFX, INST, 5))
    out["a05_cashflow"] = (
        any(q in tl for q in (
            "operating activities", "financing activities",
            "cash flows from",
            "statements of cash flows"))
        and has_near(tk, {"settlement", "settlements",
                          "proceeds", "payments", "cash"},
                     INST, 15)
        and has_near(tk, PFX, INST, 5))
    out["a06_oci_equity"] = (
        any(q in tl for q in (
            "accumulated other comprehensive",
            "stockholders equity", "shareholders equity",
            "reclassification"))
        and has_near(tk, {"comprehensive", "aoci", "oci",
                          "reclassified",
                          "reclassification", "equity"},
                     INST, 22)
        and has_near(tk, PFX, INST, 5))
    out["a07_income_stmt"] = (
        any(q in tl for q in (
            "interest expense", "other income",
            "cost of sales", "cost of goods"))
        and has_near(tk, {"expense", "income", "earnings",
                          "gain", "gains", "loss", "losses"},
                     INST, 15)
        and has_near(tk, PFX, INST, 5))
    out["a08_fv_meas"] = (
        any(q in tl for q in (
            "fair value measurements",
            "fair value hierarchy", "observable inputs",
            "discounted cash flow", "level 2", "level 3",
            "quoted market prices"))
        and has_near(tk, {"fair", "quoted", "observable",
                          "discounted", "valuation", "level"},
                     INST, 20)
        and has_near(tk, PFX, INST, 5))
    out["a09_off_bs_credit"] = (
        any(q in tl for q in (
            "off-balance-sheet", "off-balance sheet",
            "concentrations of credit risk",
            "financial instruments with off"))
        and has_near(tk, {"credit", "notional", "contract",
                          "principal", "balance"}, INST, 20)
        and has_near(tk, PFX, INST, 5))
    out["a10_collateral"] = (
        any(q in tl for q in (
            "commitments and contingencies", "collateral",
            "margin", "credit-risk-related", "posting"))
        and has_near(tk, {"collateral", "margin",
                          "guarantees", "contingencies",
                          "posting"}, INST, 22)
        and has_near(tk, PFX, INST, 5))
    out["a11_counterparty"] = (
        any(q in tl for q in (
            "counterparties", "counterparty",
            "major financial institutions", "creditworthy",
            "isda", "master netting"))
        and has_near(tk, {"counterparties", "counterparty",
                          "institutions", "creditworthy",
                          "isda", "netting"}, INST, 22)
        and has_near(tk, PFX, INST, 5))
    out["a12_inventory_proc"] = (
        any(q in tl for q in (
            "inventory", "inventories", "raw materials",
            "forecasted sales", "forecasted purchases",
            "anticipated transactions"))
        and has_near(tk, {"inventory", "inventories",
                          "purchases", "sales",
                          "anticipated", "forecasted"},
                     INST, 22)
        and has_near(tk, PFX, INST, 5))
    out["a13_liquidity"] = (
        any(q in tl for q in (
            "liquidity and capital resources",
            "capital structure", "debt service",
            "variable-rate debt", "floating-rate debt",
            "fixed-rate debt"))
        and has_near(tk, {"variable", "floating", "fixed",
                          "borrowing", "borrowings", "debt"},
                     INST, 15)
        and has_near(tk, PFX, INST, 5))
    out["a14_combined_parent"] = (
        any(q in tl for q in (
            "combined form 10-k", "registrants",
            "separate registrants",
            "wholly-owned subsidiary", "parent company"))
        and has_near(tk, {"subsidiary", "subsidiaries",
                          "parent", "affiliate",
                          "affiliates"}, INST, 15))
    return out


def load_units(knowns_path, db_path, cls):
    gold = {}
    for r in csv.DictReader(open(knowns_path)):
        if r["risk_class"] == cls:
            gold[r["accession"]] = (r["state"],
                                    int(r["fiscal_year"]))
    units = []
    cache = {}
    for acc, (state, fy) in gold.items():
        if state not in ("ACTIVE_YE", "INACTIVE"):
            continue
        text = km.body_text(db_path, acc, cache)
        if text is None:
            continue
        units.append({"accession": acc, "state": state,
                      "era": km.era_of(fy),
                      "tl": " ".join(text.lower().split()),
                      "toks": km.tokenize(text)})
    return units


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()
    t0 = time.time()

    out = {"instrument": "section anchors pass 1",
           "classes": {}}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        PFX, INST = SETS[cls]
        units = []
        for db in (args.db_pre, args.db_post):
            units += load_units(args.knowns, db, cls)
        stats = defaultdict(lambda: [0, 0])
        pop = defaultdict(lambda: [0, 0])
        for u in units:
            pop[u["era"]][0 if u["state"] == "ACTIVE_YE"
                          else 1] += 1
            for name, fired in anchors(
                    u["tl"], u["toks"], PFX, INST).items():
                if fired:
                    stats[(u["era"], name)][
                        0 if u["state"] == "ACTIVE_YE"
                        else 1] += 1
        eras = {}
        for era in ("pre2001", "fas133", "fas161",
                    "offsetting", "asu"):
            rows = {}
            for name in sorted({n for (_, n) in stats}):
                a, i = stats.get((era, name), (0, 0))
                if a or i:
                    rows[name] = {
                        "active": a, "inactive": i,
                        "precision": round(a / (a + i), 4)
                        if a + i else 0.0}
            eras[era] = {
                "population": {"active": pop[era][0],
                               "inactive": pop[era][1]},
                "anchors": rows}
        out["classes"][cls] = {"units": len(units),
                               "eras": eras}
        print(f"{cls}: units {len(units)}")
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
