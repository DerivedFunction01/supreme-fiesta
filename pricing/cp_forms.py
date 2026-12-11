#!/usr/bin/env python3
"""Lane 06 — CP instrument-form census for lane 13's satisfaction
account (instrument-form grain). Per instrument form family:
gold specimens (accessions), INACTIVE fires, per era, over the
register bodies basis (213 packed accessions). Phrase forms on
the linearized text; the output is the joinable supply file for
the head/tail split (saturated / thin-but-live / unrepresented).
"""
import csv
import json
import re
import sqlite3
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import zstandard

import cp_extract_opt as opt

HERE = Path(__file__).resolve().parent
ERA = [(2000, "pre2001"), (2008, "fas133"), (2012, "fas161"), (2018, "offsetting")]
FORMS = {
    "futures": r"commodity futures|futures contracts?",
    "forwards": r"forward contracts?|commodity forwards?|forward (purchase|sale) contracts?",
    "swaps": r"commodity swaps?|commodity swap agreements?",
    "cfd": r"contracts? for difference|\bcfds?\b",
    "collars": r"zero[- ]cost collars?|costless collars?|\bcollars?\b",
    "basis_swaps": r"basis swaps?",
    "spot_deferred_forwards": r"spot deferred|deferred forward",
    "written_calls": r"written call|call options written|sold call options?|written options?",
    "total_return": r"total return (agreements?|swaps?|contracts?)",
    "participations": r"participation (agreements?|contracts?|swaps?)",
    "caps_floors": r"\b(cap|caps|floor|floors) (contracts?|agreements?)\b",
    "options_on_specifics": r"\b(corn|wheat|soybeans?|cattle|coffee|gold|silver|copper|aluminum|aluminium)\b[^.]{0,60}\boptions?\b|\boptions?\b[^.]{0,60}\b(corn|wheat|soybeans?|cattle|coffee|gold|silver|copper|aluminum|aluminium)\b",
}
COMPILED = {k: re.compile(v) for k, v in FORMS.items()}


def era_of(fy):
    for cap, name in ERA:
        if fy <= cap:
            return name
    return "asu"


def work(item):
    acc, blob = item
    raw = zstandard.ZstdDecompressor().decompress(blob, max_output_size=96 * 1024 * 1024)
    text = " ".join(opt.html_to_text(raw).lower().split())
    return acc, {k: bool(rx.search(text)) for k, rx in COMPILED.items()}


def main():
    register_full = {}
    with open(opt.KNOWNS_CSV) as f:
        for row in csv.DictReader(f):
            if row["risk_class"] != "cp":
                continue
            state = row["state"].split(" - ")[0].strip()
            if state in ("ACTIVE_YE", "EXITED_YE", "INACTIVE"):
                register_full[row["accession"]] = (state, row["cik"], int(row["fiscal_year"]))
    con = sqlite3.connect(opt.BODIES_DB)
    items = []
    for acc in register_full:
        row = con.execute("SELECT body_sha256 FROM cases WHERE accession = ?", (acc,)).fetchone()
        if row is None:
            continue
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (row[0],)).fetchone()
        items.append((acc, blob[0]))
    con.close()
    register = {a: register_full[a] for a, _ in items}
    gold = {a: register[a][0] in ("ACTIVE_YE", "EXITED_YE") for a in register}
    with Pool() as pool:
        counted = dict(pool.map(work, items))

    out = {"basis_n": len(register), "forms": {}}
    for form in FORMS:
        gold_acc = [a for a in register if counted[a][form] and gold[a]]
        inact_acc = [a for a in register if counted[a][form] and not gold[a]]
        per_era = defaultdict(lambda: {"gold": 0, "inactive": 0})
        for a in gold_acc:
            per_era[era_of(register[a][2])]["gold"] += 1
        for a in inact_acc:
            per_era[era_of(register[a][2])]["inactive"] += 1
        out["forms"][form] = {
            "gold_specimens": len(gold_acc), "inactive_fires": len(inact_acc),
            "gold_accessions": sorted(gold_acc), "inactive_accessions": sorted(inact_acc),
            "per_era": {e: per_era[e] for e in ("pre2001", "fas133", "fas161", "offsetting", "asu")}}
        print(f"{form:24s} gold {len(gold_acc):3d}  inactive {len(inact_acc):3d}")
    with open(HERE / "cp_forms_results.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
