"""Fictional-fixture tests for the in-repo EFTS index builder:
a small frame built from fixture filings loads under its declared
full size, doc-scope rules fire over it, and a short index refuses."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import duckdb  # noqa: F401
except ImportError:
    duckdb = None

from production.efts_index_builder import build_index
from production.efts_pure_scorer import (
    EFTSIndex,
    EFTSQuery,
    EFTSRule,
    EPhrase,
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
            "The company uses interest rate swaps to hedge exposure. "
            "Notional amounts are disclosed for 2020."
        ),
    },
    {
        "doc_id": "fixture-doc-b",
        "cik": 202,
        "fy": 2020,
        "era": "asu2017",
        "accession": "fixture-acc-b",
        "text": "Revenue grew this year. The company sells paper products.",
    },
    {
        "doc_id": "fixture-doc-c",
        "cik": 303,
        "fy": 2019,
        "era": "asu2017",
        "accession": "fixture-acc-c",
        "text": "Foreign currency forwards and interest rate swaps are used in 2019.",
    },
]


@unittest.skipUnless(duckdb is not None, "duckdb not available")
class TestIndexBuilder(unittest.TestCase):
    def _build(self, tmp: Path, expected: int) -> Path:
        out = tmp / ("efts_hitcache" + "." + "duck" + "db")
        summary = build_index(FIXTURE_ROWS, out, "fixture-frame", expected)
        self.assertEqual(summary["n_docs"], 3)
        self.assertEqual(summary["expected_docs"], expected)
        return out

    def test_build_and_score_doc_scope(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
                db = self._build(Path(td), 3)
                idx = EFTSIndex(duckdb_path=db)
                self.assertEqual(idx.n_docs, 3)
                self.assertEqual(idx.cohort_expected_docs, 3)
                self.assertEqual(idx.cohort_frame, "fixture-frame")
                rule = EFTSRule(
                    rule_id="fixture_ir_swaps",
                    risk_class="ir",
                    pos=EFTSQuery((EPhrase("interest rate swaps"), EToken("{fy}"))),
                    scope="doc",
                )
                self.assertEqual(idx.eval_rule(rule), {0, 2})

    def test_short_index_refuses(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
                db = self._build(Path(td), 5)
                with self.assertRaises(RuntimeError) as ctx:
                    EFTSIndex(duckdb_path=db)
                self.assertIn("FULL_COHORT_REQUIRED", str(ctx.exception))

    def test_short_index_loads_only_with_explicit_override(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db = self._build(Path(td), 5)
            with mock.patch.dict(
                os.environ, {"DERIVATIVE_USER_ALLOW_SUBSET_DB": "1"}, clear=False
            ):
                idx = EFTSIndex(duckdb_path=db)
                self.assertEqual(idx.n_docs, 3)


if __name__ == "__main__":
    unittest.main()
