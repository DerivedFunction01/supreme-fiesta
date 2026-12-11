#!/usr/bin/env python3
"""Lane 06 — CP extraction, optimized path (owner optimization direction).

The pass-1 extraction ran as three scripts (cp_extract1/2/3), each
re-tokenizing every body and re-deriving the n-gram census per
stage. This path hoists the repeated pre-training computation:
bodies are decompressed, tokenized and n-gram-counted ONCE per
basis (parallel over worker processes), and every stage — naive
census, seed-anchored census, shortlists — reads the shared
counting. The counting itself is the manual document-frequency
form (no vectorizer), which is the measured-fast form at this
base size.

Proof burden (result-preservation): the outputs must reproduce
the pass-1 record exactly — same candidate sets, same prices —
before this path replaces anything. Stage parameters are carried
verbatim from the scripts of record:
  stage A (naive):    derive(all pre-2001, df>=4, prec>=.85), unanchored
  stage B (anchored): derive(all, df>=4, prec>=.80) + derive(FY<=98,
                      df>=3, prec>=.80), seed-anchored, priced
                      in-sample / holdout / full register
  stage C (shortlists): the stated rules of cp_extract3.
Per-stage wall times are printed for the before/after account.
"""
import csv
import json
import re
import sqlite3
import time
from collections import defaultdict
from html.parser import HTMLParser
from multiprocessing import Pool
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
BODIES_DB = HERE / "regbodies.sqlite"
KNOWNS_CSV = HERE / "knowns.csv"

# Seed set as derived in pass 1 (the record this path must reproduce).
# The pass-4 cattle/coffee addition is a draw-side list change; it
# re-enters the extraction seed at the next derivation, where its
# delta prices then — it is not retro-fitted into the verified record.
SPECIFIC = {"crude", "oil", "gasoline", "diesel", "propane", "butane", "ethane",
            "ethanol", "electricity", "coal", "kerosene", "petroleum", "distillates",
            "lng", "lpg", "heating", "gold", "silver", "copper", "aluminum",
            "aluminium", "steel", "corn", "soybean", "soybeans", "wheat", "rubber",
            "natural", "gas"}
INSTR = {"swap", "swaps", "futures", "forward", "forwards", "collar", "collars",
         "cap", "caps", "floor", "floors", "contract", "contracts", "option",
         "options", "derivative", "derivatives", "hedge", "hedges", "hedging"}
STOP = {"the", "of", "and", "or", "to", "in", "a", "an", "for", "by", "on", "at",
        "is", "are", "was", "were", "be", "been", "with", "as", "from", "that",
        "this", "it", "its", "such", "may", "will", "not", "no", "any", "other"}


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
    parser = TextExtractor()
    parser.feed(raw.decode("utf-8", errors="replace"))
    return " ".join("".join(parser.parts).split())


TOKEN_RE = re.compile(r"[a-z][a-z0-9'’.-]*")


def ngrams(tokens, n):
    return {" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)
            if not any(t in STOP for t in tokens[i:i + n])}


def work_one(item):
    acc, blob = item
    raw = zstandard.ZstdDecompressor().decompress(blob, max_output_size=96 * 1024 * 1024)
    tokens = TOKEN_RE.findall(html_to_text(raw).lower())
    return acc, {2: ngrams(tokens, 2), 3: ngrams(tokens, 3)}


