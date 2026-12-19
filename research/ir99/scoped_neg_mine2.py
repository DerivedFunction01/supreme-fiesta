#!/usr/bin/env python3
"""Scoped-neg structural mining over EQ/CP/FX (v300-v302
lag line; the fork's _V300_EQ_STRUCT_NEG / _V301_CP_STRUCT_NEG
form re-derived on our frame).

Per class: candidate positives are the class's counts
phrases with DEV FN support >= 3 (FN against the class's
standing claim face: the counts-screen class-user face,
fn_enrich's construction). For each candidate, scoped neg
tokens are mined from the candidate's own FP docs: a token
is a neg candidate when it co-occurs in a phrase-carrying
unit of many FP docs and no TP doc's phrase-carrying unit.
The composed rule is unit-scoped: a doc claims when at
least mh of its phrase-carrying units carry no neg token
(mh in {1, 2}); neg tuples of size 1 and 2 are priced.
Priced as NEW claims against the class claim face,
DEV/OOS mandatory, adoption only at the bar (.9) on both
faces. No global veto enters anywhere.

Usage: scoped_neg_mine.py --postings GLOB
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"
TOKRE = re.compile(r"[a-z0-9]+")
STOP = {"the", "of", "and", "to", "in", "a", "an", "for", "on", "or",
        "by", "with", "as", "at", "from", "is", "are", "was", "were",
        "be", "been", "it", "its", "this", "that", "these", "those"}


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--postings", required=True)
    ap.add_argument("--reuse-store", action="store_true")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    def beside(name, fallback):
        p = os.path.join(here, name)
        return p if os.path.exists(p) else fallback

    ff = json.load(open(beside("fn_features.json", f"{R}/fn_features.json")))
    drawn = set(ff["drawn"])
    golds = {c: json.load(open(beside(f"gold_{c}.json", f"{R}/gold_{c}.json")))
             for c in ("eq", "cp", "fx")}
    counts = json.load(open(beside("counts-merged-full-frame-20261215.json",
                                   f"{R}/counts-merged-full-frame-20261215.json")))["docs"]
    dec = json.load(open(beside("counts-merged-full-decisions-20261215.json",
                                f"{R}/counts-merged-full-decisions-20261215.json")))
    doc_dec = dec.get("decisions") or {}
    cin = json.load(open(beside("counts-input-20261214.json",
                                f"{R}/counts-input-20261214.json")))
    phrase_class = {e["phrase"]: e["class"] for e in cin["class_phrases"]}
    # surface variants per canonical phrase (counts frame keys)
    variants = defaultdict(set)
    for doc, phrases in counts.items():
        for ph in phrases:
            variants[ph.split("|")[-1]].add(doc)

    def claimed(cls):
        out = set()
        for d in drawn:
            dd = doc_dec.get(d)
            if dd and dd.get("classes", {}).get(cls, {}).get("class_user_full"):
                out.add(d)
        return out

    def faces(new, gold_active):
        out = {}
        for part in ("DEV", "OOS", "ALL"):
            s = new if part == "ALL" else {d for d in new if split(d) == part}
            ga = gold_active if part == "ALL" else {d for d in gold_active if split(d) == part}
            tp = len(s & ga); fp = len(s - ga)
            out[part] = {"tp": tp, "fp": fp,
                         "P": round(tp / (tp + fp), 4) if tp + fp else None}
        return out

    # candidate doc union first (light artifacts only), so
    # the unit hold below is bounded to candidate docs --
    # the unbounded hold OOM-killed the desk VM twice
    cand_docs_all = set()
    cand_pre = {}
    for cls0 in ("eq", "cp", "fx"):
        gold0 = golds[cls0]
        ga0 = {d for d in drawn if gold0.get(d) == "ACTIVE_YE"}
        cl0 = claimed(cls0)
        fn_dev0 = {d for d in (ga0 - cl0) if split(d) == "DEV"}
        lst = []
        for ph0, c0 in phrase_class.items():
            if c0 != cls0:
                continue
            docs0 = set()
            for v, ds in variants.items():
                if v == ph0 or v.startswith(ph0 + " ") or v.endswith(" " + ph0):
                    docs0 |= ds
            docs0 &= drawn
            if len(docs0 & fn_dev0) >= 3 and len(docs0 - ga0) >= 3:
                lst.append((ph0, docs0))
                cand_docs_all |= docs0
        cand_pre[cls0] = lst
    print("candidate docs union:", len(cand_docs_all), flush=True)
    # free the heavy frames before the postings pass --
    # the counts frame + decisions graphs beside duckdb
    # are what OOM-killed the v2 run on this VM
    claimed_sets = {c: claimed(c) for c in ("eq", "cp", "fx")}
    import gc
    del counts, dec, doc_dec, variants
    gc.collect()

    # phrase-carrying units go to a disk-backed store
    # (sqlite in the staging dir): one streaming pass,
    # flat memory, exact hold -- the in-RAM hold
    # OOM-killed this VM three times at 1,054 candidate
    # docs
    import sqlite3
    store_path = os.path.join(here, "sn-units.sqlite")
    if os.path.exists(store_path) and not args.reuse_store:
        os.remove(store_path)
    db = sqlite3.connect(store_path)
    db.execute("CREATE TABLE IF NOT EXISTS units (phrase TEXT, doc TEXT, toks TEXT)")
    cand_toks = {}
    for lst in cand_pre.values():
        for ph0, _ in lst:
            cand_toks[ph0] = tuple(TOKRE.findall(ph0.lower()))
    seen_units = set()
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    n_units = 0
    for p in ([] if args.reuse_store else sorted(globmod.glob(args.postings))):
        cur = con.execute(
            f"""SELECT doc_id, chunk_index, sentence_index, unit_start_tok,
                unit_end_tok, unit_text FROM read_parquet('{p}')
                WHERE unit_text IS NOT NULL""")
        while True:
            rows = cur.fetchmany(4000)
            if not rows:
                break
            batch = []
            for d, ci, si, us, ue, t in rows:
                if d not in cand_docs_all:
                    continue
                ukey = (d, ci, si, us, ue)
                if ukey in seen_units:
                    continue
                seen_units.add(ukey)
                toks = TOKRE.findall(t.lower())
                for ph0, ct in cand_toks.items():
                    n = len(ct)
                    if any(tuple(toks[i:i + n]) == ct
                           for i in range(len(toks) - n + 1)):
                        batch.append((ph0, d, " ".join(toks)))
            if batch:
                db.executemany("INSERT INTO units VALUES (?, ?, ?)", batch)
                n_units += len(batch)
        db.commit()
        print("streamed", p.rsplit("/", 1)[-1], "| units held:", n_units,
              flush=True)

    def carrying_units(ph, d):
        rows = db.execute(
            "SELECT toks FROM units WHERE phrase = ? AND doc = ?",
            (ph, d)).fetchall()
        return [t.split() for (t,) in rows]

    out = {"basis": "scoped-neg structural mining: candidates = class "
                    "counts phrases with DEV FN support >= 3; negs mined "
                    "per candidate from its FP docs' phrase-carrying "
                    "units; unit-scoped negation; mh in {1,2}; new "
                    "claims priced DEV/OOS at the bar",
           "classes": {}}
    for cls in ("eq", "cp", "fx"):
        gold = golds[cls]
        gold_active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
        cl = claimed_sets[cls]
        fn = gold_active - cl
        fn_dev = {d for d in fn if split(d) == "DEV"}
        cands = cand_pre[cls]
        print(cls, "candidates:", len(cands), flush=True)
        results = {}
        for ph, docs in cands:
            toks_ph = TOKRE.findall(ph.lower())
            tp_docs = docs & gold_active
            fp_docs = docs - gold_active
            def carrying(d):
                return carrying_units(ph, d)
            fp_units = {d: carrying(d) for d in fp_docs}
            tp_units = {d: carrying(d) for d in tp_docs}
            neg_cov = defaultdict(int)
            for d, us in fp_units.items():
                seen = set()
                for toks in us:
                    seen |= {t for t in toks if t not in STOP and len(t) > 2}
                for t in seen:
                    neg_cov[t] += 1
            tp_seen = set()
            for us in tp_units.values():
                for toks in us:
                    tp_seen |= {t for t in toks if t not in STOP and len(t) > 2}
            negs = sorted((t for t, c in neg_cov.items()
                           if c >= max(2, len(fp_docs) // 3) and t not in tp_seen
                           and t not in toks_ph),
                          key=lambda t: -neg_cov[t])[:6]
            if not negs:
                results[ph] = {"fn_support_dev": len(docs & fn_dev),
                               "n_fp": len(fp_docs), "n_tp": len(tp_docs),
                               "outcome": "no admissible neg token: every "
                               "FP-coverage token at threshold also appears "
                               "in a TP carrying unit (zero-TP-contact "
                               "unsatisfiable on this frame)"}
                continue
            tuples = [(t,) for t in negs]
            for i in range(len(negs)):
                for j in range(i + 1, len(negs)):
                    tuples.append((negs[i], negs[j]))
            entry = {"fn_support_dev": len(docs & fn_dev),
                     "base_faces": faces(docs - cl, gold_active), "tuples": {}}
            for tup in tuples:
                tset = set(tup)
                for mh in (1, 2):
                    new = set()
                    for d in docs:
                        us = fp_units.get(d) or tp_units.get(d) or carrying(d)
                        surv = sum(1 for toks in us if not (set(toks) & tset))
                        if surv >= mh:
                            new.add(d)
                    f = faces(new - cl, gold_active)
                    if f["ALL"]["tp"] >= 3:
                        entry["tuples"][f"{'+'.join(tup)}|mh{mh}"] = f
            results[ph] = entry
        out["classes"][cls] = {"fn": len(fn), "claimed": len(cl),
                               "candidates": results}
    json.dump(out, open(os.path.join(here, "scoped-neg-mine-20261217.json"), "w"),
              indent=1)
    print("saved scoped-neg-mine-20261217.json", flush=True)


if __name__ == "__main__":
    main()
