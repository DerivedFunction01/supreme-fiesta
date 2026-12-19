"""Counts store: the counts register in long form.

The wide face (one row per filing, per-class hit columns and an
ngram-counts JSON payload) is melted to one row per hit fact:

    cik, fiscal_year, battery_version, measure, item, value

measure "class" carries the six hit columns (items total, ir, fx, cp,
cr, eq); measure "ngram" carries one row per ngram term in the payload.
Measured zeros are facts and are carried as rows, so every value in the
wide face is recoverable from the long store exactly. The ngram payload
is a flat term-to-count map with a uniform key set per battery version,
so it melts into the same relation rather than a nested payload column;
no information rides in the payload beyond term, count pairs.

Verbs:
    melt    build the long store from a wide face (the migration act)
    pivot   write the wide face back from the long store (the view
            wide-form consumers read)
    append  append a wide-form deposit to the long store; append-only,
            a deposit never rewrites existing rows, and a filing key
            already present under the same battery version is refused
    verify  pivot the long store and compare it against a wide face
            cell-for-cell (scalars as strings, ngram payloads as parsed
            maps; the wide face itself carries two JSON separator
            dialects from two deposit generations, so payload identity
            is value identity, not byte identity)

Read: materialize the long store's rows in file order; the pivot verb
is the wide-form read. Deposits append; nothing edits in place.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

WIDE_COLUMNS = [
    "cik",
    "fiscal_year",
    "total_hits",
    "ir_hits",
    "fx_hits",
    "cp_hits",
    "cr_hits",
    "eq_hits",
    "battery_version",
    "ngram_counts_json",
]

CLASS_ITEMS = [
    ("total", "total_hits"),
    ("ir", "ir_hits"),
    ("fx", "fx_hits"),
    ("cp", "cp_hits"),
    ("cr", "cr_hits"),
    ("eq", "eq_hits"),
]

LONG_COLUMNS = ["cik", "fiscal_year", "battery_version", "measure", "item", "value"]

KEY = ("cik", "fiscal_year", "battery_version")


def read_wide(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for row in rows:
        if list(row.keys()) != WIDE_COLUMNS:
            raise ValueError(f"{path}: wide header is not the counts schema")
    return rows


def melt_rows(wide_rows: list[dict[str, str]]) -> list[list[str]]:
    out: list[list[str]] = []
    for row in wide_rows:
        head = [row["cik"], row["fiscal_year"], row["battery_version"]]
        for item, column in CLASS_ITEMS:
            out.append(head + ["class", item, row[column]])
        for term, count in json.loads(row["ngram_counts_json"]).items():
            out.append(head + ["ngram", term, str(count)])
    return out


def write_long(path: Path, rows: list[list[str]], append: bool = False) -> None:
    mode = "a" if append else "w"
    with path.open(mode, newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        if not append:
            writer.writerow(LONG_COLUMNS)
        writer.writerows(rows)


def read_long(path: Path) -> list[list[str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        if header != LONG_COLUMNS:
            raise ValueError(f"{path}: long header is not the counts schema")
        return [row for row in reader if row]


def pivot_rows(long_rows: list[list[str]]) -> list[dict[str, str]]:
    filings: dict[tuple[str, str, str], dict[str, dict[str, str]]] = {}
    order: list[tuple[str, str, str]] = []
    for cik, fiscal_year, battery_version, measure, item, value in long_rows:
        key = (cik, fiscal_year, battery_version)
        if key not in filings:
            filings[key] = {"class": {}, "ngram": {}}
            order.append(key)
        bucket = filings[key][measure]
        if item in bucket:
            raise ValueError(f"duplicate fact {key} {measure}/{item}")
        bucket[item] = value
    wide: list[dict[str, str]] = []
    for cik, fiscal_year, battery_version in order:
        facts = filings[(cik, fiscal_year, battery_version)]
        row = {"cik": cik, "fiscal_year": fiscal_year}
        for item, column in CLASS_ITEMS:
            if item not in facts["class"]:
                raise ValueError(f"missing class fact {item} for {(cik, fiscal_year)}")
            row[column] = facts["class"][item]
        row["battery_version"] = battery_version
        row["ngram_counts_json"] = json.dumps(
            {term: int(count) for term, count in facts["ngram"].items()}
        )
        wide.append(row)
    return wide


def write_wide(path: Path, wide_rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=WIDE_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(wide_rows)


def compare(
    wide_rows: list[dict[str, str]], pivoted: list[dict[str, str]]
) -> list[str]:
    problems: list[str] = []
    if len(wide_rows) != len(pivoted):
        problems.append(f"row count: wide {len(wide_rows)} != pivot {len(pivoted)}")
        return problems
    for idx, (want, got) in enumerate(zip(wide_rows, pivoted, strict=True)):
        key = f"({want['cik']},{want['fiscal_year']})"
        for column in WIDE_COLUMNS:
            if column == "ngram_counts_json":
                if json.loads(want[column]) != json.loads(got[column]):
                    problems.append(f"row {idx} {key}: ngram payload differs")
            elif want[column] != got[column]:
                problems.append(
                    f"row {idx} {key}: {column} {want[column]!r} != {got[column]!r}"
                )
        if len(problems) > 20:
            return problems + ["... further mismatches suppressed"]
    return problems


def cmd_melt(args: argparse.Namespace) -> int:
    wide = read_wide(Path(args.wide))
    rows = melt_rows(wide)
    write_long(Path(args.long), rows)
    print(f"melt: {len(wide)} wide rows -> {len(rows)} long rows")
    return 0


def cmd_pivot(args: argparse.Namespace) -> int:
    wide = pivot_rows(read_long(Path(args.long)))
    write_wide(Path(args.out), wide)
    print(f"pivot: {len(wide)} wide rows written")
    return 0


def cmd_append(args: argparse.Namespace) -> int:
    long_path = Path(args.long)
    existing = read_long(long_path)
    seen = {tuple(row[:3]) for row in existing}
    deposit = read_wide(Path(args.deposit))
    for row in deposit:
        key = tuple(row[col] for col in KEY)
        if key in seen:
            raise ValueError(f"deposit key {key} already in the store; append refused")
    rows = melt_rows(deposit)
    write_long(long_path, rows, append=True)
    print(f"append: {len(deposit)} filings, {len(rows)} long rows appended")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    wide = read_wide(Path(args.wide))
    pivoted = pivot_rows(read_long(Path(args.long)))
    problems = compare(wide, pivoted)
    if problems:
        for problem in problems:
            print(f"MISMATCH: {problem}")
        return 1
    print(f"verify: {len(wide)} filings, every cell identical")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="verb", required=True)
    p = sub.add_parser("melt")
    p.add_argument("--wide", default="register/counts.csv")
    p.add_argument("--long", default="register/counts-long.csv")
    p.set_defaults(fn=cmd_melt)
    p = sub.add_parser("pivot")
    p.add_argument("--long", default="register/counts-long.csv")
    p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_pivot)
    p = sub.add_parser("append")
    p.add_argument("--long", default="register/counts-long.csv")
    p.add_argument("--deposit", required=True)
    p.set_defaults(fn=cmd_append)
    p = sub.add_parser("verify")
    p.add_argument("--wide", default="register/counts.csv")
    p.add_argument("--long", default="register/counts-long.csv")
    p.set_defaults(fn=cmd_verify)
    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
