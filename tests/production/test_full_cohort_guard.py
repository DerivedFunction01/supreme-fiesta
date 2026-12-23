"""Unit tests for the full-cohort hard-fail guard in its translated
form: the declared full size is an explicit input, with no default
and no workspace cohort constant; refusals are the original ones."""

from __future__ import annotations

import os
import unittest
from unittest import mock

from production.efts_pure_scorer import EFTSIndex, enforce_full_cohort

DECLARED = 9000
CACHE = "frame_cache" + "." + "duck" + "db"


class TestFullCohortGuard(unittest.TestCase):
    def test_refuses_short_of_declared(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            with self.assertRaises(RuntimeError) as ctx:
                enforce_full_cohort(8329, CACHE, DECLARED, "fixture-frame")
            self.assertIn("FULL_COHORT_REQUIRED", str(ctx.exception))
            self.assertIn("8329", str(ctx.exception))
            self.assertIn("9000", str(ctx.exception))
            self.assertIn("fixture-frame", str(ctx.exception))

    def test_refuses_small_subset_of_declared(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            with self.assertRaises(RuntimeError):
                enforce_full_cohort(4000, CACHE, DECLARED, "fixture-frame")

    def test_passes_at_and_above_declared(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            enforce_full_cohort(9000, CACHE, DECLARED, "fixture-frame")
            enforce_full_cohort(9077, CACHE, DECLARED, "fixture-frame")

    def test_refuses_when_no_size_declared(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            with self.assertRaises(RuntimeError) as ctx:
                enforce_full_cohort(99999, CACHE)
            self.assertIn("FULL_COHORT_REQUIRED", str(ctx.exception))
            self.assertIn("declares no full cohort size", str(ctx.exception))

    def test_allows_subset_only_with_explicit_override(self) -> None:
        with mock.patch.dict(
            os.environ, {"DERIVATIVE_USER_ALLOW_SUBSET_DB": "1"}, clear=False
        ):
            enforce_full_cohort(8329, CACHE, DECLARED, "fixture-frame")
            enforce_full_cohort(100, "tiny_fixture" + "." + "duck" + "db")

    def test_frame_resolution_order(self) -> None:
        resolve = EFTSIndex._resolve_frame
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_COHORT_EXPECTED_DOCS", None)
            os.environ.pop("DERIVATIVE_USER_COHORT_FRAME", None)
            # Caller input wins over the index's own declaration.
            self.assertEqual(
                resolve(7000, "caller-frame", (9000, "built-frame")),
                (7000, "caller-frame"),
            )
            # The index's build-time declaration is next.
            self.assertEqual(
                resolve(None, None, (9000, "built-frame")),
                (9000, "built-frame"),
            )
            # Nothing declared anywhere stays unresolved (guard refuses).
            self.assertEqual(resolve(None, None, (None, None)), (None, None))
        with mock.patch.dict(
            os.environ,
            {
                "DERIVATIVE_USER_COHORT_EXPECTED_DOCS": "5000",
                "DERIVATIVE_USER_COHORT_FRAME": "env-frame",
            },
            clear=False,
        ):
            self.assertEqual(resolve(None, None, (None, None)), (5000, "env-frame"))


if __name__ == "__main__":
    unittest.main()
