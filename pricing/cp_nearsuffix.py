#!/usr/bin/env python3
"""Lane 06 — context NEAR suffix matrix, priced (CP side).

Question (owner, via the theory test): does a commodity-side
context word near a generic suffix form make the form CP
evidence? Matrix on the 213-accession register basis:
  context side: (a) the commodity specifics (the 16-list token
    set), (b) commodity-related context words — prices, price,
    inventory, inventories, supply, supplies, production,
    purchases, demand, consumption, volumes, costs;
  suffix side: instruments, contracts, swaps.
Each cell priced at NEAR8 and NEAR20, pooled and per era,
against the bare suffix form alone — the delta is what the
context requirement buys, per suffix.
"""
import csv
import json
import sqlite3
from multiprocessing import Pool
from pathlib import Path

import zstandard

import cp_extract_opt as opt

HERE = Path(__file__).resolve().parent
ERA = [(2000, "pre2001"), (2008, "fas133"), (2012, "fas161"), (2018, "offsetting")]
RELATED = {"price", "prices", "inventory", "inventories", "supply", "supplies",
           "production", "purchases", "purchase", "demand", "consumption",
           "volumes", "costs"}
SUFFIXES = ("instruments", "contracts", "swaps")


def era_of(fy):
    for cap, name in ERA:
        if fy <= cap:
            return name
    return "asu"


def work(item):
    acc, blob = item
    raw = zstandard.ZstdDecompressor().decompress(blob, max_output_size=96 * 1024 * 1024)
    tokens = opt.TOKEN_RE.findall(opt.html_to_text(raw).lower())
    spec_pos = [i for i, t in enumerate(tokens) if t in opt.SPECIFIC]
    rel_pos = [i for i, t in enumerate(tokens) if t in RELATED]
    out = {}
    for suf in SUFFIXES:
        spos = [i for i, t in enumerate(tokens) if t == suf]
        out[suf + "_bare"] = bool(spos)
        for side, positions in (("spec", spec_pos), ("rel", rel_pos)):
            for w, key in ((8, "near8"), (20, "near20")):
                out[f"{suf}_{side}_{key}"] = any(
                    abs(j - i) <= w for i in spos for j in positions)
    return acc, out


def main():
    register_full = {}
    with open(opt.KNOWNS_CSV) as f:
        for row in csv.DictReader(f):
            if row["risk_class"] != "cp":
                continue
            state = row["state"].split(" - ")[0].strip()
            if state in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                register_full[row["accession"]] = (state, row["cik"], int(row["fiscal_year"]))
    con = sqlite3.connect(opt.BODIES_DB)
    items = []
    for acc in register_full:
        row = con.execute("SELECT body_sha256 FROM cases WHERE accession = ?", (acc,)).fetchone()
        if row is None:
            continue
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (row[0],)).fetchone()
        items.append((acc, blob[0]))
    con.close()
    register = {a: register_full[a] for a, _ in items}
    gold = {a: register[a][0] in ("ACTIVE_YE", "EXITED_YE") for a in register}
    with Pool() as pool:
        counted = dict(pool.map(work, items))

    def price(key, idxs):
        tp = fp = fn = tn = 0
        for acc in idxs:
            hit = counted[acc][key]
            if hit and gold[acc]: tp += 1
            elif hit: fp += 1
            elif gold[acc]: fn += 1
            else: tn += 1
        return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
                "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                "recall": round(tp / (tp + fn), 3) if tp + fn else None}

    all_idx = list(register)
    keys = [k for k in counted[all_idx[0]]]
    out = {"basis_n": len(register), "cells": {}}
    for key in sorted(keys):
        out["cells"][key] = {
            "pooled": price(key, all_idx),
            "per_era": {e: price(key, [a for a in all_idx if era_of(register[a][2]) == e])
                        for e in ("pre2001", "fas133", "fas161", "offsetting", "asu")}}
        p = out["cells"][key]["pooled"]
        print(f"{key:28s} P {p['precision']}  R {p['recall']}  tp {p['tp']} fp {p['fp']} fn {p['fn']}")
    with open(HERE / "cp_nearsuffix_results.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
