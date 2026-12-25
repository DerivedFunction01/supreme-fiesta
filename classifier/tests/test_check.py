"""The test entry's own fixture test: the registry's shape.

Fictional in construction; it asserts the entry's form — every
check is named with its owning step, the Step-1 checks are built,
and a registered check is either a callable or stands unbuilt,
never anything between.
"""

import importlib.util
from pathlib import Path

ENTRY = Path(__file__).resolve().parents[1] / "check.py"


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


def test_step1_checks_built_and_passing():
    entry = _load_entry()
    built = {name: fn for name, step, fn in entry.CHECKS if step == 1}
    assert built, "the Step-1 checks stand registered"
    for name, fn in built.items():
        assert fn is not None, f"{name} is Step 1's own check and is built"
        assert fn() == [], f"{name} passes over the standing apparatus"
