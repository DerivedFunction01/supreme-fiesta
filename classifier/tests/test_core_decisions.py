"""The core's fixture test: the Step-5 check built and passing,
and the registry fully built at the core's close.

Fictional in construction; it asserts the entry's form — the
core-fixture-decisions check is built over the core's fixture
filings, and no registered check stands unbuilt.
"""

import importlib.util
from pathlib import Path

ENTRY = Path(__file__).resolve().parents[1] / "check.py"


def _load_entry():
    spec = importlib.util.spec_from_file_location("classifier_check", ENTRY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_registry_fully_built():
    entry = _load_entry()
    for name, step, fn in entry.CHECKS:
        assert fn is not None, f"{name} (step {step}) stands unbuilt"


def test_core_fixture_decisions_passing():
    entry = _load_entry()
    built = {name: fn for name, step, fn in entry.CHECKS if step == 5}
    assert built, "the Step-5 check stands registered"
    for name, fn in built.items():
        assert fn() == [], f"{name} passes over the fixture filings"
