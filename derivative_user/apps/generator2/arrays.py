"""Loader for array records (spec §4.2) — data/arrays/*.json only.

An array file holds named arrays ({arrays: [...]}); slots name arrays,
never files. Entries are fill values: strings, scoped values
({value, eras?, classes?}), or — in the measures file only — amount
parameter objects consumed by quantities.py. An entry containing a
skeleton placeholder is refused at load.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from generator2 import paths
from generator2.records import Refusal, load_json


@dataclass(frozen=True)
class ArrayEntry:
    value: str | None = None
    params: dict | None = None
    eras: tuple[str, ...] = ()
    classes: tuple[str, ...] = ()

    @classmethod
    def from_raw(cls, raw: object) -> ArrayEntry:
        if isinstance(raw, str):
            entry = cls(value=raw)
        elif isinstance(raw, dict) and "value" in raw:
            entry = cls(
                value=str(raw["value"]),
                eras=tuple(raw.get("eras", ())),
                classes=tuple(raw.get("classes", ())),
            )
        elif isinstance(raw, dict):
            entry = cls(params=dict(raw))
        else:
            raise Refusal(f"array entry {raw!r} is not a fill value")
        if entry.value is not None and "{" in entry.value:
            raise Refusal(
                f"array entry {entry.value!r} contains a placeholder: "
                "arrays hold fills, never skeletons"
            )
        return entry


@dataclass(frozen=True)
class ArrayRecord:
    name: str
    role: str  # the array's algebra role: anchor | fence | fill | header
    entries: tuple[ArrayEntry, ...]


def load_arrays(root: Path | None = None) -> dict[str, ArrayRecord]:
    """All arrays by name, sorted. A file is either one array record
    ({array, role, entries}) or several ({arrays: [...]}). Duplicate
    names across files are a refusal: one array, one home."""
    base = root if root is not None else paths.ARRAYS_DIR
    index: dict[str, ArrayRecord] = {}

    def add(raw: dict, default_role: str = "fill") -> None:
        name = str(raw["array"])
        if name in index:
            raise Refusal(f"duplicate array {name!r}")
        index[name] = ArrayRecord(
            name=name,
            role=str(raw.get("role", default_role)),
            entries=tuple(ArrayEntry.from_raw(e) for e in raw.get("entries", [])),
        )

    for path in paths.json_files(base):
        data = load_json(path)
        if "array" in data:
            add(data)
        for raw in data.get("arrays", []):
            add(raw, str(data.get("role", "fill")))
    return dict(sorted(index.items()))
