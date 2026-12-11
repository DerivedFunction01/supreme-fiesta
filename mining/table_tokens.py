#!/usr/bin/env python3
"""Table-token mining (Gemini package commission,
item 2): tokens mined from table contexts specifically,
as the slot side of the cascade — a different cut from
anchor-window phrase mining.

Table context, in this programme's canonical text (no
table geometry anywhere, SPEC §2): a 40-token window
whose numeric share (amt0000 / num0000 / literal digits)
is at least 30% is a table window; all other windows
are prose. Per era x class, a token's table rate is its
share of occurrences inside table windows, and its slot
price is the ACTIVE/INACTIVE split of bodies where the
token occurs in a table window at all.

Gemini's mined set (weighted, millions, maturities,
accrued, unrealized, settlement) is priced explicitly
on the same basis. Discovery: tokens with >= 20 table
occurrences in the cell, ranked by table rate, emitted
as slot candidates (token, era, class, table rate,
body split) for lane 13's pricing. Slot candidates are
combination material only — a table token earns
precision bound to an instrument in a usage
construction, never alone.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from collections import Counter, defaultdict

import kmeans_extract as km
import sliding_window as sw

GEMINI_SET = ("weighted", "millions", "maturities",
              "accrued", "unrealized", "settlement")
CLASSES = ("ir", "fx", "cp", "cr", "eq")
WIN = 40
NUMERIC = {"amt0000", "num0000"}


def load_units(knowns_path, db_path, cls):
    gold = {}
    for r in csv.DictReader(open(knowns_path)):
        if r["risk_class"] == cls:
            gold[r["accession"]] = (r["state"],
                                    int(r["fiscal_year"]))
    units = []
    cache = {}
    for acc, (state, fy) in gold.items():
        if state not in ("ACTIVE_YE", "INACTIVE"):
            continue
        text = km.body_text(db_path, acc, cache)
        if text is None:
            continue
        toks = [sw.num_map(t) for t in
                km.tokenize_normalized(text, fy)]
        toks = [km.inflect_light(t) for t in toks]
        units.append({"accession": acc, "state": state,
                      "era": km.era_of(fy), "toks": toks})
    return units


def table_flags(toks):
    """Per-token table-window membership: window of WIN
    tokens centred on the token with numeric share
    >= .30."""
    n = len(toks)
    numeric = [1 if (t in NUMERIC or t.isdigit()) else 0
               for t in toks]
    prefix = [0]
    for v in numeric:
        prefix.append(prefix[-1] + v)
    flags = []
    half = WIN // 2
    for i in range(n):
        lo = max(0, i - half)
        hi = min(n, i + half)
        share = (prefix[hi] - prefix[lo]) / (hi - lo)
        flags.append(share >= 0.30)
    return flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--min-table-occ", type=int, default=20)
    args = ap.parse_args()
    t0 = time.time()

    out = {"instrument": "table-token mining pass 1",
           "window": WIN, "numeric_share_floor": 0.30,
           "classes": {}}
    for cls in CLASSES:
        units = []
        for db in (args.db_pre, args.db_post):
            units += load_units(args.knowns, db, cls)
        # per (era): token -> [table_occ, total_occ,
        #   active_bodies_with_table, inactive_bodies_with]
        occ = defaultdict(lambda: [0, 0])
        bodies = defaultdict(lambda: [0, 0])
        pop = defaultdict(lambda: [0, 0])
        for u in units:
            pop[u["era"]][0 if u["state"] == "ACTIVE_YE"
                          else 1] += 1
            flags = table_flags(u["toks"])
            seen_table = Counter()
            seen_all = Counter()
            for t, f in zip(u["toks"], flags):
                seen_all[t] += 1
                if f:
                    seen_table[t] += 1
            for t, c in seen_all.items():
                row = occ[(u["era"], t)]
                row[1] += c
                row[0] += seen_table.get(t, 0)
            for t in seen_table:
                bodies[(u["era"], t)][
                    0 if u["state"] == "ACTIVE_YE" else 1] += 1
        eras = {}
        for era in ("pre2001", "fas133", "fas161",
                    "offsetting", "asu"):
            toks_out = {}
            for (e, t), (tab, tot) in occ.items():
                if e != era or tab < args.min_table_occ:
                    continue
                a_b, i_b = bodies.get((era, t), (0, 0))
                toks_out[t] = {
                    "table_occ": tab, "total_occ": tot,
                    "table_rate": round(tab / tot, 4),
                    "active_bodies_table": a_b,
                    "inactive_bodies_table": i_b}
            gem = {}
            for t in GEMINI_SET:
                tab, tot = occ.get((era, t), (0, 0))
                a_b, i_b = bodies.get((era, t), (0, 0))
                gem[t] = {
                    "table_occ": tab, "total_occ": tot,
                    "table_rate": round(tab / tot, 4)
                    if tot else 0.0,
                    "active_bodies_table": a_b,
                    "inactive_bodies_table": i_b}
            eras[era] = {
                "population": {"active": pop[era][0],
                               "inactive": pop[era][1]},
                "gemini_set": gem,
                "discovered": dict(sorted(
                    toks_out.items(),
                    key=lambda kv: -kv[1]["table_rate"])),
            }
        out["classes"][cls] = {"units": len(units),
                               "eras": eras}
        print(f"{cls}: units {len(units)}")
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
