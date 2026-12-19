#!/usr/bin/env python3
"""Trim sidecar for the decision layer (exe-decision-layer).

Recomputes, in the standing forms, the doc-level sets the
decision harness composes:
  - cell_exclusions: for each of the 124 OOS-clean adopted
    cells of the compound-exclusion sweep (table of record
    compound-exclusion-20261217.json), the docs the cell
    excludes from its rule's face (firing-unit scoped, in
    exclusion_price.py's form);
  - pattern_cell_excluded: the struck stack's docs whose
    units carry the pattern-neg sweep's single OOS-clean
    cell (terminated+remaining within gap 2), any unit;
  - lock_bound_new: drawn docs outside the stack whose
    units carry the interest-rate-lock phrase bound to a
    hedge anchor token in the same unit (the FN-enrichment
    remainder's bound derivation, first form).

Single-process streaming form throughout (the pooled
forms wedged on this venue class; see the v268-v280
segment's write-offs).

Usage: trim_sidecar.py --legs GLOB --postings GLOB
       [--out PATH]
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"
TOKRE = re.compile(r"[a-z0-9]+")
LOCK_ANCHORS = {"hedge", "hedges", "hedged", "hedging",
                "designated", "designation", "designate"}


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def ekey(rec):
    base = rec.rsplit("--", 1)[0] if "--" in rec else rec
    if "::" in base:
        h, v = base.split("::", 1)
        return h + "::" + v.replace("_", "-")
    return base


def pair_hits(tokens, x, y, w):
    xs = [i for i, t in enumerate(tokens) if t == x]
    if not xs:
        return False
    ys = [i for i, t in enumerate(tokens) if t == y]
    return any(abs(i - j) - 1 <= w for i in xs for j in ys)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    ap.add_argument("--postings", required=True)
    ap.add_argument("--out", default=f"{R}/trim-sidecar.json")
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
    comp = json.load(open(beside("composition-claimed-20261213.json",
                                 f"{R}/composition-claimed-20261213.json")))
    gated = set(comp["gated"])
    table = json.load(open(beside("compound-exclusion-20261217.json",
                                  f"{R}/compound-exclusion-20261217.json")))
    adopted = [k for k, r in table["results"].items() if r.get("adopted")]
    cells = []
    for k in adopted:
        rec, pair, wstr = k.split("|")
        x, y = pair.split("+")
        cells.append((k, rec, x, y, int(wstr[1:])))
    cell_rules = {c[1] for c in cells}
    print("adopted cells:", len(cells), "| rules:", len(cell_rules), flush=True)

    # battery leaf sets per folded entry
    battery = {}
    d1 = json.load(open(beside("fireable/d1.json", f"{R}/fireable/d1.json")))
    for e in d1:
        key = e["form_id"] + ("::" + e["variant"].replace("_", "-")
                              if e.get("variant") else "")
        lp = e.get("leaf_patterns") or {}
        battery[key] = set(lp.keys()) if isinstance(lp, dict) else set(lp)

    ff_folded = defaultdict(set)
    for doc, recs in ff["doc_records"].items():
        for r in recs:
            ff_folded[ekey(r)].add(doc)

    # legs: firing units per adopted-cell rule (streaming)
    con = duckdb.connect()
    con.execute("SET threads=1")
    con.execute("SET memory_limit='1GB'")
    con.execute("SET preserve_insertion_order=false")
    rec_units = defaultdict(lambda: defaultdict(set))
    for p in sorted(globmod.glob(args.legs)):
        try:
            cur = con.execute(
                f"""SELECT record_id, doc_id, chunk_index, sentence_index,
                    unit_start_tok, unit_end_tok, leaf_id
                    FROM read_parquet('{p}')""")
        except Exception:
            continue
        rows = (r for chunk in iter(lambda: cur.fetchmany(4000), [])
                for r in chunk)
        for rid, doc, ci, si, us, ue, leaf in rows:
            rec = ekey(rid)
            if rec in cell_rules:
                rec_units[rec][(doc, ci, si, us, ue)].add(leaf)
    firing = {}
    wanted = set()
    for rec in cell_rules:
        fu = [u for u, ls in rec_units.get(rec, {}).items()
              if battery.get(rec, set()) <= ls]
        firing[rec] = fu
        wanted.update(fu)
    print("firing units:", {r: len(u) for r, u in firing.items()}, flush=True)

    # postings: one streaming pass serving all three products
    texts = {}
    pattern_excl = set()
    lock_new = set()
    # Unit texts average ~18KB (max >1MB; 5.2GB across the
    # three postings files): tokenizing every unit, or letting
    # DuckDB regex/lower() over them, OOMs this VM. One bounded
    # streaming pass instead: fetchmany(128), C substring
    # prefilter first, token-gap regex only on candidates
    # (equivalent to pair_hits: gap = tokens between,
    # separators are non-alphanumeric runs). Only wanted
    # units' texts are retained, for cell-exclusion checks.
    def pair_re(x, y, w):
        return (f"(^|[^a-z0-9]){x}([^a-z0-9]+[a-z0-9]+){{0,{w}}}"
                f"[^a-z0-9]+{y}([^a-z0-9]|$)")
    pattern_re = re.compile(
        f"({pair_re('terminated', 'remaining', 2)})"
        f"|({pair_re('remaining', 'terminated', 2)})")
    lock_re = re.compile(
        r"(^|[^a-z0-9])interest[^a-z0-9]+rate[^a-z0-9]+locks?"
        r"([^a-z0-9]|$)")
    anchor_re = re.compile(
        "(^|[^a-z0-9])(" + "|".join(sorted(LOCK_ANCHORS)) +
        ")([^a-z0-9]|$)")
    drawn_not_gated = drawn - gated
    for p in sorted(globmod.glob(args.postings)):
        cur = con.execute(
            f"""SELECT doc_id, chunk_index, sentence_index, unit_start_tok,
                unit_end_tok, unit_text FROM read_parquet('{p}')
                WHERE unit_text IS NOT NULL""")
        while True:
            rows = cur.fetchmany(128)
            if not rows:
                break
            for d, ci, si, us, ue, txt in rows:
                key = (d, ci, si, us, ue)
                if key in wanted:
                    texts[key] = txt
                if d in gated and d not in pattern_excl:
                    low = txt.lower()
                    if "terminated" in low and "remaining" in low \
                            and pattern_re.search(low):
                        pattern_excl.add(d)
                elif d in drawn_not_gated and d not in lock_new:
                    low = txt.lower()
                    if "interest" in low and "lock" in low \
                            and lock_re.search(low) \
                            and anchor_re.search(low):
                        lock_new.add(d)
        print("streamed", p.rsplit("/", 1)[-1], flush=True)
    unit_tokens = {u: TOKRE.findall(t.lower()) for u, t in texts.items()}
    print("texts read:", len(texts), "of", len(wanted),
          "| pattern excl:", len(pattern_excl), "| lock new:", len(lock_new),
          flush=True)

    cell_exclusions = {}
    for (k, rec, x, y, w) in cells:
        standing = ff_folded.get(rec, set())
        excl = set()
        for u in firing.get(rec, ()):
            d = u[0]
            if d not in standing:
                continue
            toks = unit_tokens.get(u)
            if toks and pair_hits(toks, x, y, w):
                excl.add(d)
        if excl:
            cell_exclusions[k] = sorted(excl)
    json.dump({"basis": "adopted-cell excluded doc lists recomputed in "
                        "exclusion_price's form; pattern cell and lock "
                        "tier from the postings pass",
               "pattern_cell_excluded": sorted(pattern_excl),
               "lock_bound_new": sorted(lock_new),
               "cell_exclusions": cell_exclusions},
              open(args.out, "w"), indent=1)
    print("cells with exclusions:", len(cell_exclusions), flush=True)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
