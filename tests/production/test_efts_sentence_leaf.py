"""Fictional-fixture tests for the index-side leaf forms: the builder's
sentence-ends store, the phrase-operand NEAR leaf, and sentence-scope
evaluation over the store, including the refusal on a store-less index."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import duckdb
except ImportError:
    duckdb = None

from production.efts_index_builder import build_index, sentence_ends
from production.efts_pure_scorer import (
    EFTSIndex,
    EFTSQuery,
    ENearPhrase,
    EPhrase,
    ESentenceQuery,
    EToken,
)

FIXTURE_ROWS = [
    {
        "doc_id": "fixture-doc-a",
        "cik": 101,
        "fy": 2020,
        "era": "asu2017",
        "accession": "fixture-acc-a",
        "text": (
            "The company does not use interest rate swaps. "
            "Its borrowings are fixed rate only."
        ),
    },
    {
        "doc_id": "fixture-doc-b",
        "cik": 202,
        "fy": 2020,
        "era": "asu2017",
        "accession": "fixture-acc-b",
        "text": (
            "The company uses derivatives. "
            "It does not use interest rate swaps in hedging."
        ),
    },
    {
        "doc_id": "fixture-doc-c",
        "cik": 303,
        "fy": 2019,
        "era": "asu2017",
        "accession": "fixture-acc-c",
        "text": ("Interest rate swaps are used. In 2019 the program continued."),
    },
]

EXPECTED_ENDS = {0: [8, 14], 1: [4, 13], 2: [5, 10]}


class TestSentenceEndsSegmentation(unittest.TestCase):
    def test_terminators_and_decimals(self) -> None:
        text = "Revenue grew 3.5 percent this year! Did sales rise? Yes."
        self.assertEqual(list(sentence_ends(text)), [7, 10, 11])

    def test_last_entry_is_the_token_count(self) -> None:
        from production.efts_token_matcher import tokenize_alnum

        for row in FIXTURE_ROWS:
            ends = sentence_ends(row["text"])
            self.assertEqual(ends[-1], len(tokenize_alnum(row["text"])))


@unittest.skipUnless(duckdb is not None, "duckdb not available")
class TestSentenceLeaf(unittest.TestCase):
    def _index(self, tmp: Path) -> EFTSIndex:
        out = tmp / ("efts_hitcache" + "." + "duck" + "db")
        summary = build_index(FIXTURE_ROWS, out, "fixture-frame", 3)
        self.assertEqual(summary["sentence_docs"], 3)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            return EFTSIndex(duckdb_path=out)

    def test_builder_emits_the_store(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            idx = self._index(Path(td))
            self.assertIsNotNone(idx.sentence_ends)
            got = {d: list(e) for d, e in idx.sentence_ends.items()}
            self.assertEqual(got, EXPECTED_ENDS)
            self.assertEqual(idx.sentence_index(0, 7), 0)
            self.assertEqual(idx.sentence_index(0, 8), 1)
            self.assertEqual(idx.sentence_index(2, 6), 1)

    def test_phrase_operand_near(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            idx = self._index(Path(td))
            q = EFTSQuery((ENearPhrase("interest rate swaps", "used", 3),))
            self.assertEqual(idx.eval_query(q), set())
            q = EFTSQuery((ENearPhrase("interest rate swaps", "used", 4),))
            self.assertEqual(idx.eval_query(q), {2})
            q = EFTSQuery((ENearPhrase("swaps", "interest rate", 2, ordered=True),))
            self.assertEqual(idx.eval_query(q), set())
            q = EFTSQuery((ENearPhrase("interest rate", "swaps", 2),))
            self.assertEqual(idx.eval_query(q), {0, 1, 2})

    def test_sentence_cooccurrence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            idx = self._index(Path(td))
            q = ESentenceQuery(legs=(EPhrase("interest rate swaps"), EToken("not")))
            self.assertEqual(idx.eval_sentence_query(q), {0, 1})
            # The same legs claim doc b at document level; its legs
            # sit in different sentences, so the sentence leaf does not.
            legs = (EToken("derivatives"), EToken("swaps"))
            self.assertEqual(idx.eval_query(EFTSQuery(legs)), {1})
            self.assertEqual(idx.eval_sentence_query(ESentenceQuery(legs=legs)), set())

    def test_sentence_fy_window(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            idx = self._index(Path(td))
            legs = (EPhrase("interest rate swaps"), EToken("{fy}"))
            q = ESentenceQuery(legs=legs, fy_window=0)
            self.assertEqual(idx.eval_sentence_query(q), set())
            q = ESentenceQuery(legs=legs, fy_window=1)
            self.assertEqual(idx.eval_sentence_query(q), {2})
            # With no window the fiscal-year leg binds at document
            # level only and takes no part in the sentence pass.
            q = ESentenceQuery(legs=legs, fy_window=None)
            self.assertEqual(idx.eval_sentence_query(q), {0, 1, 2})

    def test_storeless_index_refuses(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / ("efts_hitcache" + "." + "duck" + "db")
            build_index(FIXTURE_ROWS, out, "fixture-frame", 3)
            con = duckdb.connect(str(out))
            try:
                con.execute("DROP TABLE doc_sentence_ends")
            finally:
                con.close()
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
                idx = EFTSIndex(duckdb_path=out)
            self.assertIsNone(idx.sentence_ends)
            with self.assertRaises(RuntimeError) as ctx:
                idx.eval_sentence_query(ESentenceQuery(legs=(EToken("swaps"),)))
            self.assertIn("SENTENCE_ENDS_REQUIRED", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
