"""Entry registry for the detection side.

This file is the single entry point. It registers each risk class
by name; consumers import THIS module, never an individual class
file. Each class is its own module (detection/classes/<name>/)
carrying its own sub-registry, so no class becomes a monolith and
no consumer globs per-class files.

The pooled catalog is a GENERATED VIEW assembled here from the
class modules: the modules are the source of truth, the pooled
shape is derived. verify() is slice-internal (Gate 10 cure): it
assembles the catalog from the class modules' own catalog.json
slices and checks per-class counts and slice hashes against
catalog-manifest.json inside this package; it never reads the
pooled catalog file, so a fresh clone verifies standalone. The
pooled file the executor loop still reads
(cascade-catalog-20261217.json) is cross-checked only by the
optional verify_against_pooled(), in the live home where it
exists.

Asymmetry is a registry query, not a bespoke harness: coverage()
answers per class x anchor_family x era x lifecycle from the
assembled view, so an under-tested class is visible and can be
staged, priced, and generated against alone (load_class(name))
without loading or touching any other class.
"""
import hashlib
import importlib
import json
import sys
from collections import Counter
from pathlib import Path

CLASS_NAMES = ["ir", "fx", "cp", "cr", "eq", "general"]

_POOLED_SOURCE = Path(__file__).resolve().parent.parent / "cascade-catalog-20261217.json"
_MANIFEST = Path(__file__).resolve().parent / "catalog-manifest.json"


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

    Each entry: total candidates plus breakdowns by anchor_family,
    era, and lifecycle, computed by that class module alone.
    """
    return {name: load_class(name).coverage() for name in CLASS_NAMES}


def verify():
    """Slice-internal self-containment check (the default verify).

    Assembles the catalog from the class modules' own data and
    asserts, against catalog-manifest.json: per-class counts,
    per-class slice hashes, candidate_id uniqueness across
    classes, and the recorded total. Reads no pooled catalog
    file and nothing outside this package, so it passes in a
    fresh clone / git-archive tree in isolation.
    Returns (ok, report).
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

    Set-equality of the assembled view against the pooled source
    file (candidate_id sets, per-class counts, full records).
    Only meaningful where the pooled file exists (the live ir99
    home); not part of the self-contained verify path.
    Returns (ok, report).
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
