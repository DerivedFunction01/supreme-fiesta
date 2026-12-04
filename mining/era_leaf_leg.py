#!/usr/bin/env python3
"""Post-2001 leaf-space leg (external candidate item 5).

The bake-off's bases are body-bound: load_units holds only pre-2001
bodies, so the leaf and combination legs have never priced post-2001
gold. The leaf-firing space is not body-bound — it joins register
gold to the EFTS hit matrix by accession. This instrument runs, per
era (FAS 133 FY2001–2008, FAS 161 FY2009–2012) and per class, the
leaf leg and the combination leg over the hit matrix:

  leaf leg:        every leaf in the matrix priced standalone on the
                   pricing half (harness split, harness survival cut);
  combination leg: bakeoff_pass2.leg_combinations over leaf firings;
  plus leg:        leg_combinations over leaf firings extended with
                   the matrix-derivable combination-plus features —
                   abs:<class> battery absences and the longitudinal
                   features (persist/novel/ghost/delta/peerhot),
                   computed from the register's own firm-year
                   sequence over matrix firings.

Body-bound spaces stay body-bound and are named as such in the
output: TF-IDF n-grams, ph: phrase features, sf: subject forms,
frame: n-grams, manner/exotic categoricals. They do not enter here.

Bases: A-<cls> (units = the era's register rows for the class,
target ACTIVE_YE) and B-<cls> (same units, target INACTIVE),
restricted to rows whose accession the hit matrix holds; coverage
(register rows vs joined rows) is reported per basis. Rows are
register rows in RESOLVED states only, as in load_units.

Venue execution only (hit shards are venue-resident).
"""
import argparse
import csv
import glob as globmod
import json
import sys
import time
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import bakeoff_pass2 as bp  # noqa: E402
import extraction_pipeline as pl  # noqa: E402
from kmeans_extract import era_of  # noqa: E402

ERAS = ("fas133", "fas161")
CLASSES = ("ir", "fx", "cp", "cr", "eq")


def load_register_units(knowns_path):
    units = []
    for r in csv.DictReader(open(knowns_path)):
        if r["state"] not in bp.RESOLVED:
            continue
        fy = int(r["fiscal_year"])
        units.append({"cik": r["cik"], "fy": fy,
                      "accession": r["accession"],
                      "class": r["risk_class"], "state": r["state"],
                      "era": era_of(fy)})
    return units


def ingest_hits(hit_globs, wanted):
    firing = {}
    files = []
    for g in hit_globs:
        files.extend(sorted(globmod.glob(g)))
    pairs = 0
    docs_seen = set()
    for path in files:
        with open(path) as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                pairs += 1
                docs_seen.add(rec["adsh"])
                if rec["adsh"] in wanted:
                    firing.setdefault(rec["adsh"], set()).add(rec["leaf"])
    return firing, {"files": len(files), "pairs": pairs,
                    "docs_in_shards": len(docs_seen)}


def summarize(res):
    out = {}
    for key in ("assoc_rules", "tree_paths"):
        cands = res.get(key, [])
        out[key] = {
            "emitted": len(cands),
            "surviving": sum(1 for c in cands if c.get("survives")),
            "survivors": [
                {"form": ("+".join(c["leaves"]) if "leaves" in c else
                          ";".join(f"{cnd['leaf']}={int(cnd['fires'])}"
                                   for cnd in c["conditions"])),
                 "precision": (c.get("price") or {}).get("precision"),
                 "firings": (c.get("price") or {}).get("firings")}
                for c in cands if c.get("survives")]}
    return out


