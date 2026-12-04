#!/usr/bin/env python3
"""SIC x era priors (external candidate item 3).

Candidate form: SIC (2-digit) as a combination input — never a
spotter — in the combination-plus space, priced per class. For each
standing basis, the combination leg (the harness's apriori + tree
forms over the pipeline's extended feature sets) runs twice: plus
features alone, and plus features with one `sic:<2-digit>` feature
appended per unit. Reported: every rule/path touching a sic feature
with its pricing-half price, surviving counts under both forms, and
SIC coverage per basis. SIC is never priced standalone.

The SIC map is an input (--sic-map Parquet with cik,sic columns;
the table of record is mining/sic-map.parquet, read through the
finalized loader in tools/convert_oracle.py). With
--fetch-sic, the map is built venue-side from the SEC submissions
API (data.sec.gov/submissions/CIK##########.json, the filer's
current SIC) for exactly the CIKs the bases carry, and written to
--sic-map-out. A filer's SIC is a current reference datum; era
conditioning enters through the bases' era scope (the standing
bases are pre-2001), and the report names that limitation: the map
is not a historical SIC series.

Venue execution only.
"""
import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bakeoff_pass2 as bp  # noqa: E402
import extraction_pipeline as pl  # noqa: E402

from families.battery import battery_phrases, load_leaves  # noqa: E402

UA = {"User-Agent": "derivative-user-lane03 research admin@example.com"}


def fetch_sic_map(ciks, out_path):
    rows = {}
    for cik in sorted(ciks, key=lambda c: int(c)):
        url = f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read())
            sic = (data.get("sic") or "").strip()
            if sic:
                rows[str(cik)] = sic
        except Exception as exc:  # named in the coverage account
            print(f"sic fetch failed cik {cik}: {exc}", flush=True)
        time.sleep(0.11)
    import pyarrow as pa
    import pyarrow.parquet as pq

    table = pa.table({
        "cik": pa.array([int(c) for c in sorted(rows, key=int)],
                        type=pa.int32()),
        "sic": pa.array([rows[c] for c in sorted(rows, key=int)],
                        type=pa.string()),
    })
    pq.write_table(table, out_path, compression="zstd",
                   use_dictionary=True)
    return rows


def load_sic_map(path):
    repo = Path(__file__).resolve().parent.parent
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))
    from tools.convert_oracle import load_table

    out = {}
    for r in load_table(path).to_pylist():
        sic = (r.get("sic") or "").strip()
        if sic:
            out[str(r["cik"])] = sic
    return out


def combos_over_feature_sets(basis, feat_sets):
    """leg_combinations' forms over arbitrary per-unit feature sets."""
    from sklearn.tree import DecisionTreeClassifier
    units, target = basis["units"], basis["target"]
    der, pri = bp.split_basis(units, target)
    y = np.array([1 if u["state"] == target else 0 for u in units])
    der_trans = [feat_sets[i] for i in der]
    min_sup = max(3, int(0.10 * len(der)))
    freq = bp.apriori(der_trans, min_sup)
    base_rate = float(y[der].mean()) if len(der) else 0.0
    rules = []
    for itemset, sup in freq.items():
        if len(itemset) < 2:
            continue
        hits = sum(1 for t, i in zip(der_trans, der)
                   if itemset <= t and units[i]["state"] == target)
        conf = hits / sup if sup else 0.0
        if conf < 0.80:
            continue
        flags = {i: itemset <= feat_sets[i] for i in pri}
        price = bp.price_firings(flags, units, pri, target)
        rules.append({"features": sorted(itemset),
                      "derivation_support": sup,
                      "derivation_confidence": round(conf, 3),
                      "lift": round(conf / base_rate, 2)
                      if base_rate else None,
                      "price": price, "survives": bp.survives(price)})
    rules.sort(key=lambda r: (-r["derivation_confidence"],
                              -r["derivation_support"], r["features"]))
    feat_ids = sorted({f for s in feat_sets for f in s})
    fidx = {f: j for j, f in enumerate(feat_ids)}
    F = np.zeros((len(units), len(feat_ids)), dtype=np.int8)
    for i, s in enumerate(feat_sets):
        for f in s:
            F[i, fidx[f]] = 1
    tree = DecisionTreeClassifier(max_depth=4, min_samples_leaf=3,
                                  random_state=bp.SEED)
    tree.fit(F[der], y[der])
    paths = []

    def walk(node, conds):
        left = tree.tree_.children_left[node]
        right = tree.tree_.children_right[node]
        if left == -1:
            vals = tree.tree_.value[node][0]
            n_node = int(tree.tree_.n_node_samples[node])
            purity = float(vals[1] / vals.sum()) if vals.sum() else 0.0
            if purity >= 0.80 and n_node >= 3 and conds:
                flags = {i: all((feat_ids[f] in feat_sets[i]) == want
                                for f, want in conds) for i in pri}
                price = bp.price_firings(flags, units, pri, target)
                paths.append({
                    "conditions": [{"feature": feat_ids[f],
                                    "fires": bool(want)}
                                   for f, want in conds],
                    "derivation_support": n_node,
                    "derivation_purity": round(purity, 3),
                    "price": price, "survives": bp.survives(price)})
            return
        feat = tree.tree_.feature[node]
        walk(left, conds + [(feat, False)])
        walk(right, conds + [(feat, True)])

    walk(0, [])
    paths.sort(key=lambda p: (-p["derivation_purity"],
                              -p["derivation_support"],
                              [(c["feature"], c["fires"])
                               for c in p["conditions"]]))
    return {"assoc_rules": rules[:15], "tree_paths": paths[:15]}


