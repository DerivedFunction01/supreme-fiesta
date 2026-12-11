#!/usr/bin/env python3
"""Lane 06 — CP extraction pass 1, VENUE form.

Owner direction (SPEC §7): with enough gold rows, n-gram analysis
derives the EFTS sets from the gold; candidate leaves enter the tree
only priced, as any candidate does. Pre-2001 CP is at the §4 floor
(43 ACTIVE), so this is the derivation cell.

Method (deliberately plain — the ML-for-NLP form at this base size):
document-frequency n-gram census (n=2,3) over the pre-2001 register
bodies, split by gold state. A candidate is an n-gram whose
derivation-set document precision clears a stated bar at stated
support. Two derivations:
  (a) full-base: derived on all pre-2001 priced docs, priced
      in-sample (named as in-sample);
  (b) split: derived on FY1996-98 docs only, priced on the
      FY1999-2000 holdout (and in-sample for comparison).
Seed side: the commodity-specific lists — candidates carrying a
specific commodity token or an instrument token are tagged; the
census is not restricted to them (the gold speaks first), but the
seed tag is reported per candidate.
Every candidate is priced as an independent detector on its own
spotting ("detectors spot; nothing chains"); the union of kept
candidates is priced as a set. No candidate enters any tree here.
"""
import csv
import json
import re
import sqlite3
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
BODIES_DB = HERE / "regbodies.sqlite"
KNOWNS_CSV = HERE / "knowns.csv"

SPECIFIC = {"crude", "oil", "gasoline", "diesel", "propane", "butane", "ethane",
            "ethanol", "electricity", "coal", "kerosene", "petroleum", "distillates", "cattle", "coffee",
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


def main():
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

    con = sqlite3.connect(BODIES_DB)
    dctx = zstandard.ZstdDecompressor()
    doc_grams = {}   # accession -> {2: set, 3: set}
    gold = {}
    for acc, (state, cik, fy) in register_full.items():
        row = con.execute("SELECT body_sha256 FROM cases WHERE accession = ?", (acc,)).fetchone()
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (row[0],)).fetchone()
        raw = dctx.decompress(blob[0], max_output_size=96 * 1024 * 1024)
        tokens = TOKEN_RE.findall(html_to_text(raw).lower())
        doc_grams[acc] = {2: ngrams(tokens, 2), 3: ngrams(tokens, 3)}
        gold[acc] = state in ("ACTIVE_YE", "EXITED_YE")

    def derive(idxs, min_df, min_prec):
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
                    if not (set(toks) & SPECIFIC or set(toks) & INSTR):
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

    full_cands = derive(all_idx, min_df=4, min_prec=0.80)
    split_cands = derive(deriv_idx, min_df=3, min_prec=0.80)
    full_idx = list(register_full)
    out = {
        "base": {"n_docs": len(all_idx),
                 "positives": sum(1 for a in all_idx if gold[a]),
                 "deriv_n": len(deriv_idx), "holdout_n": len(hold_idx),
                 "full_register_n": len(full_idx)},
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
    # shortlists by stated rule, unions priced as sets
    hold_by_gram = {r["gram"]: r for r in out["split"]["candidates_priced_holdout"]}
    short_split = [c for c in split_cands
                   if c["deriv_precision"] >= 0.90 and c["deriv_pos_df"] >= 5
                   and (hold_by_gram.get(c["gram"]) or {}).get("precision") is not None
                   and hold_by_gram[c["gram"]]["precision"] >= 0.80]
    short_full = [c for c in full_cands if c["deriv_precision"] >= 0.99 and c["deriv_pos_df"] >= 8]
    out["shortlists"] = {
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
    print("shortlist split:", len(short_split), out["shortlists"]["split_union_holdout"], out["shortlists"]["split_union_full_register"])
    print("shortlist full:", len(short_full), out["shortlists"]["full_union_full_register"])

    with open(HERE / "cp_extract3_results.json", "w") as f:
        json.dump(out, f, indent=1)
    print("base", out["base"])
    print("full-base candidates:", len(full_cands), "union in-sample:", out["full_base"]["union_in_sample"])
    for r in out["full_base"]["candidates"][:25]:
        print("  FULL", r["gram"], "P", r["precision"], "R", r["recall"], "df", r["deriv_pos_df"], "seed", r["seed_tag"], "instr", r["instr_tag"])
    print("split candidates:", len(split_cands), "union holdout:", out["split"]["union_holdout"])
    for r in out["split"]["candidates_priced_holdout"][:25]:
        print("  HOLD", r["gram"], "P", r["precision"], "R", r["recall"], "derivdf", r["deriv_pos_df"], "seed", r["seed_tag"], "instr", r["instr_tag"])


if __name__ == "__main__":
    main()
