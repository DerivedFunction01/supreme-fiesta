"""Shared record forms: provenance, the refusal types, and the one
dataset-loading helper every loader uses (one home per helper).

Refusal is a named result, never a degraded output (spec §6.3).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


class Refusal(Exception):
    """Base for the package's named refusals."""


class UnresolvedReference(Refusal):
    """A slot, family id, array name, entity id, or pattern reference
    that does not resolve."""


class UnattestedCrossing(Refusal):
    """A paradigm form, composition, or compound cell without
    attestation for the requested class x era."""


class UnanchoredComposition(Refusal):
    """A usage realization with no persona exposure anchor (Intent
    14), or a generic term asked to ground a class without class
    context (R-B12)."""


class CategoryMismatch(Refusal):
    """A record whose folder, declared category, and grounds disagree
    (spec §7.5)."""


# Named non-sources (spec §4.5): automated transforms are never an
# intake bridge. clean_terms and plural() are the census §2 specimens.
NON_SOURCES = ("clean_terms", "plural(", "regex-strip", "regex_strip")


@dataclass(frozen=True)
class Provenance:
    """Every record carries {source, evidence}: the source population (census
    S1–S11 id, or the mined-record / register home) and the attestation
    (fixture specimen, mined record id, register rule id, tagger list name)."""

    source: str
    evidence: str

    @classmethod
    def from_dict(cls, raw: dict) -> Provenance:
        source = str(raw.get("source", ""))
        evidence = str(raw.get("evidence", ""))
        if not source or not evidence:
            raise UnattestedCrossing("record provenance must name source and evidence")
        if any(marker in source for marker in NON_SOURCES):
            raise Refusal(
                f"provenance names an automated transform as its "
                f"source ({source!r}): intake is reviewed extraction only"
            )
        return cls(source=source, evidence=evidence)


def _restore(cell: object) -> object:
    """Undo the dataset encoding of a container cell: containers
    ride as JSON text in scalar columns and parse back here (a
    genuine string parsing as a container does not occur)."""
    if isinstance(cell, str) and cell[:1] in "[{":
        try:
            value = json.loads(cell)
        except ValueError:
            return cell
        if isinstance(value, (dict, list)):
            return value
    return cell


def load_dataset(path: Path) -> dict:
    """The one dataset loader. Every data loader reads through
    here: flat Parquet carrying its document shape in the schema
    metadata, reconstructed exactly; top level must be an object."""
    import pyarrow.parquet as pq

    table = pq.read_table(path)
    meta = {k.decode(): v.decode() for k, v in (table.schema.metadata or {}).items()}
    shape = meta.get("dataset_shape")
    rows = table.to_pylist()
    if shape in ("dict_scalar", "dict_mixed"):
        types = json.loads(meta.get("value_types", "{}"))
        out: dict = {}
        for row in rows:
            cell = row["value"]
            kind = types.get(row["key"])
            if kind == "bool" and isinstance(cell, str):
                cell = cell == "True"
            elif kind == "int" and isinstance(cell, str):
                cell = int(cell)
            elif kind == "float" and isinstance(cell, str):
                cell = float(cell)
            else:
                cell = _restore(cell)
            out[row["key"]] = cell
        return out
    if shape == "dict_list":
        listed: dict = {}
        for row in rows:
            listed.setdefault(row["key"], []).append(_restore(row["value"]))
        return listed
    if shape == "dict_dict":
        return {
            row["key"]: {
                k: _restore(v) for k, v in row.items() if k != "key" and v is not None
            }
            for row in rows
        }
    raise Refusal(f"{path}: not an object dataset (shape {shape!r})")


def _flat(value: object) -> object:
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return value


def dump_dataset(path: Path, data: dict) -> None:
    """Write an object document as a flat Parquet dataset in the
    form load_dataset reads: shape and non-string scalar types are
    recorded in the schema metadata."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    vals = list(data.values())
    types: dict[str, str] = {}
    if vals and all(isinstance(v, dict) for v in vals):
        shape = "dict_dict"
        rows = [
            {"key": k, **{kk: _flat(vv) for kk, vv in v.items()}}
            for k, v in data.items()
        ]
    elif vals and all(isinstance(v, list) for v in vals):
        shape = "dict_list"
        rows = [{"key": k, "value": _flat(item)} for k, v in data.items() for item in v]
    else:
        shape = (
            "dict_scalar"
            if all(not isinstance(v, (dict, list)) for v in vals)
            else "dict_mixed"
        )
        rows = []
        for k, v in data.items():
            if isinstance(v, bool):
                types[k] = "bool"
            elif isinstance(v, int):
                types[k] = "int"
            elif isinstance(v, float):
                types[k] = "float"
            rows.append({"key": k, "value": _flat(v)})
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
