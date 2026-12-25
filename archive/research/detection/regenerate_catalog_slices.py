"""Refresh the class-module catalog slices from the pooled catalog.

Live-home-only source-refresh tool: it rewrites each class
module's catalog.json from the pooled file and regenerates the
manifest (counts plus canonical slice hashes) with them.
"""
import json
import os
import pathlib
import sys
from collections import Counter

_SELF = pathlib.Path(__file__).resolve()
_HERE = _SELF.parent
RESEARCH = _HERE.parent
CLASSES = ["ir", "fx", "cp", "cr", "eq", "general"]


def _atomic_write_json(path, text):
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, path)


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
    det = _HERE
    for name in CLASSES:
        slice_candidates = [c for c in candidates if c["risk_class"] == name]
        doc = {
            "basis": pooled.get("basis"),
            "totals": {"candidates": len(slice_candidates), "by_class": {name: len(slice_candidates)}},
            "candidates": slice_candidates,
        }
        out = det / "classes" / name / "catalog.json"
        _atomic_write_json(out, json.dumps(doc, indent=1))
        ordered = sorted(slice_candidates, key=lambda c: c["candidate_id"])
        blob = json.dumps(ordered, sort_keys=True, separators=(",", ":"))
        manifest["per_class"][name] = {
            "count": len(slice_candidates),
            "sha256": hashlib.sha256(blob.encode()).hexdigest(),
        }
        manifest["total"] += len(slice_candidates)
        print(f"{name}: {len(slice_candidates)} -> {out}")
    _atomic_write_json(det / "catalog-manifest.json", json.dumps(manifest, indent=1, sort_keys=True))
    print(f"total: {manifest['total']} -> {det / 'catalog-manifest.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
