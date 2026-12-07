"""Loader for table forms (plan tree: data/tables/ by table kind).

Tables are their own realization kind with one engine (step 5 builds
it); this loader is the kind's data home. A table record names its
header array and its row family by reference — header vocabulary is
array data, row prose is template data, and neither is embedded here.
Class-specific row families live in templates/<class>/tables.json;
this tree holds the kind tables (positions, comparative, aoci,
maturity, hierarchy, impact, statements).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from generator2 import paths
from generator2.records import Provenance, Refusal, load_json


@dataclass(frozen=True)
class TableRecord:
    id: str
    kind: str
    caption: str
    header_array: str
    row_family: str
    classes: tuple[str, ...]
    eras: tuple[str, ...]
    provenance: Provenance

    @classmethod
    def from_dict(cls, raw: dict, *, file_kind: str) -> TableRecord:
        kind = str(raw.get("kind", file_kind))
        if kind != file_kind:
            raise Refusal(
                f"table record {raw.get('id')!r} declares kind "
                f"{kind!r} but is filed under {file_kind!r}"
            )
        return cls(
            id=str(raw["id"]),
            kind=kind,
            caption=str(raw.get("caption", "")),
            header_array=str(raw.get("header_array", "")),
            row_family=str(raw.get("row_family", "")),
            classes=tuple(raw.get("classes", ())),
            eras=tuple(raw.get("eras", ())),
            provenance=Provenance.from_dict(raw.get("provenance", {})),
        )


def table_records(root: Path | None = None) -> dict[str, TableRecord]:
    """All table records by id, sorted. Files are walked, kinds are
    derived from the file stem — data-driven, no kind list in code."""
    base = root if root is not None else paths.TABLES_DIR
    index: dict[str, TableRecord] = {}
    for path in paths.json_files(base):
        data = load_json(path)
        for raw in data.get("records", []):
            record = TableRecord.from_dict(raw, file_kind=path.stem)
            if record.id in index:
                raise Refusal(f"duplicate table record {record.id!r}")
            index[record.id] = record
    return dict(sorted(index.items()))
