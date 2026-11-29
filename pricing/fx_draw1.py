#!/usr/bin/env python3
"""Lane 05 FX draw 1b — selected + feature-negative strata against the
served form (supersedes fx_draw1.py's composition; draw1's negative
pool priced at zero because the local c-shards are single-leaf fires
and the generic fx leaf shards are not held on this host).

  feature-selected : fx.cur_* hit accessions (spec runs), per era.
  feature-negative : gen.derivative hit accessions (c01l, the broad
                     derivative pool the served form holds) with no
                     fx.cur_* hit — the pool's specimens the feature
                     did not fire on. Named substitution: the pairing
                     prices the specifics' lift over generic
                     derivative mass, not over generic-fx mass.
Unselected specimens come from the extracts catalog by the standing
query route and are assembled into the draw record lane-side.
"""
import csv
import glob
import hashlib
import json
import os
import sys

ERAS = [
    ("fas133", 2001, 2008),
    ("fas161", 2009, 2012),
    ("offsetting", 2013, 2018),
    ("asu2017-12", 2019, 2026),
]


def era_of(year):
    for name, lo, hi in ERAS:
        if lo <= year <= hi:
            return name
    return None


def stream_hits(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def main():
    excl = set()
    with open("exclusions.csv") as f:
        for r in csv.DictReader(f):
            for d in (-1, 0, 1):
                excl.add((r["cik"], int(r["fy"]) + d))

    def excluded(cik, year):
        return (cik, year) in excl

    selected = {}
    latest = {}
    for d in sorted(
        glob.glob("/home/agent/runs/derivative-efts-hits-spec1-*")
        + glob.glob("/home/agent/runs/derivative-efts-hits-spec2-*")
    ):
        latest["spec1" if "spec1" in d else "spec2"] = d
    for fam, d in sorted(latest.items()):
        p = os.path.join(d, "hits.jsonl")
        if not os.path.exists(p):
            continue
        print(f"spec source: {p}", flush=True)
        for r in stream_hits(p):
            leaf = r.get("leaf", "")
            if not leaf.startswith("fx.cur_"):
                continue
            if not str(r.get("form_doc", "")).startswith("10-K"):
                continue
            year = int(str(r.get("cell", "0000"))[:4])
            era = era_of(year)
            if era is None:
                continue
            adsh = r["adsh"]
            cik = str(int(r["ciks"][0])) if r.get("ciks") else ""
            cur = selected.get(adsh)
            if cur is None or (str(r.get("file_type", "")).startswith("10-K") and "|10K" not in cur[3]):
                selected[adsh] = (cik, year, era, leaf + ("|10K" if str(r.get("file_type", "")).startswith("10-K") else ""))
    print(f"selected accessions: {len(selected)}", flush=True)

    gen = {}
    c01 = sorted(glob.glob("/home/agent/runs/derivative-efts-hits-c01l-*"))[-1]
    p = os.path.join(c01, "hits.jsonl")
    print(f"gen source: {p}", flush=True)
    for r in stream_hits(p):
        if r.get("leaf") != "gen.derivative":
            continue
        if not str(r.get("form_doc", "")).startswith("10-K"):
            continue
        year = int(str(r.get("cell", "0000"))[:4])
        era = era_of(year)
        if era is None:
            continue
        adsh = r["adsh"]
        cik = str(int(r["ciks"][0])) if r.get("ciks") else ""
        gen.setdefault(adsh, (cik, year, era))
    print(f"gen.derivative accessions: {len(gen)}", flush=True)

    def pick(pool, n):
        return sorted(pool, key=lambda a: hashlib.sha256(a.encode()).hexdigest())[:n]

    rows = []
    summary = {}
    for era, lo, hi in ERAS:
        sel = {a: v for a, v in selected.items() if v[2] == era and not excluded(v[0], v[1])}
        neg = {
            a: v
            for a, v in gen.items()
            if v[2] == era and a not in selected and not excluded(v[0], v[1])
        }
        summary[era] = {"selected_pool": len(sel), "negative_pool": len(neg)}
        for stratum, pool, n, form in (
            ("feature-selected", sel, 100, "100 (idle-upsize)"),
            ("feature-negative", neg, 33, "paired-33"),
        ):
            chosen = pick(pool, n)
            summary[era][stratum] = len(chosen)
            for adsh in chosen:
                cik, year, _e, *rest = pool[adsh]
                rows.append(
                    {
                        "adsh": adsh,
                        "cik": cik,
                        "filing_year": year,
                        "era": era,
                        "class_focus": "fx",
                        "sample_category": f"fx-spec-draw1:{stratum}",
                        "source_leaf": (rest[0].split("|")[0] if rest else "gen.derivative"),
                        "draw_form": form if len(pool) >= n else f"pool-capped at {len(pool)}",
                        "status": "UNSEEN",
                    }
                )
    with open("fx-draw1b.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open("fx-draw1b-summary.json", "w") as f:
        json.dump({"pools_and_draws": summary, "total_rows": len(rows)}, f, indent=1)
    print(json.dumps(summary, indent=1))
    print(f"TOTAL rows: {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
