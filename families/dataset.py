"""Dataset documents as flat Parquet — the one home for reading
and writing them.

Dataset files carry their original document shape in the schema
metadata (dataset_shape, written by write_dataset); read_dataset
reconstructs the document exactly: containers ride as JSON text in
scalar columns and parse back, absent keys in row documents read
back as absent, and non-string scalar values in object documents
ride a declared value_types entry. A genuine string that parses
as a container does not occur in the converted population
(measured at conversion).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq


def _restore(cell: Any) -> Any:
    if isinstance(cell, str) and cell[:1] in "[{":
        try:
            value = json.loads(cell)
        except ValueError:
            return cell
        if isinstance(value, (dict, list)):
            return value
    return cell


def _typed(types: dict, key: str, cell: Any) -> Any:
    kind = types.get(key)
    if kind == "bool" and isinstance(cell, str):
        return cell == "True"
    if kind == "int" and isinstance(cell, str):
        return int(cell)
    if kind == "float" and isinstance(cell, str):
        return float(cell)
    return _restore(cell)


def read_dataset(path: Path | str) -> Any:
    """Reconstruct the document stored in a dataset Parquet."""
    table = pq.read_table(path)
    meta = {k.decode(): v.decode() for k, v in (table.schema.metadata or {}).items()}
    shape = meta.get("dataset_shape")
    rows = table.to_pylist()
    if shape == "list_scalar":
        return [_restore(r["value"]) for r in rows]
    if shape == "list_dict":
        return [{k: _restore(v) for k, v in r.items() if v is not None} for r in rows]
    if shape in ("dict_scalar", "dict_mixed"):
        types = json.loads(meta.get("value_types", "{}"))
        return {r["key"]: _typed(types, r["key"], r["value"]) for r in rows}
    if shape == "dict_list":
        out: dict[str, list] = {}
        for r in rows:
            out.setdefault(r["key"], []).append(_restore(r["value"]))
        return out
    if shape == "dict_dict":
        return {
            r["key"]: {
                k: _restore(v) for k, v in r.items() if k != "key" and v is not None
            }
            for r in rows
        }
    if shape == "scalar":
        return _restore(rows[0]["value"]) if rows else None
    raise ValueError(f"{path}: dataset carries no dataset_shape metadata")


def _flat(value: Any) -> Any:
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return value


def _shape_of(doc: Any) -> str:
    if isinstance(doc, list):
        if doc and all(isinstance(x, dict) for x in doc):
            return "list_dict"
        return "list_scalar"
    if isinstance(doc, dict):
        vals = list(doc.values())
        if vals and all(isinstance(v, dict) for v in vals):
            return "dict_dict"
        if vals and all(isinstance(v, list) for v in vals):
            return "dict_list"
        if all(not isinstance(v, (dict, list)) for v in vals):
            return "dict_scalar"
        return "dict_mixed"
    return "scalar"


def _rows_of(doc: Any, shape: str) -> tuple[list[dict], dict[str, str]]:
    types: dict[str, str] = {}
    if shape == "list_scalar":
        return [{"value": _flat(x)} for x in doc], types
    if shape == "list_dict":
        return [{k: _flat(v) for k, v in r.items()} for r in doc], types
    if shape == "dict_dict":
        return [
            {"key": k, **{kk: _flat(vv) for kk, vv in v.items()}}
            for k, v in doc.items()
        ], types
    if shape == "dict_list":
        return [
            {"key": k, "value": _flat(item)} for k, v in doc.items() for item in v
        ], types
    if shape in ("dict_scalar", "dict_mixed"):
        rows = []
        for k, v in doc.items():
            if isinstance(v, bool):
                types[k] = "bool"
            elif isinstance(v, int):
                types[k] = "int"
            elif isinstance(v, float):
                types[k] = "float"
            rows.append({"key": k, "value": _flat(v)})
        return rows, types
    return [{"value": _flat(doc)}], types


def write_dataset(path: Path | str, doc: Any) -> None:
    """Write a document as a flat Parquet dataset in the form
    read_dataset reads."""
    shape = _shape_of(doc)
    rows, types = _rows_of(doc, shape)
    keys: list[str] = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    cols = {}
    for k in keys:
        cells = [r.get(k) for r in rows]
        try:
            cols[k] = pa.array(cells)
        except Exception:
            cols[k] = pa.array([None if c is None else str(c) for c in cells])
    meta = {b"dataset_shape": shape.encode()}
    if types:
        meta[b"value_types"] = json.dumps(types).encode()
    table = pa.table(cols).replace_schema_metadata(meta)
    pq.write_table(table, path, compression="zstd")
