"""Bakeoff smoke proof: all three forms measured on one specimen set."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from derivative_user.infra.stores.bakeoff import run_bakeoff


class BakeoffTest(unittest.TestCase):
    def test_bakeoff_measures_three_forms(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            report = run_bakeoff(
                Path(tmp), specimens=16, body_chars=2000, disk_limit="1GiB"
            )
            self.assertEqual(report["specimens"], 16)
            for form in ("dag", "zstd-sqlite", "duckdb"):
                result = report[form]
                self.assertGreater(result["disk_bytes"], 0, form)
                self.assertTrue(result["fetch_ok"], form)
                self.assertEqual(result["streamed_rows"], 16, form)
                self.assertGreater(result["fetch_peak_bytes"], 0, form)


if __name__ == "__main__":
    unittest.main()
