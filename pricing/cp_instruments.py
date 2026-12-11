#!/usr/bin/env python3
"""Lane 06 — CP side of the owner's instruments-suffix theory test.

Theory: "instruments" as a suffix ties to derivatives except in
commodities and equity, where false positives live. Lane 03 runs
the priced cross-class test; this lane's side is the CP
false-positive account: every "X instruments" form over the CP
register bodies, priced against gold, and the INACTIVE specimens
where an instruments form fires without a derivative position,
with their firing contexts so the shapes can be named.

Basis: the register's CP accessions with packed bodies (the
pass-1 basis, 213) — the 22 rows the register has since grown
have no packed body and are outside this account, named as such.
"""
import csv
import json
import re
import sqlite3
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import zstandard

import cp_extract_opt as opt

HERE = Path(__file__).resolve().parent
ERA = [(2000, "pre2001"), (2008, "fas133"), (2012, "fas161"), (2018, "offsetting")]


def era_of(fy):
    for cap, name in ERA:
        if fy <= cap:
            return name
    return "asu"


def work(item):
    acc, blob = item
    raw = zstandard.ZstdDecompressor().decompress(blob, max_output_size=96 * 1024 * 1024)
    text = opt.html_to_text(raw).lower()
    tokens = opt.TOKEN_RE.findall(text)
    forms = defaultdict(int)
    for i in range(1, len(tokens)):
        if tokens[i] == "instruments":
            forms[tokens[i - 1] + " instruments"] += 1
    # contexts for any instruments token near a commodity specific
    ctx = []
    toks = tokens
    for i, t in enumerate(toks):
        if t == "instruments":
            lo = max(0, i - 10)
            window = toks[lo:i + 11]
            if set(window) & opt.SPECIFIC or "commodity" in window or "derivative" in window:
                ctx.append(" ".join(toks[max(0, i - 14):i + 15]))
    return acc, dict(forms), ctx[:6]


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
    items, basis_missing = [], []
    for acc in register_full:
        row = con.execute("SELECT body_sha256 FROM cases WHERE accession = ?", (acc,)).fetchone()
        if row is None:
            basis_missing.append(acc)
            continue
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (row[0],)).fetchone()
        items.append((acc, blob[0]))
    con.close()
    register = {a: register_full[a] for a, _ in items}
    gold = {a: register[a][0] in ("ACTIVE_YE", "EXITED_YE") for a in register}
    with Pool() as pool:
        counted = pool.map(work, items)
    doc_forms = {a: f for a, f, _ in counted}
    doc_ctx = {a: c for a, _, c in counted}

    all_forms = defaultdict(int)
    for f in doc_forms.values():
        for g in f:
            all_forms[g] += 1
    priced = []
    for form, df in sorted(all_forms.items(), key=lambda kv: -kv[1]):
        if df < 3:
            continue
        tp = fp = fn = tn = 0
        per_era = defaultdict(lambda: [0, 0, 0, 0])
        for acc in register:
            hit = form in doc_forms[acc]
            e = era_of(register[acc][2])
            idx = (0 if hit and gold[acc] else 1 if hit else 2 if gold[acc] else 3)
            per_era[e][idx] += 1
            if hit and gold[acc]: tp += 1
            elif hit: fp += 1
            elif gold[acc]: fn += 1
            else: tn += 1
        priced.append({"form": form, "df": df, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                       "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                       "recall": round(tp / (tp + fn), 3) if tp + fn else None,
                       "per_era": {e: {"tp": v[0], "fp": v[1], "fn": v[2], "tn": v[3]}
                                   for e, v in sorted(per_era.items())}})
    # FP specimens for the forms that carry the theory's weight
    fp_specimens = []
    for p in priced:
        if p["fp"] == 0:
            continue
        for acc in register:
            if not gold[acc] and p["form"] in doc_forms[acc]:
                fp_specimens.append({"form": p["form"], "accession": acc,
                                     "cik": register[acc][1], "fy": register[acc][2],
                                     "era": era_of(register[acc][2]),
                                     "occurrences": doc_forms[acc][p["form"]]})
    out = {"basis_n": len(register), "basis_missing": basis_missing,
           "forms_priced": priced, "fp_specimens": fp_specimens,
           "fp_contexts": {a: doc_ctx[a] for a in register
                           if not gold[a] and doc_ctx[a]}}
    with open(HERE / "cp_instruments_results.json", "w") as f:
        json.dump(out, f, indent=1)
    print(f"basis {len(register)} docs ({len(basis_missing)} register rows without packed bodies)")
    for p in priced[:14]:
        print(f"  {p['form']:28s} df {p['df']:3d}  P {p['precision']}  R {p['recall']}  tp {p['tp']} fp {p['fp']}")
    print("fp specimens:", len(fp_specimens), "| inactive docs with instruments contexts:", len(out["fp_contexts"]))


if __name__ == "__main__":
    main()
