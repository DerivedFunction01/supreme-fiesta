"""Entry registry for the detection side: the single entry point.

Consumers import this module, never an individual class file; each
class is its own module carrying its own sub-registry, and the
pooled catalog is a generated view assembled here from them.
"""
import hashlib
import importlib
import json
import sys
from collections import Counter
from pathlib import Path

CLASS_NAMES = ["ir", "fx", "cp", "cr", "eq", "general"]

_SELF = Path(__file__).resolve()
_HERE = _SELF.parent
_POOLED_SOURCE = _HERE.parent / "cascade-catalog-20261217.json"
_MANIFEST = _HERE / "catalog-manifest.json"


def _slice_hash(candidates):
    """Canonical slice hash, as defined in catalog-manifest.json."""
    ordered = sorted(candidates, key=lambda c: c["candidate_id"])
    blob = json.dumps(ordered, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()

_cache = {}


def classes():
    """Registered risk-class names, in registration order."""
    return list(CLASS_NAMES)


def load_class(name):
    """Load one class module by name, independently of the others."""
    if name not in CLASS_NAMES:
        raise KeyError(f"unregistered risk class: {name}")
    if name not in _cache:
        _cache[name] = importlib.import_module(f"detection.classes.{name}")
    return _cache[name]


def catalog():
    """Assemble the pooled catalog view from the class modules."""
    candidates = []
    for name in CLASS_NAMES:
        candidates.extend(load_class(name).candidates())
    return {
        "basis": "generated view assembled by detection.registry from class modules",
        "totals": {
            "candidates": len(candidates),
            "by_class": dict(Counter(c["risk_class"] for c in candidates)),
        },
        "candidates": candidates,
    }


def coverage():
    """Per-class coverage accounting, keyed by class name.

    Each entry carries totals plus anchor_family, era, and
    lifecycle breakdowns from that class module alone.
    """
    return {name: load_class(name).coverage() for name in CLASS_NAMES}


def verify():
    """Slice-internal self-containment check (the default verify).
    Asserts per-class counts, slice hashes, candidate_id uniqueness,
    and the recorded total against the manifest. Returns (ok, report).
    """
    manifest = json.loads(_MANIFEST.read_text())
    assembled = catalog()
    cands = assembled["candidates"]
    ids = [c["candidate_id"] for c in cands]
    per_class = {}
    ok = True
    for name in CLASS_NAMES:
        slice_cands = load_class(name).candidates()
        entry = manifest["per_class"][name]
        match = (
            len(slice_cands) == entry["count"]
            and _slice_hash(slice_cands) == entry["sha256"]
        )
        per_class[name] = {
            "count": len(slice_cands),
            "manifest_count": entry["count"],
            "hash_match": _slice_hash(slice_cands) == entry["sha256"],
        }
        ok = ok and match
    report = {
        "mode": "slice-internal",
        "assembled_total": len(cands),
        "manifest_total": manifest["total"],
        "unique_ids": len(set(ids)),
        "ids_unique": len(set(ids)) == len(ids),
        "per_class": per_class,
    }
    report["ok"] = bool(
        ok
        and report["ids_unique"]
        and report["assembled_total"] == report["manifest_total"]
    )
    return report["ok"], report


def verify_against_pooled(pooled_path=None):
    """Optional live-home cross-check against the pooled catalog.
    Set-equality of the assembled view against the pooled source file;
    only meaningful where that file exists. Returns (ok, report).
    """
    pooled = json.loads((pooled_path or _POOLED_SOURCE).read_text())
    pooled_by_id = {c["candidate_id"]: c for c in pooled["candidates"]}
    assembled = catalog()
    asm_by_id = {c["candidate_id"]: c for c in assembled["candidates"]}
    report = {
        "mode": "against-pooled",
        "pooled_total": len(pooled_by_id),
        "assembled_total": len(asm_by_id),
        "per_class": dict(Counter(c["risk_class"] for c in assembled["candidates"])),
        "ids_equal": set(pooled_by_id) == set(asm_by_id),
        "records_equal": pooled_by_id == asm_by_id,
    }
    report["ok"] = (
        report["ids_equal"]
        and report["records_equal"]
        and report["pooled_total"] == report["assembled_total"]
    )
    return report["ok"], report


def _main(argv):
    cmd = argv[1] if len(argv) > 1 else "verify"
    if cmd == "verify":
        ok, report = verify()
        print(json.dumps(report, indent=2, sort_keys=True))
        print("VERIFY:", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    if cmd == "verify-pooled":
        ok, report = verify_against_pooled()
        print(json.dumps(report, indent=2, sort_keys=True))
        print("VERIFY-POOLED:", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    if cmd == "coverage":
        from detection.coverage_report import main

        return main()
    print(f"usage: python3 -m detection.registry [verify|verify-pooled|coverage]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
