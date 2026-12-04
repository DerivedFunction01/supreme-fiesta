"""Conversion proofs on synthetic CSVs, and the Parquet-only loader."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pyarrow as pa

from tools.convert_oracle import CsvLoaderError, convert_csv_to_parquet
from tools.convert_oracle import load_table

CSV_TEXT = """cik,year,class,is_active,score,label
101,2020,alpha,1,0.5,first
102,2020,beta,0,0.25,second
103,2021,alpha,1,,third
104,2022,gamma,1,0.75,fourth
105,2022,beta,0,0.5,fifth
"""


class ConvertOracleTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.csv_path = self.dir / "panel.csv"
        self.csv_path.write_text(CSV_TEXT, encoding="utf-8")
        self.parquet_path = self.dir / "panel.parquet"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_conversion_proves_semantic_equality(self) -> None:
        report = convert_csv_to_parquet(self.csv_path, self.parquet_path)
        self.assertEqual(report.rows, 5)
        self.assertEqual(report.value_diffs, 0)
        self.assertEqual(report.null_counts["score"], 1)
        self.assertEqual(report.null_counts["cik"], 0)
        self.assertGreater(report.source_bytes, 0)
        self.assertGreater(report.parquet_bytes, 0)

    def test_explicit_dtypes_land(self) -> None:
        convert_csv_to_parquet(self.csv_path, self.parquet_path)
        table = load_table(self.parquet_path)
        self.assertEqual(table.schema.field("cik").type, pa.int32())
        self.assertEqual(table.schema.field("year").type, pa.int16())
        self.assertEqual(table.schema.field("is_active").type, pa.bool_())
        class_type = table.schema.field("class").type
        self.assertTrue(pa.types.is_dictionary(class_type))

    def test_loader_refuses_csv(self) -> None:
        with self.assertRaises(CsvLoaderError):
            load_table(self.csv_path)

    def test_round_trip_values(self) -> None:
        convert_csv_to_parquet(self.csv_path, self.parquet_path)
        table = load_table(self.parquet_path)
        rows = table.to_pylist()
        self.assertEqual(rows[0]["class"], "alpha")
        self.assertEqual(rows[0]["is_active"], True)
        self.assertIsNone(rows[2]["score"])
        self.assertEqual(rows[4]["year"], 2022)


if __name__ == "__main__":
    unittest.main()