def leaf_leg(basis, firing):
    units, target = basis["units"], basis["target"]
    _der, pri = bp.split_basis(units, target)
    leaves = sorted({l for u in units
                     for l in firing.get(u["accession"], [])})
    priced = []
    for leaf in leaves:
        flags = {i: leaf in firing.get(units[i]["accession"], [])
                 for i in pri}
        price = bp.price_firings(flags, units, pri, target)
        if price["firings"]:
            priced.append({"leaf": leaf, "price": price,
                           "survives": bp.survives(price)})
    priced.sort(key=lambda c: (-(c["price"]["precision"] or 0),
                               -c["price"]["firings"], c["leaf"]))
    return {"leaves_priced": len(priced),
            "surviving": sum(1 for c in priced if c["survives"]),
            "survivors": [c for c in priced if c["survives"]][:25],
            "top": priced[:10]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--hits-glob", action="append", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    all_units = load_register_units(args.knowns)
    wanted = {u["accession"] for u in all_units if u["era"] in ERAS}
    firing, ingest = ingest_hits(args.hits_glob, wanted)
    joined = {a for a in wanted if a in firing}
    out = {"form": "post-2001 leaf-space leg over the EFTS hit matrix; "
                   "eras fas133 (FY2001-2008) and fas161 (FY2009-2012); "
                   "body-bound spaces (tfidf, ph:, sf:, frame:, manner, "
                   "exotic) do not enter",
           "ingest": {**ingest,
                      "gold_accessions_in_eras": len(wanted),
                      "gold_accessions_joined": len(joined)},
           "eras": {}}
    era_units = [u for u in all_units if u["era"] in ERAS]
    longit = pl.longitudinal_features(era_units, firing)
    counts = {(u["accession"], u["class"]): c for u, c in zip(
        era_units, pl.class_battery_counts(era_units, firing))}

    for era in ERAS:
        era_out = {}
        for cls in CLASSES:
            rows = [u for u in all_units
                    if u["era"] == era and u["class"] == cls]
            jrows = [u for u in rows if u["accession"] in joined]
            entry = {"register_rows": len(rows), "joined_rows": len(jrows),
                     "bases": {}}
            if len(jrows) < 8:
                entry["note"] = "below pricing depth; coverage only"
                era_out[cls] = entry
                continue
            # plus firing: leaves + abs:<class> + longitudinal
            plus_firing = {}
            for u in jrows:
                feats = set(firing.get(u["accession"], []))
                bc = counts.get((u["accession"], u["class"]), {})
                for c2 in CLASSES:
                    if not bc.get(c2):
                        feats.add(f"abs:{c2}")
                feats |= longit.get((u["accession"], u["class"]), set())
                plus_firing[u["accession"]] = feats
            for target, tag in (("ACTIVE_YE", "A"), ("INACTIVE", "B")):
                basis = {"units": jrows, "target": target, "kind": "era"}
                t0 = time.time()
                der, pri = bp.split_basis(jrows, target)
                der_states = {jrows[i]["state"] == target for i in der}
                bent = {
                    "target": target,
                    "target_units": sum(1 for u in jrows
                                        if u["state"] == target),
                    "leaf_leg": leaf_leg(basis, firing)}
                if len(der_states) < 2:
                    # single-state derivation half: the tree form has
                    # one class to fit (leg_combinations' walk indexes
                    # value[1]) and combinations have no contrast to
                    # price against. Named, not crashed.
                    bent["combination_leg"] = {
                        "degenerate": "derivation half is single-state; "
                                      "combination and plus legs not run"}
                    bent["plus_leg"] = bent["combination_leg"]
                else:
                    bent["combination_leg"] = summarize(
                        bp.leg_combinations(f"{tag}-{cls}", basis, firing))
                    bent["plus_leg"] = summarize(
                        bp.leg_combinations(f"{tag}-{cls}", basis,
                                            plus_firing))
                bent["wall_s"] = round(time.time() - t0, 1)
                entry["bases"][f"{tag}-{cls}"] = bent
            era_out[cls] = entry
            print("done", era, cls, flush=True)
        out["eras"][era] = era_out

    Path(args.out_json).write_text(json.dumps(out, indent=1))
    print("DONE")


if __name__ == "__main__":
    main()
