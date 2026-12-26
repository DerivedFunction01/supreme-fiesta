"""Regression tests for Round 67 cp-prose and gen-prose UNSPLIT_MENTION leaf bindings."""

import json
from pathlib import Path
import unittest

FORMS_DIR = Path(__file__).resolve().parent.parent / "forms"

TARGET_SAMPLES = [
    (
        "cp-prose-c4-permission.json",
        "Under our charter, we are permitted to use a commodity derivative to manage costs.",
        "The board approved routine office lease renewals across regional branches.",
    ),
    (
        "cp-prose-c5-programme-without-use.json",
        "The company maintains a commodity hedging program overseen by treasury.",
        "The software engineering team launched an internal mentorship schedule.",
    ),
    (
        "cp-prose-c6-potential-only.json",
        "In future periods, management could enter into commodity contracts.",
        "Quarterly revenues rose following stronger retail foot traffic.",
    ),
    (
        "cp-prose-c7-hypothetical-routine.json",
        "A hypothetical ten percent shift in commodity pricing is summarized below.",
        "Employee headcount remained stable throughout the fiscal year.",
    ),
    (
        "cp-prose-c8-policy-mechanics-false-friend.json",
        "Our commodity risk policy requires annual review by the audit committee.",
        "Capital expenditures focused on upgrading warehouse automation lines.",
    ),
    (
        "cp-prose-d1-policy-mitigation.json",
        "The committee oversees commodity risk management across operating segments.",
        "Legal proceedings are disclosed in the contingencies footnote.",
    ),
    (
        "gen-prose-d4-no-trading-trap.json",
        "These derivative instruments are held for non-trading purposes only.",
        "Depreciation expense is recorded on a straight-line basis.",
    ),
    (
        "gen-prose-h3-definition-reference.json",
        "Capitalized terms shall mean the definitions as defined in the credit agreement.",
        "Cash and cash equivalents totaled fifteen million at year end.",
    ),
]


def _matches_leaf(leaf, text):
    lowered = text.lower()
    legs = leaf.get("legs") or []
    or_series = leaf.get("or_series") or []
    legs_ok = all(leg["phrase"].lower() in lowered for leg in legs if "phrase" in leg)
    or_ok = (not or_series) or any(term.lower() in lowered for term in or_series)
    return legs_ok and or_ok


class TestR67CpGenProseBindings(unittest.TestCase):
    def test_all_eight_forms_bound_loose_and_unpriced(self):
        for filename, positive, negative in TARGET_SAMPLES:
            data = json.loads((FORMS_DIR / filename).read_text(encoding="utf-8"))
            self.assertEqual(data.get("status"), "loose", filename)
            self.assertEqual(data.get("state_claim"), "UNSPLIT_MENTION", filename)
            self.assertEqual(data.get("price"), {}, filename)
            leaf = (data.get("pattern") or {}).get("leaf")
            self.assertIsInstance(leaf, dict, f"missing leaf in {filename}")
            self.assertIn("legs", leaf, filename)
            self.assertIn("or_series", leaf, filename)
            self.assertIn("sentence", leaf, filename)
            self.assertTrue(_matches_leaf(leaf, positive), f"positive missed: {filename}")
            self.assertFalse(_matches_leaf(leaf, negative), f"negative hit: {filename}")


if __name__ == "__main__":
    unittest.main()
