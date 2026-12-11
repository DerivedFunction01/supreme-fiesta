#!/usr/bin/env python3
"""Lane 06 — options on specific commodities, priced per (specific x era).

Owner direction: the CP specifics extend to options on specific
commodities — agriculture and metals named — in the standing
draw shape: the specific term in the NEAR combination with
hedging/derivative language. Forms priced per specific:
  opt8        specific NEAR8 option/options
  opt8_combo  opt8 AND a hedging/derivative anchor (hedge,
              derivative, swap, futures, forward) within 20 of
              the specific — the draw shape proper
Mechanism vocabulary (strike, exotic, barrier, knock-in/out,
lookback, asian) is priced only as a context member of the
combination (opt8_combo AND mechanism within 20), never as a
spotter: its standalone price is printed once to show why.
Basis: the 213 register CP accessions with packed bodies.
"""
import csv
import json
import sqlite3
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import zstandard

import cp_extract_opt as opt

HERE = Path(__file__).resolve().parent
ERA = [(2000, "pre2001"), (2008, "fas133"), (2012, "fas161"), (2018, "offsetting")]
AG = {"corn", "wheat", "soybean", "soybeans", "cattle", "coffee"}
METALS = {"gold", "silver", "copper", "aluminum", "aluminium"}
ANCHOR = {"hedge", "hedges", "hedging", "derivative", "derivatives",
          "swap", "swaps", "futures", "forward", "forwards"}
MECH = {"strike", "exotic", "barrier", "knock-in", "knock-out", "lookback",
        "asian", "european-style", "american-style"}


def era_of(fy):
    for cap, name in ERA:
        if fy <= cap:
            return name
    return "asu"


def work(item):
    acc, blob = item
    raw = zstandard.ZstdDecompressor().decompress(blob, max_output_size=96 * 1024 * 1024)
    tokens = opt.TOKEN_RE.findall(opt.html_to_text(raw).lower())
    opt_pos = [i for i, t in enumerate(tokens) if t in ("option", "options")]
    anch_pos = [i for i, t in enumerate(tokens) if t in ANCHOR]
    mech_pos = [i for i, t in enumerate(tokens) if t in MECH]
    out = {}
    for spec in AG | METALS:
        spos = [i for i, t in enumerate(tokens) if t == spec]
        o8 = any(abs(j - i) <= 8 for i in spos for j in opt_pos)
        combo = o8 and any(abs(j - i) <= 20 for i in spos for j in anch_pos)
        out[spec + "_opt8"] = o8
        out[spec + "_combo"] = combo
        out[spec + "_combo_mech"] = combo and any(
            abs(j - i) <= 20 for i in spos for j in mech_pos)
    out["_mech_bare"] = bool(mech_pos)
    out["_mech_near_spec"] = any(abs(j - i) <= 20 for i, t in enumerate(tokens)
                                 if t in opt.SPECIFIC for j in mech_pos)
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
    all_idx = list(register)

    def price(pred, idxs):
        tp = fp = fn = tn = 0
        for acc in idxs:
            hit = pred(acc)
            if hit and gold[acc]: tp += 1
            elif hit: fp += 1
            elif gold[acc]: fn += 1
            else: tn += 1
        return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
                "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                "recall": round(tp / (tp + fn), 3) if tp + fn else None}

    out = {"basis_n": len(register), "per_specific": {}, "group": {}}
    for spec in sorted(AG | METALS):
        for form in ("opt8", "combo", "combo_mech"):
            key = f"{spec}_{form}"
            out["per_specific"][key] = {
                "pooled": price(lambda a, k=key: counted[a][k], all_idx),
                "per_era": {e: price(lambda a, k=key: counted[a][k],
                                     [x for x in all_idx if era_of(register[x][2]) == e])
                            for e in ("pre2001", "fas133", "fas161", "offsetting", "asu")},
                "fp_accessions": [a for a in all_idx if counted[a][key] and not gold[a]]}
    for name, specs in (("ag", AG), ("metals", METALS), ("ag_metals", AG | METALS)):
        for form in ("opt8", "combo", "combo_mech"):
            pred = lambda a, s=specs, f=form: any(counted[a][f"{x}_{f}"] for x in s)
            out["group"][f"{name}_{form}"] = {
                "pooled": price(pred, all_idx),
                "per_era": {e: price(pred, [x for x in all_idx if era_of(register[x][2]) == e])
                            for e in ("pre2001", "fas133", "fas161", "offsetting", "asu")}}
    out["mechanism_standalone"] = {
        "mech_bare": price(lambda a: counted[a]["_mech_bare"], all_idx),
        "mech_near_specific": price(lambda a: counted[a]["_mech_near_spec"], all_idx)}
    for name in ("ag", "metals", "ag_metals"):
        for form in ("opt8", "combo", "combo_mech"):
            p = out["group"][f"{name}_{form}"]["pooled"]
            print(f"{name:9s} {form:10s} P {p['precision']}  R {p['recall']}  tp {p['tp']} fp {p['fp']} fn {p['fn']}")
    for k, v in out["mechanism_standalone"].items():
        print(f"mechanism {k}: P {v['precision']} R {v['recall']} tp {v['tp']} fp {v['fp']}")
    with open(HERE / "cp_options_results.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
