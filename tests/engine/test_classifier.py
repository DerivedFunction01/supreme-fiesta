"""The A7 classifier: era table, accession normalization, and a
scoring smoke over synthetic hits against the landed bundle.

Synthetic accessions only; the only program data touched is the
bundle's own landed files under
derivative_user/engine/families/classifier_bundle/.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from derivative_user.engine.families.classifier import (
    CLASSES,
    era_of,
    load_bundle,
    norm_acc,
    score,
)

BUNDLE_DIR = (
    Path(__file__).resolve().parent.parent.parent
    / "derivative_user"
    / "engine"
    / "families"
    / "classifier_bundle"
)


class EraOfTest(unittest.TestCase):
    def test_boundaries(self) -> None:
        cases = {
            1995: "pre2001",
            2000: "pre2001",
            2001: "fas133",
            2008: "fas133",
            2009: "fas161",
            2012: "fas161",
            2013: "offsetting",
            2018: "offsetting",
            2019: "asu",
            2025: "asu",
        }
        for fy, era in cases.items():
            self.assertEqual(era_of(fy), era, f"fy={fy}")

    def test_norm_acc(self) -> None:
        self.assertEqual(norm_acc("synth0001-20-000001"), "synth000120000001")
        self.assertEqual(norm_acc(" synth000120000001 "), "synth000120000001")
        self.assertEqual(norm_acc(""), "")


class BundleSmokeTest(unittest.TestCase):
    def test_score_synthetic_hits(self) -> None:
        bundle = load_bundle(BUNDLE_DIR)
        self.assertEqual(len(bundle.leaves), 224)
        self.assertEqual(
            bundle.manifest["winner_per_class"]["cp"],
            bundle.models["cp"]["arm"],
        )
        leaves = bundle.leaves
        fiscal_years = {
            "synth0001": 1999,
            "synth0002": 2010,
            "synth0003": 2021,
        }
        hits = [
            {"adsh": "synth-0001", "leaf": leaves[0]},
            {"adsh": "synth-0001", "leaf": leaves[1]},
            {"adsh": "synth0002", "leaf": leaves[1]},
            {"adsh": "synth0002", "leaf": leaves[2]},
            {"adsh": "synth0002", "leaf": "not-a-bundle-leaf"},
            {"adsh": "unknown-acc", "leaf": leaves[0]},
        ]
        rows = score(bundle, hits, fiscal_years)
        self.assertEqual(len(rows), len(fiscal_years) * len(CLASSES))
        per_acc: dict[str, set[str]] = {}
        for acc, fy, cls, prob in rows:
            per_acc.setdefault(acc, set()).add(cls)
            self.assertEqual(fy, fiscal_years[acc])
            self.assertGreaterEqual(prob, 0.0)
            self.assertLessEqual(prob, 1.0)
        self.assertEqual(set(per_acc), set(fiscal_years))
        for classes in per_acc.values():
            self.assertEqual(classes, set(CLASSES))
        # Deterministic: scoring again gives identical rows.
        self.assertEqual(rows, score(bundle, hits, fiscal_years))


if __name__ == "__main__":
    unittest.main()
