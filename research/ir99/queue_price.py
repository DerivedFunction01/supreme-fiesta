#!/usr/bin/env python3
"""Standalone pricing for a staged queue batch (queue-next.json).

Form of record: one streaming pass over the drawn-face postings
(ts-stage postings-*.parquet), substring prefilter first, tokenize
only anchor-bearing units (the trim_sidecar streaming discipline;
no tokenize-all, no DuckDB regex/lower over unit_text).

Chain definitions (catalog lifecycle templates):
  use:           anchor EPhrase (consecutive tokens) in a unit.
                 Claim: the class's ACTIVE_YE state.
  nonuse:        anchor in a unit carrying a does-not-use operator
                 phrase (does/do/did not use|utilize|enter|hold,
                 never use|uses). Claim: INACTIVE.
  dedesignation: anchor in a unit carrying a dedesignation token
                 (dedesignated|dedesignation|dedesignate|de-designated).
                 Flag over a standing position: priced against
                 ACTIVE_YE + EXITED_YE (position-ever), per the plan's
                 flag burden (standing position plus cessation evidence).
  termination:   anchor in a unit carrying a termination token
                 (terminated|termination|terminates|expired|expires|
                 expiration). Claim: EXITED_YE.

General-class candidates price against the IR gold (the fn_enrich
construction: general phrases count toward the IR claim face).

Faces: DEV/OOS by the lane14 split hash, plus ALL. Adoption-ready:
standalone precision >= 0.9 on DEV, OOS and ALL with TP support >= 1
on ALL (the batch file's adoption gate; reported, never adopted here).

Usage: queue_price.py --postings GLOB --batch queue-next.json --out PATH
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"
TOKRE = re.compile(r"[a-z0-9]+")

NONUSE_OPS = [
    ("does", "not", "use"), ("do", "not", "use"), ("did", "not", "use"),
    ("does", "not", "utilize"), ("do", "not", "utilize"),
    ("did", "not", "utilize"), ("does", "not", "enter"),
    ("do", "not", "enter"), ("did", "not", "enter"),
    ("does", "not", "hold"), ("do", "not", "hold"),
    ("never", "use"), ("never", "uses"),
]
DEDES_TOKS = {"dedesignated", "dedesignation", "dedesignate",
              "dedesignates", "dedesignating"}
TERM_TOKS = {"terminated", "termination", "terminates",
             "expired", "expires", "expiration"}


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def has_seq(toks, seq):
    n = len(seq)
    return any(tuple(toks[i:i + n]) == seq for i in range(len(toks) - n + 1))


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--postings", required=True)
    ap.add_argument("--batch", default=f"{R}/queue-next.json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    batch = json.load(open(args.batch))
    cands = batch["candidates"]
    ff = json.load(open(f"{R}/fn_features.json"))
    drawn = set(ff["drawn"])
    golds = {}
    for cls in {c["class"] for c in cands}:
        gcls = "ir" if cls == "general" else cls
        golds[cls] = json.load(open(f"{R}/gold_{gcls}.json"))

    def positive(cls, lifecycle):
        gold = golds[cls]
        if lifecycle == "use":
            states = {"ACTIVE_YE"}
        elif lifecycle == "nonuse":
            states = {"INACTIVE"}
        elif lifecycle == "termination":
            states = {"EXITED_YE"}
        else:  # dedesignation flag over a standing position
            states = {"ACTIVE_YE", "EXITED_YE"}
        return {d for d in drawn if gold.get(d) in states}

    pos = {(c["candidate_id"]): positive(c["class"], c["lifecycle"])
           for c in cands}
    anchors = {}
    for c in cands:
        anchors.setdefault(c["risk_anchor"], TOKRE.findall(c["risk_anchor"].lower()))
    first_toks = {t[0] for t in anchors.values()}

    claims = defaultdict(set)  # candidate_id -> docs
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=1")
    con.execute("SET memory_limit='1GB'")
    con.execute("SET preserve_insertion_order=false")
    seen_units = set()
    n_units = 0
    for p in sorted(globmod.glob(args.postings)):
        cur = con.execute(
            f"""SELECT doc_id, chunk_index, sentence_index, unit_start_tok,
                unit_end_tok, unit_text FROM read_parquet('{p}')
                WHERE unit_text IS NOT NULL""")
        while True:
            rows = cur.fetchmany(256)
            if not rows:
                break
            for d, ci, si, us, ue, txt in rows:
                if d not in drawn:
                    continue
                ukey = (d, ci, si, us, ue)
                if ukey in seen_units:
                    continue
                seen_units.add(ukey)
                low = txt.lower()
                # substring prefilter on anchor head tokens
                if not any(t in low for t in first_toks):
                    continue
                toks = TOKRE.findall(low)
                n_units += 1
                tokset = set(toks)
                for c in cands:
                    atoks = anchors[c["risk_anchor"]]
                    if not has_seq(toks, tuple(atoks)):
                        continue
                    lc = c["lifecycle"]
                    if lc == "use":
                        claims[c["candidate_id"]].add(d)
                    elif lc == "nonuse":
                        if any(has_seq(toks, op) for op in NONUSE_OPS):
                            claims[c["candidate_id"]].add(d)
                    elif lc == "dedesignation":
                        if tokset & DEDES_TOKS or has_seq(toks, ("de", "designated")):
                            claims[c["candidate_id"]].add(d)
                    elif lc == "termination":
                        if tokset & TERM_TOKS:
                            claims[c["candidate_id"]].add(d)
        print("streamed", p.rsplit("/", 1)[-1], "| anchor units tokenized:", n_units, flush=True)

    def face(sel, posset, part):
        s = sel if part == "ALL" else {d for d in sel if split(d) == part}
        g = posset if part == "ALL" else {d for d in posset if split(d) == part}
        tp = len(s & g); fp = len(s - g); fn = len(g - s)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4) if tp + fn else None}

    retest = {
        "use": "no-retest: anchor EPhrase absent as a claim on this face in this form; "
               "the anchor's absence is the price",
        "nonuse": "retest with the operator window widened to the adjacent sentence and "
                  "'not/never' within 8 tokens before the anchor (NEAR(8) operator form)",
        "dedesignation": "retest in the plan's NEAR(8) form: dedesignation token NEAR(8) "
                         "anchor, instead of same-unit co-occurrence",
        "termination": "retest in NEAR(8) form: termination token NEAR(8) anchor, "
                       "instead of same-unit co-occurrence",
    }
    verdicts = []
    for c in cands:
        sel = claims.get(c["candidate_id"], set())
        faces = {part: face(sel, pos[c["candidate_id"]], part)
                 for part in ("DEV", "OOS", "ALL")}
        entry = {"candidate_id": c["candidate_id"], "phrase": c["phrase"],
                 "class": c["class"], "lifecycle": c["lifecycle"],
                 "risk_anchor": c["risk_anchor"],
                 "claim_docs": len(sel), "faces": faces,
                 "claim_docs_list": sorted(sel)}
        if not sel:
            entry["disposition"] = "priced_zero_hits"
            entry["retest"] = retest[c["lifecycle"]]
        else:
            dev, oos, allf = faces["DEV"], faces["OOS"], faces["ALL"]
            ready = all(f["P"] is not None and f["P"] >= 0.9
                        for f in (dev, oos, allf)) and allf["tp"] >= 1
            entry["disposition"] = "adoption_ready" if ready else "priced_not_adopted"
            if oos["fp"] > 0 and oos["tp"] == 0 and allf["tp"] > 0:
                entry["screening_note"] = ("OOS face is FP-only support "
                                            "(OOS TP 0 with OOS FP > 0)")
        verdicts.append(entry)
        print(c["candidate_id"], entry["disposition"],
              {k: (v["tp"], v["fp"], v["P"]) for k, v in faces.items()}, flush=True)

    out = {"batch_id": batch["batch_id"], "staged_at": batch["staged_at"],
           "basis": "standalone pricing on the drawn face: streaming postings pass, "
                    "substring prefilter, tokenize anchor-bearing units only; "
                    "use=ACTIVE_YE claim, nonuse=INACTIVE claim, termination=EXITED_YE "
                    "claim, dedesignation=flag over ACTIVE_YE+EXITED_YE; general priced "
                    "against IR gold; DEV/OOS lane14 split; adoption-ready = P>=0.9 on "
                    "DEV, OOS and ALL with TP>=1, reported only, never adopted",
           "unpriced_remaining": batch.get("unpriced_remaining"),
           "verdicts": verdicts}
    json.dump(out, open(args.out, "w"), indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
