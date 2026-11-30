#!/usr/bin/env python3
"""Tree readings over the stage-store population (lane 03).

Commission (coordinator, 2026-11-29): the register's tree_reading
column reads 'not run' on every row — the tree instrument has
emitted priced paths as candidates (bake-off pass 2, pipeline
combination-plus) but no per-cell reading. This run produces the
reading: per class, the programme's tree form (depth <= 4,
min_samples_leaf 3, fixed seed — the bakeoff_pass2 /
extraction_pipeline form) over the document x leaf firing matrix
(extraction_pipeline.build_hit_matrix over the venue-resident
EFTS hit shards; the pipeline's own builder, reused, not
re-derived), trained on the register's gold rows of that class
whose accessions the matrix covers.

Price before readings: per class, a stratified derivation /
pricing split over the gold filings (the bake-off harness's
split form) prices the tree form — held-out precision / recall
toward ACTIVE_YE and overall accuracy — and that price rides in
every reading's basis. The reading tree is then fit on all gold
rows of the class and read over the stage-store population
(register/stage-readings.csv), tier O first.

Output: a join CSV (cik, fiscal_year, risk_class, tree_reading,
tree_basis) lane 13 merges into stage-readings.csv, plus a JSON
account (per-class prices, training populations, coverage).
Cells whose filing accession the matrix does not cover are not
emitted; they keep 'not run' at the register, with the reason
counted in the coverage account. The run adds a reading column;
it moves no existing number (result preservation).
"""
import argparse
import csv
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import bakeoff_pass2 as bp  # noqa: E402
import extraction_pipeline as ep  # noqa: E402

CLASSES = ["ir", "fx", "cp", "cr", "eq"]
TRAIN_STATES = {"ACTIVE_YE", "INACTIVE", "EXITED_YE"}


