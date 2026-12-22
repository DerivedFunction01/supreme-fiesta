"""Artifact-completeness proofs on fictional fixtures: each
kind passes complete and convicts on each missing face.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.artifact_completeness import CHECKS, main

EXHAUSTION = {
    "surface_id": "fixture-surface",
    "checklist_entries_tested": ["11.R8"],
    "combinations_grid": [{"result": "priced"}, {"result": "empty"}],
    "unpriced_remaining": [],
}
PRICE = {
    "execution_face": {"form": "fixture"},
    "unique_tp": 3,
    "unique_fp": 0,
    "slices": {"pre133": {}, "fas133": {}, "modern": {}},
    "fp_lifecycle_split": {"inactive": 0, "exited_ye": 0},
    "untouched": {"tp": 0, "fp": 0},
    "legs": {"counts": {}, "hit_sets": {}, "scored_readings": {}},
}
REJECTION = {"branches_priced": [{"branch": "a", "price": [1, 0]}]}


class ExhaustionTest(unittest.TestCase):
    def test_complete_and_earned(self):
        findings, earned = CHECKS["exhaustion"](dict(EXHAUSTION))
        self.assertEqual(findings, [])
        self.assertTrue(earned)

    def test_complete_but_not_earned(self):
        a = dict(EXHAUSTION, unpriced_remaining=["form-x"])
        findings, earned = CHECKS["exhaustion"](a)
        self.assertEqual(findings, [])
        self.assertFalse(earned)

    def test_missing_faces_convict(self):
        findings, _ = CHECKS["exhaustion"]({})
        self.assertTrue(any("surface_id" in f for f in findings))
        self.assertTrue(any("unpriced_remaining" in f for f in findings))

    def test_grid_cell_without_result_convicts(self):
        a = dict(EXHAUSTION, combinations_grid=[{"legs": []}])
        findings, _ = CHECKS["exhaustion"](a)
        self.assertTrue(any("without a result" in f for f in findings))


class PriceTest(unittest.TestCase):
    def test_complete_price_passes(self):
        findings, _ = CHECKS["price"](dict(PRICE))
        self.assertEqual(findings, [])

    def test_missing_faces_convict(self):
        findings, _ = CHECKS["price"]({})
        joined = " ".join(findings)
        for needle in (
            "execution_face",
            "unique contribution",
            "era slice face: fas133",
            "lifecycle FP split",
            "untouched-partition",
            "three-legged-test leg",
        ):
            self.assertIn(needle, joined)


class RejectionTest(unittest.TestCase):
    def test_complete_rejection_passes(self):
        findings, _ = CHECKS["rejection"](dict(REJECTION))
        self.assertEqual(findings, [])

    def test_unpriced_branch_convicts(self):
        findings, _ = CHECKS["rejection"]({"branches_priced": [{"branch": "a"}]})
        self.assertTrue(any("without a price" in f for f in findings))

    def test_empty_log_convicts(self):
        findings, _ = CHECKS["rejection"]({})
        self.assertTrue(any("branches_priced" in f for f in findings))


class MainTest(unittest.TestCase):
    def test_main_exit_codes(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.json"
            p.write_text(json.dumps(EXHAUSTION))
            self.assertEqual(main(["exhaustion", str(p)]), 0)
            p.write_text(json.dumps({}))
            self.assertEqual(main(["exhaustion", str(p)]), 2)


if __name__ == "__main__":
    unittest.main()
