"""Tests for classifier.check registry shape and scanner manifest.

Fictional in construction."""

import importlib.util
from pathlib import Path

from classifier.scanners.registry import ALL_SCANNERS

ENTRY = Path(__file__).resolve().parents[1] / "check.py"

REQUIRED_SCANNERS = frozenset(
    {
        "denylist",
        "literal",
        "live_specifics",
        "negation_semantics",
        "cross_class",
        "auditor_rules",
    }
)


def _load_entry():
    spec = importlib.util.spec_from_file_location("classifier_check", ENTRY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_registry_shape():
    entry = _load_entry()
    names = [name for name, _, _ in entry.CHECKS]
    assert len(names) == len(set(names)), "check names are unique"
    for name, step, fn in entry.CHECKS:
        assert isinstance(name, str) and name
        assert isinstance(step, int) and step >= 1
        assert fn is None or callable(fn)


def test_all_scanners_manifest_and_autodiscovery():
    entry = _load_entry()
    check_names = {name for name, _, _ in entry.CHECKS}
    scanner_names = {s.name for s in ALL_SCANNERS}
    assert len(ALL_SCANNERS) >= 15, f"expected >= 15 scanners, got {len(ALL_SCANNERS)}"
    missing = REQUIRED_SCANNERS - scanner_names
    assert not missing, f"missing required scanners: {sorted(missing)}"
    for s in ALL_SCANNERS:
        expected = f"policy-{s.name.replace('_', '-')}"
        assert expected in check_names, f"scanner {s.name} not auto-discovered in CHECKS"
    assert "reference-resolution" in check_names