def touches_sic(rule):
    feats = rule.get("features") or [c["feature"] for c in
                                     rule.get("conditions", [])]
    return any(f.startswith("sic:") for f in feats)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--nonuse-data", default="")
    ap.add_argument("--sic-map", default="")
    ap.add_argument("--fetch-sic", action="store_true")
    ap.add_argument("--sic-map-out", default="sic-map.parquet")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    battery = battery_phrases(load_leaves(args.leaves_py))
    units, _ = bp.load_units(args.knowns, args.db_pre, keep_toks=True)
    bases = bp.make_bases(units)
    firing = bp.leaf_firing_sets(units, args.db_pre, args.leaves_py)
    longit = pl.longitudinal_features(units, firing)
    frame = {}
    if args.nonuse_data:
        nu = json.loads(Path(args.nonuse_data).read_text())
        frame = {cls: sorted(nu[cls]["ngrams"].keys()) for cls in nu}

    if args.fetch_sic:
        ciks = {u["cik"] for b in bases.values() for u in b["units"]}
        sic_map = fetch_sic_map(ciks, args.sic_map_out)
    elif args.sic_map:
        sic_map = load_sic_map(args.sic_map)
    else:
        raise SystemExit("one of --sic-map / --fetch-sic is required")

    out = {"form": "SIC 2-digit as a combination-plus input, priced "
                   "per basis with and without the sic features; SIC "
                   "never priced standalone; map is the filer's "
                   "current SEC submissions SIC, not a historical "
                   "series",
           "bases": {}}
    for bname, basis in bases.items():
        bu = basis["units"]
        ranking = {bname: bp.leg_ranking(bname, basis, battery)}
        plus = pl.extended_feature_sets(bname, basis, firing, ranking,
                                        frame, longit)
        plus_sic = []
        covered = 0
        for i, u in enumerate(bu):
            s = set(plus[i])
            sic = sic_map.get(str(u["cik"]))
            if sic:
                covered += 1
                s.add(f"sic:{sic[:2]}")
            plus_sic.append(s)
        plain = combos_over_feature_sets(basis, plus)
        with_sic = combos_over_feature_sets(basis, plus_sic)
        out["bases"][bname] = {
            "target": basis["target"], "units": len(bu),
            "sic_coverage": {"units_covered": covered,
                             "share": round(covered / len(bu), 3)
                             if bu else None},
            "plus_only": {
                "assoc_surviving": sum(1 for r in plain["assoc_rules"]
                                       if r["survives"]),
                "tree_surviving": sum(1 for p in plain["tree_paths"]
                                      if p["survives"])},
            "plus_sic": {
                "assoc_surviving": sum(1 for r in with_sic["assoc_rules"]
                                       if r["survives"]),
                "tree_surviving": sum(1 for p in with_sic["tree_paths"]
                                      if p["survives"]),
                "sic_assoc_rules": [r for r in with_sic["assoc_rules"]
                                    if touches_sic(r)],
                "sic_tree_paths": [p for p in with_sic["tree_paths"]
                                   if touches_sic(p)]},
        }
        print("basis done:", bname, flush=True)

    Path(args.out_json).write_text(json.dumps(out, indent=1))
    print("DONE")


if __name__ == "__main__":
    main()
