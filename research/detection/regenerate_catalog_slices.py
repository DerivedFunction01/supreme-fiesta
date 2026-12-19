"""Refresh the class-module catalog slices FROM the pooled catalog.

LIVE-HOME-ONLY source-refresh tool. Since the Gate 10 cure (F5),
each class module carries its own slice at
detection/classes/<class>/catalog.json and registry.verify() is
slice-internal against detection/catalog-manifest.json; a fresh
clone needs nothing in this script. This tool's only role is in
the live ir99 home, where the pooled cascade-catalog-20261217.json
exists: when the pooled catalog changes, it rewrites each class
module's catalog.json from the pooled file and regenerates the
manifest (counts + canonical slice hashes), so the modules and
the manifest move together.

Usage:
    python3 regenerate_catalog_slices.py [pooled_catalog_path]

Default pooled = <research>/cascade-catalog-20261217.json.
Verify afterwards with: python3 -m detection.registry verify
"""
import json
import pathlib
import sys
from collections import Counter

RESEARCH = pathlib.Path(__file__).resolve().parent.parent
CLASSES = ["ir", "fx", "cp", "cr", "eq", "general"]


def main():
    import hashlib

    pooled_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RESEARCH / "cascade-catalog-20261217.json"
    pooled = json.loads(pooled_path.read_text())
    candidates = pooled["candidates"]
    counts = Counter(c["risk_class"] for c in candidates)
    manifest = {
        "canonicalization": "candidates sorted by candidate_id; json.dumps(sort_keys=True, separators=(',',':')); sha256 over UTF-8 of that string, per class slice",
        "source": "per-class catalog slices re-homed into each class module (catalog.json); pooled cascade-catalog-20261217.json is the live-home refresh source only",
        "total": 0,
        "per_class": {},
    }
    det = pathlib.Path(__file__).resolve().parent
    for name in CLASSES:
        slice_candidates = [c for c in candidates if c["risk_class"] == name]
        doc = {
            "basis": pooled.get("basis"),
            "totals": {"candidates": len(slice_candidates), "by_class": {name: len(slice_candidates)}},
            "candidates": slice_candidates,
        }
        out = det / "classes" / name / "catalog.json"
        out.write_text(json.dumps(doc, indent=1))
        ordered = sorted(slice_candidates, key=lambda c: c["candidate_id"])
        blob = json.dumps(ordered, sort_keys=True, separators=(",", ":"))
        manifest["per_class"][name] = {
            "count": len(slice_candidates),
            "sha256": hashlib.sha256(blob.encode()).hexdigest(),
        }
        manifest["total"] += len(slice_candidates)
        print(f"{name}: {len(slice_candidates)} -> {out}")
    (det / "catalog-manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True))
    print(f"total: {manifest['total']} -> {det / 'catalog-manifest.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
