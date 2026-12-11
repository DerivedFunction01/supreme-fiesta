#!/usr/bin/env python3
"""Lane 06 — extraction A/B at small scale (owner optimization direction,
test-at-small-scale form). One small priced basis — the extraction
pass-1 derivation years (FY1996-98, 41 docs) — priced two ways side
by side on the same venue:
  path A: the current counting path as pass 1 ran it (serial
          decompress + tokenize + census per stage);
  path B: the hoisted path (basis counted once, parallel over
          workers; stages read the shared counting).
Same derivation (split parameters of record: anchored, df>=3,
derivation precision >=.80) and same pricing (holdout FY1999-2000).
Report: per-path wall time and whether candidates + prices are
identical. Small first; nothing scales up on an unproven pair.
"""
import csv
import json
import sqlite3
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import zstandard

import cp_extract_opt as opt

HERE = Path(__file__).resolve().parent


def load_basis():
    register, register_full = {}, {}
    with open(opt.KNOWNS_CSV) as f:
        for row in csv.DictReader(f):
            if row["risk_class"] != "cp":
                continue
            state = row["state"].split(" - ")[0].strip()
            if state in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                register_full[row["accession"]] = (state, row["cik"], int(row["fiscal_year"]))
                if int(row["fiscal_year"]) < 2001:
                    register[row["accession"]] = (state, row["cik"], int(row["fiscal_year"]))
    con = sqlite3.connect(opt.BODIES_DB)
    items, keep = [], set()
    for acc in register_full:
        row = con.execute("SELECT body_sha256 FROM cases WHERE accession = ?", (acc,)).fetchone()
        if row is None:
            continue
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (row[0],)).fetchone()
        items.append((acc, blob[0]))
        keep.add(acc)
    con.close()
    register = {a: v for a, v in register.items() if a in keep}
    return register, items


def derive(doc_grams, gold, idxs, min_df=3, min_prec=0.80):
    df_pos, df_inact = defaultdict(int), defaultdict(int)
    for acc in idxs:
        for n in (2, 3):
            for g in doc_grams[acc][n]:
                (df_pos if gold[acc] else df_inact)[g] += 1
    cands = []
    for g, dp in df_pos.items():
        if dp >= min_df:
            prec = dp / (dp + df_inact.get(g, 0))
            if prec >= min_prec:
                toks = g.split()
                if not (set(toks) & opt.SPECIFIC or set(toks) & opt.INSTR):
                    continue
                cands.append({"gram": g, "n": len(toks), "deriv_pos_df": dp,
                              "deriv_inact_df": df_inact.get(g, 0),
                              "deriv_precision": round(prec, 3),
                              "seed_tag": bool(set(toks) & opt.SPECIFIC),
                              "instr_tag": bool(set(toks) & opt.INSTR)})
    return sorted(cands, key=lambda c: (-c["deriv_precision"], -c["deriv_pos_df"]))


def price(doc_grams, gold, cands, idxs):
    rows = []
    for c in cands:
        g, n = c["gram"], c["n"]
        tp = fp = fn = tn = 0
        for acc in idxs:
            f = g in doc_grams[acc][n]
            if f and gold[acc]: tp += 1
            elif f: fp += 1
            elif gold[acc]: fn += 1
            else: tn += 1
        rows.append({**c, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                     "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                     "recall": round(tp / (tp + fn), 3) if tp + fn else None})
    return rows


def main():
    register, items = load_basis()
    gold = {a: register[a][0] in ("ACTIVE_YE", "EXITED_YE") for a in register}
    deriv_idx = [a for a in register if register[a][2] <= 1998]
    hold_idx = [a for a in register if register[a][2] >= 1999]
    blob_by_acc = dict(items)
    need = deriv_idx + hold_idx

    # path A: serial, per-stage derivation as pass 1 ran it
    t0 = time.time()
    grams_a = {}
    for acc in need:
        a, g = opt.work_one((acc, blob_by_acc[acc]))
        grams_a[a] = g
    cands_a = derive(grams_a, gold, deriv_idx)
    priced_a = price(grams_a, gold, cands_a, hold_idx)
    wall_a = time.time() - t0

    # path B: hoisted basis, parallel workers, shared counting
    t0 = time.time()
    with Pool() as pool:
        counted = pool.map(opt.work_one, [(acc, blob_by_acc[acc]) for acc in need])
    grams_b = dict(counted)
    cands_b = derive(grams_b, gold, deriv_idx)
    priced_b = price(grams_b, gold, cands_b, hold_idx)
    wall_b = time.time() - t0

    identical = priced_a == priced_b
    print(f"basis: derivation FY1996-98 ({len(deriv_idx)} docs), holdout FY1999-2000 ({len(hold_idx)} docs)")
    print(f"path A (serial per-stage): {wall_a:.2f}s — {len(priced_a)} candidates priced on holdout")
    print(f"path B (hoisted parallel): {wall_b:.2f}s — {len(priced_b)} candidates priced on holdout")
    print("identical candidates + prices:", identical)
    out = {"basis": {"deriv_n": len(deriv_idx), "holdout_n": len(hold_idx)},
           "wall_a_s": round(wall_a, 2), "wall_b_s": round(wall_b, 2),
           "n_candidates": len(priced_a), "identical": identical,
           "priced_holdout": priced_a}
    with open(HERE / "cp_extract_ab_results.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
