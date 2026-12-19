#!/usr/bin/env python3
"""Semantic compound non-use exclusion sweep
(exe-compound-exclusion; fork v261-v266 form, re-derived).

Per firing rule: a doc is excluded from the rule's face
when a FIRING unit of the rule (a unit carrying the rule's
leaf-set co-presence) also carries a semantic compound
pair (X, Y) within ENear width w in the unit's text. Pairs
come from a closed semantic vocabulary — negation x state
and cessation x remainder compounds (non-use / extinguished
/ converted families); bare verb pairs are excluded by
construction. A pair is a candidate for a rule only when it
stands in at least one DEV FP doc's firing unit (derived on
DEV). Faces per (rule, pair, width): the rule's standing
face minus excluded docs, DEV/OOS/ALL, plus the
stack-isolation face on the struck stack. DEV selection:
FP gain with TP held. Adoption: OOS TP held, FP not worse.

Usage: exclusion_price.py --legs GLOB --postings GLOB
       [--workers N] [--out PATH]
"""
import ast
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict
from multiprocessing import Pool

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"
NEG = ["no", "not", "never", "none"]
STATE = ["outstanding", "designated", "longer", "effect", "force"]
CESS = ["terminated", "expired", "matured", "settled", "converted"]
REM = ["outstanding", "remaining", "balance"]
PAIRS = sorted({(a, b) for a in NEG for b in STATE}
               | {(a, b) for a in CESS for b in REM})
WIDTHS = (2, 3, 4, 5, 6)
TOKRE = re.compile(r"[a-z0-9]+")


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


def load_texts(job):
    files, wanted = job
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    con.execute("SET memory_limit='1200MB'")
    out = {}
    for p in files:
        try:
            rows = con.execute(
                f"""SELECT doc_id, sentence_index, unit_start_tok,
                    unit_end_tok, unit_text FROM read_parquet('{p}')""").fetchall()
        except Exception:
            continue
        for d, si, a, b, t in rows:
            if (d, si, a, b) in wanted and t:
                out[(d, si, a, b)] = t
    return out


def pair_hits(tokens, x, y, w):
    xs = [i for i, t in enumerate(tokens) if t == x]
    ys = [i for i, t in enumerate(tokens) if t == y]
    return any(abs(i - j) - 1 <= w for i in xs for j in ys)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    ap.add_argument("--postings", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=f"{R}/compound-exclusion-20261217.json")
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
    ff_folded = {}
    for d, recs in ff["doc_records"].items():
        for r in recs:
            ff_folded.setdefault(ekey(r), set()).add(d)
    claimed_by = defaultdict(set)
    for r, ds in ff_folded.items():
        for d in ds & drawn:
            claimed_by[d].add(r)
    comp = json.load(open(beside("composition-claimed-20261213.json",
                                 f"{R}/composition-claimed-20261213.json")))
    gated = set(comp["gated"])

    battery = {}
    data = json.load(open(beside("fireable/d1.json", f"{R}/fireable/d1.json")))
    for r in (data if isinstance(data, list) else data["records"]):
        lp = r.get("leaf_patterns")
        if isinstance(lp, str):
            lp = ast.literal_eval(lp)
        if isinstance(lp, dict) and lp:
            key = r["form_id"] + (("::" + r["variant"]) if r.get("variant") else "")
            battery[ekey(key)] = set(lp.keys())

    def score(c, part, universe_gold=None):
        ga = gold_active if part == "ALL" else \
            {d for d in gold_active if split(d) == part}
        sel = c if part == "ALL" else {d for d in c if split(d) == part}
        tp = len(sel & ga); fp = len(sel - ga); fn = len(ga - sel)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    # targets: records whose standing face carries DEV FPs
    targets = {}
    for rec, docs in ff_folded.items():
        if rec not in battery:
            continue
        dev_fp = len([d for d in docs if split(d) == "DEV" and d not in gold_active])
        if dev_fp >= 3:
            targets[rec] = docs
    print("targets:", {r: len(d) for r, d in targets.items()}, flush=True)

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

    # firing units per target record
    firing = {}
    wanted = set()
    for rec in targets:
        fu = [u for u, ls in rec_units.get(rec, {}).items()
              if battery[rec] <= ls]
        firing[rec] = fu
        wanted.update(fu)
    print("firing units:", {r: len(u) for r, u in firing.items()}, flush=True)

    pfiles = sorted(globmod.glob(args.postings))
    pshards = [pfiles[i::args.workers] for i in range(args.workers) if pfiles[i::args.workers]]
    with Pool(len(pshards)) as pool:
        tparts = pool.map(load_texts, [(s, wanted) for s in pshards])
    texts = {}
    for tp_ in tparts:
        texts.update(tp_)
    print("texts read:", len(texts), "of", len(wanted), flush=True)
    unit_tokens = {u: TOKRE.findall(t.lower()) for u, t in texts.items()}

    results = {}
    for rec, standing in sorted(targets.items()):
        dev_fp_docs = {d for d in standing
                       if split(d) == "DEV" and d not in gold_active}
        fu_by_doc = defaultdict(list)
        for u in firing[rec]:
            fu_by_doc[u[0]].append(u)
        # candidate pairs: standing in >=1 DEV FP firing unit
        cand = set()
        for d in dev_fp_docs:
            for u in fu_by_doc.get(d, ()):
                toks = unit_tokens.get(u)
                if not toks:
                    continue
                for (x, y) in PAIRS:
                    if x in toks and y in toks:
                        cand.add((x, y))
        for (x, y) in sorted(cand):
            for w in WIDTHS:
                excluded = set()
                for d, us in fu_by_doc.items():
                    if d not in standing:
                        continue
                    for u in us:
                        toks = unit_tokens.get(u)
                        if toks and pair_hits(toks, x, y, w):
                            excluded.add(d)
                            break
                if not excluded:
                    continue
                new_face = standing - excluded
                faces = {p: score(new_face, p) for p in ("DEV", "OOS", "ALL")}
                base = {p: score(standing, p) for p in ("DEV", "OOS", "ALL")}
                true_loss = {d for d in excluded if claimed_by[d] <= {rec}}
                new_stack = gated - true_loss
                sfaces = {p: {"before": score(gated, p), "after": score(new_stack, p)}
                          for p in ("DEV", "OOS", "ALL")}
                dev, oos = faces["DEV"], faces["OOS"]
                selected = (dev["fp"] < base["DEV"]["fp"]
                            and dev["tp"] == base["DEV"]["tp"])
                adopted = bool(selected and oos["tp"] == base["OOS"]["tp"]
                               and oos["fp"] <= base["OOS"]["fp"])
                key = f"{rec}|{x}+{y}|w{w}"
                results[key] = {"excluded": len(excluded), "base": base,
                                "faces": faces, "stack_faces": sfaces,
                                "selected_dev": selected, "adopted": adopted}
                if selected or adopted:
                    print(f"{key}: rule DEV FP {base['DEV']['fp']}->{dev['fp']} TP "
                          f"{base['DEV']['tp']}->{dev['tp']} | OOS FP {base['OOS']['fp']}->{oos['fp']} "
                          f"TP {base['OOS']['tp']}->{oos['tp']} | sel {selected} adopt {adopted}",
                          flush=True)
    json.dump({"basis": "firing-unit compound pairs from the closed "
                        "semantic vocabulary; DEV-derived candidacy; "
                        "per-rule faces + stack-isolation faces",
               "pairs_vocabulary": [list(p) for p in PAIRS],
               "targets": {r: len(d) for r, d in targets.items()},
               "results": results}, open(args.out, "w"), indent=1)
    print("candidates priced:", len(results), flush=True)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