def path_conditions(tree, feats, x):
    """Walk one row down the fitted tree; return the traversed
    path as [(leaf_name, fires_bool), ...] in tree order."""
    t = tree.tree_
    node = 0
    conds = []
    while t.children_left[node] != -1:
        f = t.feature[node]
        if x[f] <= t.threshold[node]:
            conds.append((feats[f], False))
            node = t.children_left[node]
        else:
            conds.append((feats[f], True))
            node = t.children_right[node]
    return conds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--stage-csv", required=True)
    ap.add_argument("--accessions", required=True,
                    help="JSON map: \"<cik>_<fy>\" -> accession")
    ap.add_argument("--hits-glob", action="append", default=[])
    ap.add_argument("--cap", type=int, default=10 ** 9)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-csv", required=True)
    args = ap.parse_args()

    t0 = time.time()
    acc_map = json.load(open(args.accessions))
    stage_rows = list(csv.DictReader(open(args.stage_csv)))
    gold = {}
    for r in csv.DictReader(open(args.knowns)):
        if r["state"] in TRAIN_STATES and r.get("accession"):
            gold.setdefault(r["accession"], {})[r["risk_class"]] = r["state"]

    X, docs, leaves, meta = ep.build_hit_matrix(args.hits_glob,
                                                cap=args.cap)
    didx = {d: i for i, d in enumerate(docs)}
    X = X.tocsr()
    wall_matrix = time.time() - t0

    account = {"matrix": {**meta, "docs": len(docs),
                          "leaves": len(leaves)},
               "wall_matrix_s": round(wall_matrix, 1), "classes": {}}
    readings = []
    rng = np.random.default_rng(bp.SEED)
    for cls in CLASSES:
        train = [(a, gold[a][cls]) for a in docs
                 if a in gold and cls in gold[a]]
        if len(train) < 12:
            account["classes"][cls] = {"train_n": len(train),
                                       "skipped": "below minimum"}
            continue
        accs = [a for a, _ in train]
        y = np.array([s for _, s in train])
        F = X[[didx[a] for a in accs]].toarray().astype(np.int8)
        # stratified split (bake-off harness form): price the form
        idx = np.arange(len(accs))
        der, pri = [], []
        for st in sorted(set(y)):
            ii = idx[y == st]
            rng.shuffle(ii)
            half = len(ii) // 2
            der.extend(ii[:half].tolist())
            pri.extend(ii[half:].tolist())
        from sklearn.tree import DecisionTreeClassifier
        price_tree = DecisionTreeClassifier(
            max_depth=4, min_samples_leaf=3, random_state=bp.SEED)
        price_tree.fit(F[der], y[der])
        pred_pri = price_tree.predict(F[pri])
        yt, yp = y[pri], pred_pri
        act = yt == "ACTIVE_YE"
        pred_act = yp == "ACTIVE_YE"
        tp = int((act & pred_act).sum())
        fp = int((~act & pred_act).sum())
        fn = int((act & ~pred_act).sum())
        price = {
            "n_derivation": len(der), "n_pricing": len(pri),
            "accuracy": round(float((yt == yp).mean()), 3),
            "active_precision": round(tp / (tp + fp), 3)
            if tp + fp else None,
            "active_recall": round(tp / (tp + fn), 3)
            if tp + fn else None,
            "active_pricing_firings": tp + fp,
        }
        # reading tree: fit on all gold rows of the class
        tree = DecisionTreeClassifier(
            max_depth=4, min_samples_leaf=3, random_state=bp.SEED)
        tree.fit(F, y)
        basis_price = (f"held-out acc {price['accuracy']}, "
                       f"ACTIVE_YE P {price['active_precision']} / "
                       f"R {price['active_recall']} on "
                       f"{price['n_pricing']} priced rows")
        account["classes"][cls] = {"train_n": len(train),
                                   "states": {s: int((y == s).sum())
                                              for s in sorted(set(y))},
                                   "price": price}
        cells = [r for r in stage_rows if r["risk_class"] == cls]
        n_read = 0
        for r in cells:
            a = acc_map.get(f"{r['cik']}_{r['fiscal_year']}")
            if not a or a not in didx:
                continue
            x = X[didx[a]].toarray()[0].astype(np.int8)
            state = str(tree.predict([x])[0])
            conds = path_conditions(tree, leaves, x)
            path = " & ".join(f"{n}={'1' if f else '0'}"
                               for n, f in conds)
            basis = (f"tree d<=4 over leaf-firing matrix; trained "
                     f"on {len(train)} gold {cls} rows; {basis_price}; "
                     f"path: {path}")
            readings.append({
                "cik": r["cik"], "fiscal_year": r["fiscal_year"],
                "risk_class": cls, "tree_reading": state,
                "tree_basis": basis, "tier": r["tier"],
                "stage_state": r["stage_state"]})
            n_read += 1
        account["classes"][cls]["stage_cells"] = len(cells)
        account["classes"][cls]["stage_cells_read"] = n_read

    tier_rank = {"O": 0, "S": 1, "D": 2}
    readings.sort(key=lambda r: (tier_rank.get(r["tier"], 3),
                                 int(r["fiscal_year"]), int(r["cik"]),
                                 r["risk_class"]))
    agree = sum(1 for r in readings
                if r["tree_reading"] == r["stage_state"])
    account["readings"] = len(readings)
    account["stage_cells_total"] = len(stage_rows)
    account["tree_stage_agreement"] = (
        round(agree / len(readings), 3) if readings else None)
    account["wall_total_s"] = round(time.time() - t0, 1)

    with open(args.out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=[
            "cik", "fiscal_year", "risk_class", "tree_reading",
            "tree_basis"])
        w.writeheader()
        for r in readings:
            w.writerow({k: r[k] for k in
                        ("cik", "fiscal_year", "risk_class",
                         "tree_reading", "tree_basis")})
    with open(args.out_json, "w") as fh:
        json.dump({"account": account, "readings": readings},
                  fh, indent=1, sort_keys=True)
    print(json.dumps(account, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