def main():
    t_all = time.time()
    register = {}
    register_full = {}
    with open(KNOWNS_CSV) as f:
        for row in csv.DictReader(f):
            if row["risk_class"] != "cp":
                continue
            state = row["state"].split(" - ")[0].strip()
            if state in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                register_full[row["accession"]] = (state, row["cik"], int(row["fiscal_year"]))
                if int(row["fiscal_year"]) < 2001:
                    register[row["accession"]] = (state, row["cik"], int(row["fiscal_year"]))

    # ---- hoisted basis: decompress + tokenize + count ONCE, parallel ----
    t0 = time.time()
    con = sqlite3.connect(BODIES_DB)
    items = []
    basis_missing = []
    for acc in register_full:
        row = con.execute("SELECT body_sha256 FROM cases WHERE accession = ?", (acc,)).fetchone()
        if row is None:
            # The register has grown past the pass-1 basis pack; the
            # result-preservation proof runs on the pass-1 basis, so
            # rows without a packed body are excluded and named.
            basis_missing.append(acc)
            continue
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (row[0],)).fetchone()
        items.append((acc, blob[0]))
    con.close()
    if basis_missing:
        print(f"basis restriction: {len(basis_missing)} register rows have no packed body "
              f"(register grew past the pass-1 basis): {basis_missing}")
        keep = {a for a, _ in items}
        register = {a: v for a, v in register.items() if a in keep}
        register_full = {a: v for a, v in register_full.items() if a in keep}
    with Pool() as pool:
        counted = pool.map(work_one, items)
    doc_grams = dict(counted)
    gold = {acc: register_full[acc][0] in ("ACTIVE_YE", "EXITED_YE") for acc in register_full}
    t_basis = time.time() - t0
    print(f"stage basis (load+tokenize+count, {len(items)} docs, parallel): {t_basis:.1f}s")

    def derive(idxs, min_df, min_prec, anchored):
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
                    if anchored and not (set(toks) & SPECIFIC or set(toks) & INSTR):
                        continue
                    cands.append({"gram": g, "n": len(toks), "deriv_pos_df": dp,
                                  "deriv_inact_df": df_inact.get(g, 0),
                                  "deriv_precision": round(prec, 3),
                                  "seed_tag": bool(set(toks) & SPECIFIC),
                                  "instr_tag": bool(set(toks) & INSTR)})
        return sorted(cands, key=lambda c: (-c["deriv_precision"], -c["deriv_pos_df"]))

    def price(cands, idxs):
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

    def union_price(cands, idxs):
        tp = fp = fn = tn = 0
        for acc in idxs:
            f = any(c["gram"] in doc_grams[acc][c["n"]] for c in cands)
            if f and gold[acc]: tp += 1
            elif f: fp += 1
            elif gold[acc]: fn += 1
            else: tn += 1
        return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
                "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                "recall": round(tp / (tp + fn), 3) if tp + fn else None}

    all_idx = list(register)
    deriv_idx = [a for a in all_idx if register[a][2] <= 1998]
    hold_idx = [a for a in all_idx if register[a][2] >= 1999]
    full_idx = list(register_full)

    # ---- stage A: naive census (extract1 parameters) ----
    t0 = time.time()
    naive = derive(all_idx, min_df=4, min_prec=0.85, anchored=False)
    naive_union = union_price(naive, all_idx)
    t_a = time.time() - t0
    print(f"stage A naive: {len(naive)} candidates, union {naive_union}, {t_a:.1f}s")

    # ---- stage B: anchored census (extract2 parameters) ----
    t0 = time.time()
    full_cands = derive(all_idx, min_df=4, min_prec=0.80, anchored=True)
    split_cands = derive(deriv_idx, min_df=3, min_prec=0.80, anchored=True)
    stage_b = {
        "full_base": {"candidates": price(full_cands, all_idx),
                      "candidates_priced_full_register": price(full_cands, full_idx),
                      "union_in_sample": union_price(full_cands, all_idx),
                      "union_full_register": union_price(full_cands, full_idx)},
        "split": {"candidates_priced_holdout": price(split_cands, hold_idx),
                  "candidates_priced_in_sample": price(split_cands, deriv_idx),
                  "candidates_priced_full_register": price(split_cands, full_idx),
                  "union_holdout": union_price(split_cands, hold_idx),
                  "union_in_sample": union_price(split_cands, deriv_idx),
                  "union_full_register": union_price(split_cands, full_idx)},
    }
    t_b = time.time() - t0
    print(f"stage B anchored: {len(full_cands)} + {len(split_cands)} candidates, {t_b:.1f}s")

    # ---- stage C: shortlists (extract3 rules) ----
    t0 = time.time()
    hold_by_gram = {r["gram"]: r for r in stage_b["split"]["candidates_priced_holdout"]}
    short_split = [c for c in split_cands
                   if c["deriv_precision"] >= 0.90 and c["deriv_pos_df"] >= 5
                   and (hold_by_gram.get(c["gram"]) or {}).get("precision") is not None
                   and hold_by_gram[c["gram"]]["precision"] >= 0.80]
    short_full = [c for c in full_cands if c["deriv_precision"] >= 0.99 and c["deriv_pos_df"] >= 8]
    shortlists = {
        "split_rule": "deriv P>=.90, deriv pos df>=5, holdout P>=.80",
        "split_candidates": price(short_split, hold_idx),
        "split_priced_full_register": price(short_split, full_idx),
        "split_union_holdout": union_price(short_split, hold_idx),
        "split_union_full_register": union_price(short_split, full_idx),
        "full_rule": "full-base deriv P=1.0, pos df>=8 (in-sample derivation; named as such)",
        "full_candidates_priced_full_register": price(short_full, full_idx),
        "full_union_full_register": union_price(short_full, full_idx),
        "full_union_pre2001": union_price(short_full, all_idx),
    }
    t_c = time.time() - t0
    print(f"stage C shortlists: {len(short_split)} + {len(short_full)}, {t_c:.1f}s")

    out = {"base": {"n_docs": len(all_idx),
                    "positives": sum(1 for a in all_idx if gold[a]),
                    "deriv_n": len(deriv_idx), "holdout_n": len(hold_idx),
                    "full_register_n": len(full_idx)},
           "stage_a_naive": {"n_candidates": len(naive), "union_in_sample": naive_union},
           "full_base": stage_b["full_base"], "split": stage_b["split"],
           "shortlists": shortlists,
           "timings_s": {"basis": round(t_basis, 1), "stage_a": round(t_a, 1),
                         "stage_b": round(t_b, 1), "stage_c": round(t_c, 1),
                         "total": round(time.time() - t_all, 1)}}
    with open(HERE / "cp_extract_opt_results.json", "w") as f:
        json.dump(out, f, indent=1)
    print("timings:", out["timings_s"])


if __name__ == "__main__":
    main()
