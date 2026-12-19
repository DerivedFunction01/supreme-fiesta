#!/usr/bin/env python3
"""Per-rule NARROW precision surgery (lag commission
2026-12-18, fork v374-v377 re-derived).

Targets: the standing stack's battery records ranked by
attributed FP (stack FP docs they claim, struck-composition
frame — the snapshot fn_features and composition-claimed
share). For each target: mine multi-token EPhrase
discriminators (token bigrams, no bare 'zero') from its
DEV FP docs, price the doc-level neg per rule on
DEV/OOS/ALL, and apply the fork's acceptance rule on DEV:
0 TP loss, or Pareto-positive (|dFP| >= 2*|dTP|).
Composed-union deltas (sole-claimant-adjusted) are priced
alongside: on this frame every stack FP is claimed by
>= 2 battery records, so a single-rule neg's union effect
is bounded by sole-claimancy — reported, never assumed.

Streaming passes over the ts-stage postings, aggregate
form only (v2 — v1 retained per-doc bigram sets for the
FP pool and died after postings-0 twice, the dataset-as-
objects defect): pass 1a counts phrase doc-frequency over
DEV FP docs per record (per-doc bigram sets are transient,
discarded doc by doc); pass 1b retains doc sets only for
phrases surviving the DEV screen; pass 2 checks surviving
phrases against the targets' TP docs. The engine carries
a 1GB memory limit.

Usage: narrow_surgery.py [--top N] [--out PATH]
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import Counter, defaultdict

R = "/home/hatch/workspace/ir99-research"
POSTINGS = "/home/hatch/workspace/tmp-gate/ts-stage/postings-*.parquet"
TOKRE = re.compile(r"[a-z0-9]+")
MIN_DEV_FP_DOCS = 2


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def bigrams(text):
    toks = TOKRE.findall(text.lower())
    return {" ".join(toks[i:i + 2]) for i in range(len(toks) - 1)}


def _scan(pool, fn):
    """Stream every postings row for docs in pool, calling
    fn(doc, unit_text). Engine memory capped; batches small."""
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    con.execute("SET memory_limit='3GB'")
    inlist = ",".join(f"'{d}'" for d in sorted(pool))
    for p in sorted(globmod.glob(POSTINGS)):
        cur = con.execute(
            f"""SELECT doc_id, unit_text FROM read_parquet('{p}')
                WHERE unit_text IS NOT NULL
                  AND doc_id IN ({inlist})""")
        while True:
            rows = cur.fetchmany(256)
            if not rows:
                break
            for d, t in rows:
                fn(d, t)
        print("streamed", p.rsplit("/", 1)[-1], flush=True)
    con.close()


def stream(pool, want):
    """Collect per-doc phrase sets via want(doc, text); used
    only where the retained sets are bounded by a small
    candidate set (passes 1b and 2)."""
    out = defaultdict(set)

    def fn(d, t):
        ph = want(d, t)
        if ph:
            out[d] |= ph
    _scan(pool, fn)
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "ns-stage/narrow-surgery-20261218.json")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    def beside(name):
        p = os.path.join(here, name)
        return p if os.path.exists(p) else f"{R}/{name}"

    gold = json.load(open(beside("gold_ir.json")))
    ff = json.load(open(beside("fn_features.json")))
    drawn = set(ff["drawn"])
    gold_active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    comp = json.load(open(beside("composition-claimed-20261213.json")))
    gated = set(comp["gated"])
    fp_set = gated - gold_active

    rec_docs = defaultdict(set)
    for doc, recs in ff["doc_records"].items():
        if doc in drawn:
            for r in recs:
                rec_docs[r].add(doc)
    battery = {r: ds for r, ds in rec_docs.items()
               if r.startswith(("D1-", "D2-", "D3-", "D4-"))}
    claimants = defaultdict(list)
    for r, docs in battery.items():
        for d in docs & fp_set:
            claimants[d].append(r)
    attr = Counter()
    for d, rs in claimants.items():
        for r in rs:
            attr[r] += 1
    targets = [r for r, _ in attr.most_common(args.top)]
    print("targets by attributed FP:",
          [(r, attr[r]) for r in targets], flush=True)

    # pass 1a: phrase doc-frequency over DEV FP docs, per
    # claiming record. No sort (the in-engine ORDER BY blew
    # the engine cap at execute time): (doc, phrase) pairs
    # stream into a disk-backed seen-store (sqlite, INSERT
    # OR IGNORE) in batch chunks; doc-frequency counts are
    # then read back per doc from the store. Memory stays
    # aggregate-sized; the dataset rides disk and engine.
    import sqlite3
    dev_fp = {d for d in fp_set if split(d) == "DEV"}
    doc_records = defaultdict(list)   # fp doc -> claiming targets
    for r in targets:
        for d in battery[r] & fp_set:
            doc_records[d].append(r)
    db_path = "/home/hatch/workspace/tmp-gate/ns-stage/seen.sqlite"
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    if os.path.exists(db_path):
        os.remove(db_path)
    db = sqlite3.connect(db_path)
    db.execute("CREATE TABLE seen (doc TEXT, phrase TEXT, "
               "PRIMARY KEY (doc, phrase)) WITHOUT ROWID")
    db.execute("PRAGMA journal_mode = OFF")
    db.execute("PRAGMA synchronous = OFF")
    pending = []

    def sink(d, t):
        for ph in bigrams(t):
            pending.append((d, ph))
        if len(pending) >= 200000:
            db.executemany("INSERT OR IGNORE INTO seen VALUES (?, ?)",
                           pending)
            db.commit()
            pending.clear()

    _scan(dev_fp, sink)
    if pending:
        db.executemany("INSERT OR IGNORE INTO seen VALUES (?, ?)",
                       pending)
        db.commit()
        pending.clear()
    df = Counter()                    # (record, phrase) -> DEV FP doc count
    for d in dev_fp:
        for (ph,) in db.execute("SELECT phrase FROM seen WHERE doc = ?",
                                (d,)):
            for r in doc_records[d]:
                df[(r, ph)] += 1
    db.close()
    print("distinct (record, phrase) DEV counts:", len(df), flush=True)

    # DEV screen -> candidate phrases per record
    cand = defaultdict(set)           # record -> {phrase}
    cand_phrases = set()
    for (r, ph), n in df.items():
        if n < MIN_DEV_FP_DOCS:
            continue
        parts = ph.split()
        if parts[0] == "zero" or parts[-1] == "zero":
            continue
        cand[r].add(ph)
        cand_phrases.add(ph)
    del df
    for r in targets:
        print(f"{r}: candidates after DEV screen: {len(cand[r])}",
              flush=True)

    # pass 1b: FP doc sets for candidate phrases only
    fp_hits = stream(fp_set, lambda d, t: bigrams(t) & cand_phrases)
    cand = {r: {ph: {d for d in battery[r] & fp_set
                     if ph in fp_hits.get(d, ())}
                for ph in cand[r]}
            for r in targets}
    del fp_hits

    # pass 2: candidate phrases against targets' TP docs
    tp_pool = set()
    for r in targets:
        tp_pool |= battery[r] & gold_active
    tp_hits = stream(tp_pool,
                     lambda d, t: bigrams(t) & cand_phrases)
    print("TP docs with candidate hits:", len(tp_hits), flush=True)

    results = {}
    for r in targets:
        rows = []
        for ph, fp_docs in cand[r].items():
            tp_docs = {d for d in battery[r] & gold_active
                       if ph in tp_hits.get(d, ())}
            def delta(part, docs, is_tp):
                sel = docs if part == "ALL" else \
                    {d for d in docs if split(d) == part}
                return len(sel)
            dev_dfp = delta("DEV", fp_docs, False)
            dev_dtp = delta("DEV", tp_docs, True)
            accept = (dev_dtp == 0 and dev_dfp > 0) or \
                (dev_dtp > 0 and dev_dfp >= 2 * dev_dtp)
            # DEV-gated doctrine (fork v391, commissioned
            # 2026-12-18): DEV cut_fp >= DEV lost_tp, with
            # at least one FP cut for the surgery to exist.
            dev_gate = dev_dfp >= 1 and dev_dfp >= dev_dtp
            # ALL Pareto efficiency floor (fork v396/v398,
            # commissioned 2026-12-18): kept only when ALL
            # cut_fp >= 2 * lost_tp, or lost_tp == 0. The
            # combined verdict requires BOTH gates.
            all_d = {"dfp": delta("ALL", fp_docs, False),
                     "dtp": delta("ALL", tp_docs, True)}
            all_floor = all_d["dtp"] == 0 or \
                all_d["dfp"] >= 2 * all_d["dtp"]
            combined = dev_gate and all_floor
            # composed-union effect: sole-claimant docs only
            uni_fp = {d for d in fp_docs if claimants[d] == [r]}
            uni_tp = {d for d in tp_docs
                      if len([x for x in battery
                              if d in battery[x]]) == 1}
            rows.append({
                "phrase": ph,
                "dev": {"dfp": dev_dfp, "dtp": dev_dtp},
                "oos": {"dfp": delta("OOS", fp_docs, False),
                        "dtp": delta("OOS", tp_docs, True)},
                "all": {"dfp": delta("ALL", fp_docs, False),
                        "dtp": delta("ALL", tp_docs, True)},
                "union": {"dfp": len(uni_fp), "dtp": len(uni_tp)},
                "verdict": "ACCEPT" if accept else "reject",
                "dev_gate": dev_gate,
                "all_floor": all_floor,
                "combined": combined,
                "_fp_docs": fp_docs, "_tp_docs": tp_docs})
        rows.sort(key=lambda c: (-c["dev"]["dfp"], c["dev"]["dtp"]))
        # DEV-gate set-level price: apply every gate-accepted
        # neg for this record at once; composed-union effect
        # is sole-claimant-adjusted, as per-candidate.
        dg = [c for c in rows if c["dev_gate"]]
        if dg:
            fp_u = set().union(*[c["_fp_docs"] for c in dg])
            tp_u = set().union(*[c["_tp_docs"] for c in dg])
            dg_uni_fp = {d for d in fp_u if claimants[d] == [r]}
            dg_uni_tp = {d for d in tp_u
                         if len([x for x in battery
                                 if d in battery[x]]) == 1}
            dg_summary = {
                "accepted": len(dg),
                "standalone_all": {
                    "dfp": sum(c["all"]["dfp"] for c in dg),
                    "dtp": sum(c["all"]["dtp"] for c in dg)},
                "set_union": {"dfp": len(dg_uni_fp),
                              "dtp": len(dg_uni_tp)},
                "top": [{k: c[k] for k in
                         ("phrase", "dev", "oos", "all", "union")}
                        for c in dg[:10]]}
        else:
            dg_summary = {"accepted": 0,
                          "standalone_all": {"dfp": 0, "dtp": 0},
                          "set_union": {"dfp": 0, "dtp": 0},
                          "top": []}
        # Combined-gate (DEV gate AND ALL floor) set price,
        # same form as the DEV-gate summary.
        cb = [c for c in rows if c["combined"]]
        if cb:
            fp_u = set().union(*[c["_fp_docs"] for c in cb])
            tp_u = set().union(*[c["_tp_docs"] for c in cb])
            cb_uni_fp = {d for d in fp_u if claimants[d] == [r]}
            cb_uni_tp = {d for d in tp_u
                         if len([x for x in battery
                                 if d in battery[x]]) == 1}
            cb_summary = {
                "accepted": len(cb),
                "standalone_all": {
                    "dfp": sum(c["all"]["dfp"] for c in cb),
                    "dtp": sum(c["all"]["dtp"] for c in cb)},
                "set_union": {"dfp": len(cb_uni_fp),
                              "dtp": len(cb_uni_tp)}}
        else:
            cb_summary = {"accepted": 0,
                          "standalone_all": {"dfp": 0, "dtp": 0},
                          "set_union": {"dfp": 0, "dtp": 0}}
        print(f"{r}: combined-gate accepted "
              f"{cb_summary['accepted']} | set union "
              f"{cb_summary['set_union']}", flush=True)
        for c in rows:
            del c["_fp_docs"], c["_tp_docs"]
        results[r] = {"attributed_fp": attr[r],
                      "candidates_priced": len(rows),
                      "dev_gate_summary": dg_summary,
                      "combined_summary": cb_summary,
                      "discriminators": rows[:10]}
        print(f"{r}: DEV-gate accepted {dg_summary['accepted']} | "
              f"set union {dg_summary['set_union']}", flush=True)
        acc = [c for c in rows if c["verdict"] == "ACCEPT"]
        print(f"{r}: priced {len(rows)} | DEV-accepted {len(acc)}",
              flush=True)
        for c in acc[:3]:
            print("  ACCEPT", c["phrase"], "DEV", c["dev"],
                  "OOS", c["oos"], "ALL", c["all"],
                  "UNION", c["union"], flush=True)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump({"basis": "per-rule EPhrase neg= surgery, fork "
                        "v374-v377 form re-derived; targets ranked "
                        "by attributed FP on the struck-composition "
                        "frame; DEV screen >= 2 DEV FP docs; fork "
                        "acceptance on DEV; union deltas are "
                        "sole-claimant-adjusted; nothing adopted",
               "targets": [{"record": r, "attributed_fp": attr[r]}
                           for r in targets],
               "results": results}, open(args.out, "w"), indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
