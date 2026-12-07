"""Loader for the four era registers (spec §8) — data/eras/*.json.

The loader function is era_records(): era_for_year and load_eras are
spec/data.py's registered homes and are never redefined here. Era
resolution for a persona is by fiscal year against the registers'
year spans — no module carries its own year-boundary table.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from generator2 import paths
from generator2.contracts import EraId
from generator2.records import Refusal, load_json


@dataclass(frozen=True)
class EraRecord:
    id: EraId
    years: tuple[int, int | None]  # (first year, last year or None = open)
    version: str
    standards_citable: tuple[str, ...]
    designation_language: bool
    subject_forms: tuple[str, ...]
    table_placement: str
    availability: dict
    # Era-conditional span forms: the fragments era slots fill from.
    # A difference in what the prose CLAIMS is an era-ranged variant
    # record in the family file, never an era folder; a difference a
    # slot fill absorbs (citations, dates, subject forms) is here.
    citation_forms: tuple[str, ...] = ()
    effective_date_forms: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, raw: dict) -> EraRecord:
        years = raw.get("years", [])
        if not years:
            raise Refusal("era record must carry its year span as data")
        return cls(
            id=EraId(raw["id"]),
            years=(
                int(years[0]),
                int(years[1]) if len(years) > 1 and years[1] else None,
            ),
            version=str(raw.get("version", "")),
            standards_citable=tuple(raw.get("standards_citable", ())),
            designation_language=bool(raw.get("designation_language", False)),
            subject_forms=tuple(raw.get("subject_forms", ())),
            table_placement=str(raw.get("table_placement", "")),
            availability=dict(raw.get("availability", {})),
            citation_forms=tuple(raw.get("citation_forms", ())),
            effective_date_forms=tuple(raw.get("effective_date_forms", ())),
        )

    def covers(self, fiscal_year: int) -> bool:
        first, last = self.years
        return fiscal_year >= first and (last is None or fiscal_year <= last)


def era_records(root: Path | None = None) -> dict[EraId, EraRecord]:
    """The four registers by era id. Exactly four: the fifth-register
    question is closed (census §3)."""
    base = root if root is not None else paths.ERAS_DIR
    records: dict[EraId, EraRecord] = {}
    for path in paths.json_files(base):
        record = EraRecord.from_dict(load_json(path))
        if record.id in records:
            raise Refusal(f"duplicate era register {record.id}")
        records[record.id] = record
    return records


def era_for_fiscal_year(fiscal_year: int, records: dict[EraId, EraRecord]) -> EraId:
    for era_id, record in records.items():
        if record.covers(fiscal_year):
            return era_id
    raise Refusal(f"no era register covers fiscal year {fiscal_year}")
