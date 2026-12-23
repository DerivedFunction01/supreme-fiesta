"""Unit tests for dynamic {fy}/{fy_m1}/{fy_p1} tokens inside EPhrase."""

import unittest
from collections import defaultdict

from production.efts_pure_scorer import EFTSIndex, EFTSQuery, EFTSRule, EPhrase
from production.efts_token_matcher import tokenize_alnum


class _MiniIndex(EFTSIndex):
    def __init__(self, docs):
        self.sent_ends = []
        self.meta = []
        self.fy_strs = []
        self.fy_m1_strs = []
        self.fy_p1_strs = []
        self._doc_map_cache = {}
        self.inv_docs = defaultdict(list)
        self.inv_pos = defaultdict(list)
        self.n_docs = len(docs)
        for d, (fy, text) in enumerate(docs):
            self.meta.append({"doc_idx": d, "cik": 1000 + d, "fy": fy, "era": "MODERN"})
            self.fy_strs.append(str(fy))
            self.fy_m1_strs.append(str(fy - 1))
            self.fy_p1_strs.append(str(fy + 1))
            toks = tokenize_alnum(text)
            self.sent_ends.append([len(toks)])
            pm = defaultdict(list)
            for pos, tok in enumerate(toks):
                pm[tok].append(pos)
            for tok, plist in pm.items():
                self.inv_docs[tok].append(d)
                self.inv_pos[tok].append(plist)


class TestDynamicEPhrase(unittest.TestCase):
    def setUp(self):
        self.idx = _MiniIndex(
            [
                (2022, "as of december 31 2021 the swap notional was 50 million"),
                (2022, "as of december 31 2022 the swap notional was 60 million"),
                (2022, "as of december 31 2023 the swap notional matures"),
                (2020, "fiscal 2019 had no swaps"),
            ]
        )

    def test_single_token_dynamic_ephrase(self):
        self.assertEqual(self.idx._match_phrase_docs("{fy_m1}"), {0, 3})
        self.assertEqual(self.idx._match_phrase_docs("{fy}"), {1})
        self.assertEqual(self.idx._match_phrase_docs("{fy_p1}"), {2})

    def test_multi_token_dynamic_ephrase(self):
        self.assertEqual(self.idx._match_phrase_docs("december 31 {fy_m1}"), {0})
        self.assertEqual(self.idx._match_phrase_docs("december 31 {fy}"), {1})
        self.assertEqual(self.idx._match_phrase_docs("december 31 {fy_p1}"), {2})

    def test_phrase_sents_dynamic(self):
        self.assertEqual(self.idx._phrase_sents("december 31 {fy_m1}", 0), {0})
        self.assertEqual(self.idx._phrase_sents("december 31 {fy_m1}", 1), set())
        self.assertEqual(self.idx._phrase_sents("{fy_m1}", 3), {0})

    def test_eval_rule_with_dynamic_ephrase(self):
        rule = EFTSRule(
            rule_id="test_dyn_ephrase",
            risk_class="ir",
            pos=EFTSQuery((EPhrase("december 31 {fy_m1}"),)),
        )
        self.assertEqual(self.idx.eval_rule(rule), {0})


if __name__ == "__main__":
    unittest.main()
