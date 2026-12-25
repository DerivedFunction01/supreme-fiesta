"""CSV of record converted to Parquet of record, with proof.
Parquet is canonical: zstd compression, dictionary encoding on
low-cardinality columns, explicit dtypes, sized row groups. Proof
is semantic equality: row counts, null counts, full value diff.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

DICTIONARY_MAX_DISTINCT = 64


class CsvLoaderError(RuntimeError):
    """A loader was handed a CSV (or other non-Parquet) path."""


@dataclass(frozen=True, slots=True)
class ConversionReport:
    source: str
    target: str
    source_bytes: int
    parquet_bytes: int
    rows: int
    null_counts: dict[str, int]
    value_diffs: int
    dtypes: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        return {
            "source": self.source,
            "target": self.target,
            "source_bytes": self.source_bytes,
            "parquet_bytes": self.parquet_bytes,
            "rows": self.rows,
            "null_counts": self.null_counts,
            "value_diffs": self.value_diffs,
            "dtypes": self.dtypes,
        }


def _final_type(name: str, inferred: pa.DataType, table: pa.Table) -> pa.DataType:
    if pa.types.is_integer(inferred):
        if name == "cik" or name.endswith("_cik"):
            return pa.int32()
        if name == "year" or name.endswith("_year"):
            return pa.int16()
        if name.startswith(("is_", "has_")):
            return pa.bool_()
    if pa.types.is_string(inferred) or pa.types.is_large_string(inferred):
        distinct = len(set(table.column(name).to_pylist()))
        if distinct <= DICTIONARY_MAX_DISTINCT:
            return pa.dictionary(index_type=pa.int32(), value_type=pa.string())
    return inferred


def _typed_table(csv_path: Path, overrides: dict[str, pa.DataType]) -> pa.Table:
    raw = pacsv.read_csv(csv_path)
    columns = []
    for name in raw.column_names:
        target = overrides.get(name) or _final_type(
            name, raw.schema.field(name).type, raw
        )
        column = raw.column(name)
        if column.type != target:
            column = column.cast(target)
        columns.append(column)
    return pa.Table.from_arrays(columns, names=raw.column_names)


def convert_csv_to_parquet(
    csv_path: Path | str,
    parquet_path: Path | str,
    *,
    dtype_overrides: dict[str, pa.DataType] | None = None,
    row_group_size: int = 50_000,
) -> ConversionReport:
    """Convert one CSV and prove the Parquet semantically equal."""
    source = Path(csv_path)
    target = Path(parquet_path)
    table = _typed_table(source, dtype_overrides or {})
    target.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(
        table,
        target,
        compression="zstd",
        use_dictionary=True,
        row_group_size=row_group_size,
        write_statistics=True,
    )
    written = pq.read_table(target)
    reference = _typed_table(source, dtype_overrides or {})
    null_counts = {
        name: int(reference.column(name).null_count) for name in reference.column_names
    }
    diffs = 0
    if written.num_rows != reference.num_rows:
        diffs += abs(written.num_rows - reference.num_rows)
    else:
        for name in reference.column_names:
            left = written.column(name).to_pylist()
            right = reference.column(name).to_pylist()
            diffs += sum(1 for a, b in zip(left, right, strict=True) if a != b)
    return ConversionReport(
        source=str(source),
        target=str(target),
        source_bytes=source.stat().st_size,
        parquet_bytes=target.stat().st_size,
        rows=reference.num_rows,
        null_counts=null_counts,
        value_diffs=diffs,
        dtypes={
            name: str(written.schema.field(name).type) for name in written.column_names
        },
    )


def load_table(path: Path | str) -> pa.Table:
    """The one loader for tables of record: Parquet only."""
    target = Path(path)
    if target.suffix != ".parquet":
        raise CsvLoaderError(
            f"tables of record are Parquet; refusing to open: {target.name}"
        )
    return pq.read_table(target)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: convert_oracle.py <source.csv> <target.parquet>")
        return 2
    report = convert_csv_to_parquet(Path(argv[1]), Path(argv[2]))
    print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
    return 0 if report.value_diffs == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
