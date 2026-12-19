#!/usr/bin/env python3
"""CR Stage B scoping census (lag commission 2026-12-18,
fork v385 re-derived).

Fork claim: remaining CR recall needs multi-sentence /
table-row extraction, not single-sentence rules. Priced
on our frame: every CR ACTIVE_YE doc on the drawn face
is classified by where its credit-anchor mass sits:

  A  anchor + lifecycle verb in the same prose unit
     (sentence-servable; Stage A territory)
  B  anchor and lifecycle verb in DIFFERENT units
     (multi-sentence addressable)
  C  anchor only in table-like units (short or
     digit-dense) — table-row addressable
  D  anchor present, no lifecycle verb anywhere
  E  no CR anchor anywhere (vocabulary gap; no
     extraction form reaches it)

B + C is the Stage B addressable set; its size prices
whether the Stage B build is worth its cost at the
unlowered bar. One bounded streaming pass; per-doc
flags only.

Usage: cr_stageb_census.py [--out PATH]
"""
import glob as globmod
import json
import os
import re
from collections import Counter

R = "/home/hatch/workspace/ir99-research"
POSTINGS = "/home/hatch/workspace/tmp-gate/ts-stage/postings-*.parquet"
VERBS = ("use", "used", "using", "uses", "entered", "enter",
         "terminat", "dedesignat", "settl", "purchas", "sold",
         "held", "hold", "notional")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "cr-stage/cr-stageb-census-20261218.json")
    args = ap.parse_args()

    gold = json.load(open(f"{R}/gold_cr.json"))
    ff = json.load(open(f"{R}/fn_features.json"))
    drawn = set(ff["drawn"])
    active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    print("CR ACTIVE_YE on drawn face:", len(active), flush=True)

    catalog = json.load(open(f"{R}/cascade-catalog-20261217.json"))
    anchors = sorted({c["anchor"] for c in catalog["candidates"]
                      if c["risk_class"] == "cr"},
                     key=len, reverse=True)
    are = re.compile(r"(?<![a-z0-9])(" + "|".join(
        re.escape(a).replace(r"\ ", r"[^a-z0-9]+")
        for a in anchors) + r")(?![a-z0-9])")
    print("CR anchors:", len(anchors), flush=True)

    # per-doc flags: [anchor_prose, verb_same_unit,
    #                 verb_anywhere, anchor_table_only]
    flags = {d: [False, False, False, False] for d in active}
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    con.execute("SET memory_limit='3GB'")
    inlist = ",".join(f"'{d}'" for d in sorted(active))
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
                low = t.lower()
                has_anchor = are.search(low) is not None
                has_verb = any(v in low for v in VERBS)
                toks = len(low.split())
                digits = sum(ch.isdigit() for ch in low)
                table_like = toks < 8 or (len(low) and
                                          digits / len(low) > 0.25)
                f = flags[d]
                if has_verb:
                    f[2] = True
                if has_anchor:
                    if table_like:
                        f[3] = True
                    else:
                        f[0] = True
                        if has_verb:
                            f[1] = True
        print("streamed", p.rsplit("/", 1)[-1], flush=True)
    con.close()

    census = Counter()
    members = {}
    for d, (prose, same, anywhere, table) in flags.items():
        if prose and same:
            cls = "A"
        elif prose and anywhere:
            cls = "B"
        elif table and not prose:
            cls = "C"
        elif prose or table:
            cls = "D"
        else:
            cls = "E"
        census[cls] += 1
        members.setdefault(cls, []).append(d)
    total = len(active)
    stageb = census["B"] + census["C"]
    result = {
        "basis": "CR ACTIVE_YE docs on the drawn face classified "
                 "by anchor/verb placement across the doc's units; "
                 "B (cross-unit) + C (table-only) = Stage B "
                 "addressable; priced scope for the extraction "
                 "build, nothing extracted yet",
        "cr_active_drawn": total,
        "census": dict(census),
        "stageb_addressable": stageb,
        "stageb_share": round(stageb / total, 4) if total else None,
        "members": {k: sorted(v) for k, v in members.items()}}
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(result, open(args.out, "w"), indent=1)
    print("census:", dict(census))
    print(f"Stage B addressable (B+C): {stageb} of {total} "
          f"({result['stageb_share']})")
    print("saved", args.out)


if __name__ == "__main__":
    main()
