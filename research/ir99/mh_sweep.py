#!/usr/bin/env python3
"""Single-rule min_hits tightening sweep (exe-mh-sweep;
fork v252-v258 form, re-derived on our frame).

A doc's hit count for a record = the number of units where
the record's leaf-set co-presence holds (the within-span
evaluation per unit, over the legs). The standing set stands
at mh=1 in effect (the standing scorer's doc face). A
tightening candidate at mh=k keeps the standing docs whose
hit count is >= k. Candidates are priced IN ISOLATION
against the struck stack (the composition's gated set):
stack_k = gated minus the docs this record drops.

Discipline (the fork's lessons, restated): selection
strictly on DEV — a candidate is selected when the DEV stack
face gains FP at zero stack TP loss; the TP-loss guard
skips any candidate whose dropped DEV docs include a
gold-active doc claimed by no other standing record (a true
TP loss hidden by overlap is exactly what the guard reads:
stack TP loss can only occur through such docs, so the
guard and the DEV TP face coincide and both are reported);
OOS is then read on every selected candidate and adoption
requires the OOS face to hold TP with FP not worse
(anti-regression revert otherwise).

Usage: mh_sweep.py --legs GLOB [--workers N] [--out PATH]
"""
import ast
import glob as globmod
import hashlib
import json
import os
from collections import defaultdict
from multiprocessing import Pool

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def ekey(rid):
    k = rid.rsplit("--", 1)[0] if "--" in rid else rid
    return k.replace("_", "-")


def load_units(job):
    files, drawn = job
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    con.execute("SET memory_limit='1200MB'")
    rec_units = {}
    for p in files:
        try:
            rows = con.execute(
                f"""SELECT record_id, doc_id, sentence_index, unit_start_tok,
                    unit_end_tok, leaf_id FROM read_parquet('{p}')""").fetchall()
        except Exception:
            continue
        for rec, d, si, a, b, leaf in rows:
            if d not in drawn:
                continue
            rec_units.setdefault(ekey(rec), {}).setdefault((d, si, a, b), set()).add(leaf)
    return rec_units


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=f"{R}/mh-sweep-20261217.json")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    def beside(name, fallback):
        p = os.path.join(here, name)
        return p if os.path.exists(p) else fallback

    import duckdb
    if os.path.exists(REG):
        con = duckdb.connect()
        con.execute(f"ATTACH '{REG}' AS reg (READ_ONLY)")
        gold = dict(con.execute(
            "SELECT cik||'_'||fiscal_year, state FROM reg.current_state "
            "WHERE risk_class='ir'").fetchall())
    else:
        gold = json.load(open(beside("gold_ir.json", f"{R}/gold_ir.json")))
    ff = json.load(open(beside("fn_features.json", f"{R}/fn_features.json")))
    drawn = set(ff["drawn"])
    gold_active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    ff_records = {}
    for d, recs in ff["doc_records"].items():
        for r in recs:
            ff_records.setdefault(r, set()).add(d)
    ff_folded = {}
    for r, ds in ff_records.items():
        ff_folded.setdefault(ekey(r), set()).update(ds)
    claimed_by = defaultdict(set)
    for r, ds in ff_folded.items():
        for d in ds & drawn:
            claimed_by[d].add(r)

    battery = {}
    data = json.load(open(beside("fireable/d1.json", f"{R}/fireable/d1.json")))
    for r in (data if isinstance(data, list) else data["records"]):
        lp = r.get("leaf_patterns")
        if isinstance(lp, str):
            lp = ast.literal_eval(lp)
        if isinstance(lp, dict) and lp:
            key = r["form_id"] + (("::" + r["variant"]) if r.get("variant") else "")
            battery[ekey(key)] = set(lp.keys())

    files = sorted(globmod.glob(args.legs))
    shards = [files[i::args.workers] for i in range(args.workers) if files[i::args.workers]]
    with Pool(len(shards)) as pool:
        parts = pool.map(load_units, [(s, drawn) for s in shards])
    rec_units = {}
    for ru in parts:
        for rec, m in ru.items():
            dst = rec_units.setdefault(rec, {})
            for k, v in m.items():
                dst[k] = dst.get(k, set()) | v

    comp = json.load(open(beside("composition-claimed-20261213.json",
                                 f"{R}/composition-claimed-20261213.json")))
    gated = set(comp["gated"])

    def score(c, part):
        ga = gold_active if part == "ALL" else \
            {d for d in gold_active if split(d) == part}
        sel = c if part == "ALL" else {d for d in c if split(d) == part}
        tp = len(sel & ga); fp = len(sel - ga); fn = len(ga - sel)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    results = {}
    for rec, leaves in sorted(battery.items()):
        standing = ff_folded.get(rec, set()) & drawn
        if not standing:
            continue
        hits = defaultdict(int)
        for (d, si, a, b), ls in rec_units.get(rec, {}).items():
            if leaves <= ls:
                hits[d] += 1
        for k in (2, 3):
            kept = {d for d in standing if hits.get(d, 0) >= k}
            dropped = standing - kept
            # isolation with overlap honored: the stack loses
            # only the dropped docs no other record claims
            true_loss = {d for d in dropped if claimed_by[d] <= {rec}}
            new_stack = gated - true_loss
            faces = {p: {"before": score(gated, p), "after": score(new_stack, p)}
                     for p in ("DEV", "OOS", "ALL")}
            dev = faces["DEV"]
            true_loss_dev = {d for d in true_loss
                             if split(d) == "DEV" and d in gold_active}
            selected = (dev["after"]["fp"] < dev["before"]["fp"]
                        and dev["after"]["tp"] == dev["before"]["tp"])
            oos = faces["OOS"]
            adopted = bool(selected and oos["after"]["tp"] == oos["before"]["tp"]
                           and oos["after"]["fp"] <= oos["before"]["fp"])
            results[f"{rec}@mh{k}"] = {
                "standing_docs": len(standing), "kept": len(kept),
                "stack_dropped": len(true_loss),
                "dropped_fp_dev": dev["before"]["fp"] - dev["after"]["fp"],
                "true_tp_loss_dev": len(true_loss_dev),
                "selected_dev": selected, "adopted": adopted, "faces": faces}
            print(f"{rec}@mh{k}: DEV FP {dev['before']['fp']}->{dev['after']['fp']} "
                  f"TP {dev['before']['tp']}->{dev['after']['tp']} | OOS FP "
                  f"{oos['before']['fp']}->{oos['after']['fp']} TP "
                  f"{oos['before']['tp']}->{oos['after']['tp']} | sel {selected} adopt {adopted}",
                  flush=True)
    adopted_stack = gated.copy()
    for name, r in results.items():
        if r["adopted"]:
            rec = name.split("@")[0]
            print("ADOPTED", name, flush=True)
    out = {"basis": "struck stack (gated) face; hits = units carrying the "
                    "record's leaf-set co-presence, over the D1 legs",
           "stack_before": {p: score(gated, p) for p in ("DEV", "OOS", "ALL")},
           "candidates": results}
    json.dump(out, open(args.out, "w"), indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
