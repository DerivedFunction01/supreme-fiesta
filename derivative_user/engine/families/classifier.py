"""The A7 classifier: persisted per-class arms over leaf indicators.

Scores (accession, class) pairs with the winning arm per class,
persisted as a content-named bundle under classifier_bundle/ (the
manifest, BUNDLE.json, names the artifact and the winner per class;
a refit lands a new content-named artifact, never a rewrite).

Features are binary leaf indicators over the bundle's leaf order
plus an era one-hot (era_of over the accession's fiscal year); the
pooled_gbdt arm adds a class one-hot. The per-arm predict paths —
logreg_era, perclass_gbdt, pooled_gbdt, perera_gbdt, and the
shrunk_gbdt_k{K} blends — are the export scorer's, unchanged.

The library form is load_bundle + score; the CLI mirrors the
standalone scorer's flags:

    python -m derivative_user.engine.families.classifier --module DIR --hits FILE
        --fy-csv FILE --out FILE.csv
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import pickle
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy import sparse

from derivative_user.foundation.hashing import file_sha256

CLASSES = ("ir", "fx", "cp", "cr", "eq")
ERAS = ("pre2001", "fas133", "fas161", "offsetting", "asu")


def era_of(fy: int) -> str:
    """The era a fiscal year falls in."""
    if fy <= 2000:
        return "pre2001"
    if fy <= 2008:
        return "fas133"
    if fy <= 2012:
        return "fas161"
    if fy <= 2018:
        return "offsetting"
    return "asu"


def norm_acc(raw: str) -> str:
    """An accession number with dashes removed."""
    return (raw or "").replace("-", "").strip()


@dataclass(frozen=True)
class Bundle:
    """A loaded classifier bundle: leaves, spec, manifest, models."""

    leaves: list[str]
    spec: dict[str, Any]
    manifest: dict[str, Any]
    models: dict[str, Any]


def load_bundle(bundle_dir: str | Path) -> Bundle:
    """Load the bundle in `bundle_dir`, verifying the artifact's
    sha256 against the manifest before unpickling it."""
    mdir = Path(bundle_dir)
    manifest = json.loads((mdir / "BUNDLE.json").read_text(encoding="utf-8"))
    leaves = json.loads((mdir / "leaves.json").read_text(encoding="utf-8"))
    spec = json.loads((mdir / "spec.json").read_text(encoding="utf-8"))
    artifact = mdir / manifest["artifact"]
    digest = file_sha256(artifact)
    if digest != manifest["artifact_sha256"]:
        raise ValueError(
            f"bundle artifact {artifact.name} sha256 {digest} "
            f"!= manifest {manifest['artifact_sha256']}"
        )
    with artifact.open("rb") as fh:
        models = pickle.load(fh)  # the hash-verified bundle artifact
    return Bundle(leaves=leaves, spec=spec, manifest=manifest, models=models)


def _predict_class(
    entry: Mapping[str, Any],
    class_index: int,
    x: sparse.csr_matrix,
    x_ind: sparse.csr_matrix,
    eras_idx: np.ndarray,
) -> np.ndarray:
    """One class's probabilities under its persisted arm.

    The predict calls densify their input: the persisted
    HistGradientBoosting arms refuse sparse matrices under current
    scikit-learn. The feature values are predict.py's, unchanged —
    only the representation handed to the model differs.
    """
    arm = entry["arm"]
    dense = x.toarray()
    if arm in ("logreg_era", "perclass_gbdt"):
        return entry["model"].predict_proba(dense)[:, 1]
    if arm == "pooled_gbdt":
        oh = np.zeros((x.shape[0], len(CLASSES)), dtype=np.float32)
        oh[:, class_index] = 1.0
        return entry["model"].predict_proba(np.hstack([dense, oh]))[:, 1]
    dense_ind = x_ind.toarray()
    per_era = entry["perclass"].predict_proba(dense)[:, 1].copy()
    blended = per_era.copy()
    for era, branch in entry["branches"].items():
        mask = eras_idx == era
        if mask.any():
            blended[mask] = branch.predict_proba(dense_ind[mask])[:, 1]
    if arm == "perera_gbdt":
        return blended
    # shrunk_gbdt_k{K}: shrink the per-era blend toward the pooled
    # per-class model by era support.
    k = int(arm.rsplit("_k", 1)[1])
    support = entry["train_support"]
    weights = np.array([support[int(e)] / (support[int(e)] + k) for e in eras_idx])
    return weights * blended + (1 - weights) * per_era


def score(
    bundle: Bundle,
    hits: Iterable[Mapping[str, Any]],
    fiscal_years: Mapping[str, int],
) -> list[tuple[str, int, str, float]]:
    """Score every (accession, class) in `fiscal_years`.

    `hits` rows carry "adsh" and "leaf"; `fiscal_years` maps
    normalized accession -> fiscal year. Rows come back in the
    export scorer's order: per class (CLASSES order), accessions
    sorted, as (adsh, fiscal_year, class, prob_active).
    """
    fy = {norm_acc(acc): int(year) for acc, year in fiscal_years.items()}
    leaf_idx = {leaf: i for i, leaf in enumerate(bundle.leaves)}
    fired: dict[str, set[str]] = {}
    for row in hits:
        acc = norm_acc(str(row["adsh"]))
        if acc in fy:
            fired.setdefault(acc, set()).add(str(row["leaf"]))
    accs = sorted(fy)
    rows_i: list[int] = []
    cols_i: list[int] = []
    for i, acc in enumerate(accs):
        for leaf in fired.get(acc, ()):
            j = leaf_idx.get(leaf)
            if j is not None:
                rows_i.append(i)
                cols_i.append(j)
    x_ind = sparse.csr_matrix(
        (np.ones(len(rows_i), dtype=np.float32), (rows_i, cols_i)),
        shape=(len(accs), len(bundle.leaves)),
    )
    era_rows = np.zeros((len(accs), len(ERAS)), dtype=np.float32)
    eras_idx = np.zeros(len(accs), dtype=int)
    for i, acc in enumerate(accs):
        eras_idx[i] = ERAS.index(era_of(fy[acc]))
        era_rows[i, eras_idx[i]] = 1.0
    x = sparse.hstack([x_ind, sparse.csr_matrix(era_rows)]).tocsr()

    out: list[tuple[str, int, str, float]] = []
    for ci, cls in enumerate(CLASSES):
        probs = _predict_class(bundle.models[cls], ci, x, x_ind, eras_idx)
        out.extend((acc, fy[acc], cls, float(probs[i])) for i, acc in enumerate(accs))
    return out


def main(argv: list[str] | None = None) -> None:
    """The standalone scorer's job: hits JSONL + fiscal-year CSV
    in, scores CSV out."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", required=True, help="the bundle directory")
    parser.add_argument("--hits", required=True, help="hits JSONL (optionally .gz)")
    parser.add_argument("--fy-csv", required=True, help="CSV with adsh,fiscal_year")
    parser.add_argument("--out", required=True, help="output CSV path")
    args = parser.parse_args(argv)

    bundle = load_bundle(args.module)
    fy: dict[str, int] = {}
    with open(args.fy_csv, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            fy[norm_acc(row["adsh"])] = int(row["fiscal_year"])
    opener = gzip.open if args.hits.endswith(".gz") else open
    hits: list[dict[str, Any]] = []
    with opener(args.hits, "rt", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                hits.append(json.loads(line))
    rows = score(bundle, hits, fy)
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["adsh", "fiscal_year", "class", "prob_active"])
        for acc, year, cls, prob in rows:
            writer.writerow([acc, year, cls, f"{prob:.6f}"])
    print("wrote", args.out)


if __name__ == "__main__":
    main()
