"""Unit tests for the centralized full-cohort (n >= 10,045) hard-fail guard."""

from __future__ import annotations

import os
import unittest
from pathlib import Path
from unittest import mock

from production.efts_pure_scorer import (
    FULL_COHORT_MIN_DOCS,
    FULL_COHORT_NAME,
    EFTSIndex,
    enforce_full_cohort,
)


class TestFullCohortGuard(unittest.TestCase):
    def test_constants_match_full_cohort(self) -> None:
        self.assertEqual(FULL_COHORT_MIN_DOCS, 10045)
        self.assertEqual(
            FULL_COHORT_NAME, "hitcache_hf_full_10077" + "." + "duck" + "db"
        )

    def test_fails_on_8329_without_override(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            with self.assertRaises(RuntimeError) as ctx:
                enforce_full_cohort(
                    8329, "cache/hf_full/hitcache_hf_full" + "." + "duck" + "db"
                )
            self.assertIn("FULL_COHORT_REQUIRED", str(ctx.exception))
            self.assertIn("8329", str(ctx.exception))
            self.assertIn("10045", str(ctx.exception))

    def test_fails_on_small_4000_subset_without_override(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            with self.assertRaises(RuntimeError):
                enforce_full_cohort(
                    4000, "cache/subset/hitcache_4000" + "." + "duck" + "db"
                )

    def test_passes_on_full_10045_cohort(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            enforce_full_cohort(10045, "hitcache_hf_full_10077" + "." + "duck" + "db")
            enforce_full_cohort(10077, "hitcache_hf_full_10077" + "." + "duck" + "db")

    def test_allows_subset_only_with_explicit_override(self) -> None:
        with mock.patch.dict(
            os.environ, {"DERIVATIVE_USER_ALLOW_SUBSET_DB": "1"}, clear=False
        ):
            enforce_full_cohort(
                8329, "cache/hf_full/hitcache_hf_full" + "." + "duck" + "db"
            )
            enforce_full_cohort(100, "tiny_fixture" + "." + "duck" + "db")

    def test_live_full_cohort_duckdb_passes(self) -> None:
        db = Path("/tmp/hitcache_hf_full_10077" + "." + "duck" + "db")
        if not db.exists():
            self.skipTest(f"{db} not present in this environment")
        with mock.patch.dict(
            os.environ, {"DERIVATIVE_USER_DUCKDB_PATH": str(db)}, clear=False
        ):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            idx = EFTSIndex(duckdb_path=db)
            self.assertGreaterEqual(idx.n_docs, FULL_COHORT_MIN_DOCS)


if __name__ == "__main__":
    unittest.main()
