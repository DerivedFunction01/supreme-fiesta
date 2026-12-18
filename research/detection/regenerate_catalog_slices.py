#!/usr/bin/env python3
"""Regenerate the per-class catalog slices from a pooled catalog.

The per-class JSON slices under catalog/by-class/ are regenerable
data and are deliberately not synced; this script rebuilds them
from the pooled catalog file (the detection modules' data source).

Usage:
    python3 regenerate_catalog_slices.py [pooled_catalog_path] [out_dir]

Defaults: pooled = <research>/cascade-catalog-20261217.json,
out_dir = <research>/catalog/by-class/. Each slice preserves the
pooled shape {basis, totals, candidates} filtered by risk_class.
Verify afterwards with catalog/by-class/verify_partition.py.
"""
import json
import pathlib
import sys
from collections import Counter

RESEARCH = pathlib.Path(__file__).resolve().parents[1]
CLASSES = ["ir", "fx", "cp", "cr", "eq", "general"]


def main():
    pooled_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RESEARCH / "cascade-catalog-20261217.json"
    out_dir = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else RESEARCH / "catalog" / "by-class"
    pooled = json.loads(pooled_path.read_text())
    candidates = pooled["candidates"]
    out_dir.mkdir(parents=True, exist_ok=True)
    counts = Counter(c["risk_class"] for c in candidates)
    for name in CLASSES:
        slice_candidates = [c for c in candidates if c["risk_class"] == name]
        doc = {
            "basis": pooled.get("basis"),
            "totals": {"candidates": len(slice_candidates), "by_class": {name: len(slice_candidates)}},
            "candidates": slice_candidates,
        }
        (out_dir / f"catalog_{name}.json").write_text(json.dumps(doc, indent=1))
        print(f"{name}: {len(slice_candidates)}")
    print(f"total: {sum(counts.values())} -> {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
