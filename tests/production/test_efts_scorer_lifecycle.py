"""Unit tests for EFTSIndex HitSet lifecycle, density, boilerplate, and anti-regression invariants."""

import pathlib
import re
import unittest

from production.efts_pure_rules import RULES_BY_CLASS
from production.efts_pure_scorer import (
    EFTSIndex,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)


def _make_synthetic_index(docs_tokens):
    idx = EFTSIndex.__new__(EFTSIndex)
    idx.meta = [
        {"cik": 1000 + i * 2, "fy": fy} for i, (fy, _) in enumerate(docs_tokens)
    ]
    idx.n_docs = len(docs_tokens)
    idx.inv_docs = {}
    idx.inv_pos = {}
    idx._doc_map_cache = {}
    idx.fy_strs = [str(m["fy"]) for m in idx.meta]
    idx.fy_m1_strs = [str(m["fy"] - 1) for m in idx.meta]
    idx.fy_p1_strs = [str(m["fy"] + 1) for m in idx.meta]
    idx.sent_ends = None
    for d, (_, toks) in enumerate(docs_tokens):
        per_tok = {}
        for pos, tok in enumerate(toks):
            per_tok.setdefault(tok.lower(), []).append(pos)
        for tok, plist in per_tok.items():
            idx.inv_docs.setdefault(tok, []).append(d)
            idx.inv_pos.setdefault(tok, []).append(plist)
    return idx


class TestEFTSScorerLifecycle(unittest.TestCase):
    def test_count_primary_leg_ep_before_en(self):
        docs = [
            (
                2020,
                ["fair", "value", "and", "fair", "value", "credit", "default", "2020"],
            ),
            (
                2020,
                [
                    "fair",
                    "value",
                    "credit",
                    "default",
                    "fair",
                    "value",
                    "credit",
                    "default",
                    "2020",
                ],
            ),
        ]
        idx = _make_synthetic_index(docs)
        q = EFTSQuery(
            (EPhrase("fair value"), ENear("credit", "default", 2), EToken("{fy}"))
        )
        cnts = idx.count_primary_leg(q, {0, 1})
        self.assertEqual(cnts[0], 1)
        self.assertEqual(cnts[1], 2)

    def test_bp_hs_and_s_unstated(self):
        docs = [
            (2020, ["sensitivity", "analysis", "for", "market", "risk", "2020"]),
            (2020, ["interest", "rate", "swaps", "notional", "2020"]),
            (2020, ["unrelated", "revenue", "disclosure", "2020"]),
        ]
        idx = _make_synthetic_index(docs)
        bp = idx.eval_bp_hs()
        self.assertEqual(bp, {0})
        counts_cache = idx.compute_class_counts()
        s_unstated = idx.eval_s_unstated(counts_cache=counts_cache)
        self.assertEqual(s_unstated, {0, 2})

    def test_lifecycle_states_and_score_class_rules(self):
        docs = [
            (
                2020,
                [
                    "sensitivity",
                    "analysis",
                    "market",
                    "risk",
                    "commodity",
                    "swap",
                    "2020",
                ],
            ),
            (
                2003,
                [
                    "sensitivity",
                    "analysis",
                    "market",
                    "risk",
                    "commodity",
                    "swap",
                    "2003",
                ],
            ),
            (
                2020,
                [
                    "sensitivity",
                    "analysis",
                    "market",
                    "risk",
                    "commodity",
                    "futures",
                    "notional",
                    "2020",
                ],
            ),
            (
                2020,
                [
                    "normal",
                    "purchases",
                    "normal",
                    "sales",
                    "commodity",
                    "futures",
                    "2020",
                ],
            ),
        ]
        idx = _make_synthetic_index(docs)
        r_std = EFTSRule(
            "r_std",
            "cp",
            EFTSQuery((ENear("commodity", "swap", 2), EToken("{fy}"))),
            tier="standard",
        )
        r_str = EFTSRule(
            "r_str",
            "cp",
            EFTSQuery(
                (ENear("commodity", "futures", 2), EToken("notional"), EToken("{fy}"))
            ),
            tier="strong",
        )
        pred = idx.score_class_rules("cp", [r_std, r_str])
        self.assertNotIn(0, pred)
        self.assertIn(1, pred)
        self.assertIn(2, pred)
        _, s_nonuse, s_active = idx.eval_lifecycle_states("cp")
        self.assertIn(3, s_nonuse)
        self.assertNotIn(3, s_active)

    def test_anti_regression_invariants(self):
        prod_dir = pathlib.Path(__file__).resolve().parents[2] / "production"
        for fname in ("efts_pure_scorer.py", "efts_pure_rules.py"):
            txt = (prod_dir / fname).read_text()
            pat = re.compile(r"^\s*(import\s+re|from\s+re\s+import)\b", re.M)
            self.assertIsNone(pat.search(txt), f"runtime re in {fname}")
        for rc, rules in RULES_BY_CLASS.items():
            for r in rules:
                self.assertFalse(
                    r.min_hits == 1 and len(r.neg) == 0 and len(r.sent_neg) == 0,
                    f"mh=1/nq=0: {rc}:{r.rule_id}",
                )
                if r.min_hits > 1:
                    seen_ep = False
                    for leg in r.pos.legs:
                        if isinstance(leg, EPhrase):
                            seen_ep = True
                        elif (
                            isinstance(leg, ENear)
                            and not leg.left.startswith("{fy")
                            and not leg.right.startswith("{fy")
                        ):
                            self.assertFalse(seen_ep, f"[EP<EN!]: {rc}:{r.rule_id}")

    def test_five_tier_survival_and_ex13_routing(self):
        docs = [
            (2020, ["asc", "815", "interest", "rate", "swap", "2020"]),
            (2020, ["asc", "815", "interest", "rate", "swap", "2020"]),
            (2020, ["nil", "notional", "interest", "rate", "swap", "2020"]),
            (2008, ["incorp", "sic", "interest", "rate", "swap", "2008"]),
        ]
        idx = _make_synthetic_index(docs)
        r_t3 = EFTSRule(
            "r_t3",
            "ir",
            EFTSQuery((ENear("interest", "rate", 2), EToken("swap"), EToken("{fy}"))),
            tier="tier3",
        )
        r_t15 = EFTSRule(
            "r_t15",
            "ir",
            EFTSQuery((ENear("interest", "rate", 2), EToken("swap"), EToken("{fy}"))),
            tier="tier1_5",
        )
        # tier3 alone on 2020 doc is gated by std_quorum < 2
        pred_t3 = idx.score_class_rules("ir", [r_t3])
        self.assertNotIn(0, pred_t3)
        # EX-13 routing rescues doc 3 (<=2010 incorp+sic)
        self.assertIn(3, pred_t3)
        # tier1_5 survives bp_hs (asc 815)
        pred_t15 = idx.score_class_rules("ir", [r_t15])
        self.assertIn(0, pred_t15)
        # S_zero catches nil notional on doc 2
        s_zero, _, _ = idx.eval_lifecycle_states("ir")
        self.assertIn(2, s_zero)


if __name__ == "__main__":
    unittest.main()
