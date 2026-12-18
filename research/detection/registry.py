"""Entry registry for the detection side.

This file is the single entry point. It registers each risk class
by name; consumers import THIS module, never an individual class
file. Each class is its own module (detection/classes/<name>/)
carrying its own sub-registry, so no class becomes a monolith and
no consumer globs per-class files.

The pooled catalog is a GENERATED VIEW assembled here from the
class modules: the modules are the source of truth, the pooled
shape is derived. During the staged transition the assembled view
is verified set-equal against the pooled source file the executor
loop still reads (cascade-catalog-20261217.json), so
stage_next_batch.py and queue_price3.py keep working at every step
until they are re-pointed at this registry.

Asymmetry is a registry query, not a bespoke harness: coverage()
answers per class x anchor_family x era x lifecycle from the
assembled view, so an under-tested class is visible and can be
staged, priced, and generated against alone (load_class(name))
without loading or touching any other class.
"""
import importlib
import json
import sys
from collections import Counter
from pathlib import Path

CLASS_NAMES = ["ir", "fx", "cp", "cr", "eq", "general"]

_POOLED_SOURCE = Path(__file__).resolve().parent.parent / "cascade-catalog-20261217.json"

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


def verify(pooled_path=None):
    """Set-equality of the assembled view against the pooled source.

    Returns (ok, report). Compares candidate_id sets, per-class
    counts, and full records candidate by candidate.
    """
    pooled = json.loads((pooled_path or _POOLED_SOURCE).read_text())
    pooled_by_id = {c["candidate_id"]: c for c in pooled["candidates"]}
    assembled = catalog()
    asm_by_id = {c["candidate_id"]: c for c in assembled["candidates"]}
    report = {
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
    if cmd == "coverage":
        from detection.coverage_report import main

        return main()
    print(f"usage: python3 -m detection.registry [verify|coverage]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
