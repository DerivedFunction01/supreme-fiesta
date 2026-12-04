"""Gate proof for the vendored families/battery.py (Phase B, battery lane).

Mirrors finalized's tests/test_families.py BatteryTest, loading the
vendored module by file path: the package __init__ re-exports all
seven families and resolves only on the Phase B union tree, where the
sibling lanes' modules land alongside this one.
"""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_vendored():
    spec = importlib.util.spec_from_file_location(
        "vendored_battery", ROOT / "families" / "battery.py"
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclass resolution needs the entry
    spec.loader.exec_module(mod)
    return mod


class VendoredBatteryTest(unittest.TestCase):
    def test_load_and_run(self) -> None:
        battery = _load_vendored()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "battery.json"
            path.write_text(
                json.dumps(
                    {
                        "cases": [
                            {"name": "c1", "input": 2, "expected": 4},
                            {"name": "c2", "input": 3, "expected": 9},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            cases = battery.load_battery(path)
            results = battery.run_battery(cases, lambda x: x * x)
            self.assertTrue(all(r.passed for r in results))
            self.assertEqual([c.name for c in cases], ["c1", "c2"])

    def test_bare_list_shape(self) -> None:
        battery = _load_vendored()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "battery.json"
            path.write_text(
                json.dumps([{"name": "only", "input": 5, "expected": 25}]),
                encoding="utf-8",
            )
            cases = battery.load_battery(path)
            self.assertEqual(len(cases), 1)
            self.assertEqual(cases[0].expected, 25)


if __name__ == "__main__":
    unittest.main()
