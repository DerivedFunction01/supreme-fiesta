"""Verb paradigm records and their validator (spec §4.4).

Files are grouped by verb family (the role taxonomy: intent, usage,
transaction, accounting). Every inflection a lexeme may realize
carries its attestation source; crossing uses only attested forms.
Plural forms are attested forms in the record — plural() is never
machinery (port-map §1).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from generator2 import paths
from generator2.records import Refusal, UnattestedCrossing, load_json


@dataclass(frozen=True)
class ParadigmForm:
    text: str
    attestation: str

    @classmethod
    def from_dict(cls, lexeme: str, form_name: str, raw: dict) -> ParadigmForm:
        attestation = str(raw.get("attestation", ""))
        if not attestation:
            raise UnattestedCrossing(
                f"paradigm {lexeme!r} form {form_name!r} carries no "
                "attestation: unattested inflections do not load"
            )
        return cls(text=str(raw.get("text", "")), attestation=attestation)


@dataclass(frozen=True)
class ParadigmRecord:
    lexeme: str
    roles: tuple[str, ...]
    forms: dict[str, ParadigmForm]
    family: str = ""

    @classmethod
    def from_dict(cls, raw: dict, *, family: str) -> ParadigmRecord:
        lexeme = str(raw["lexeme"])
        forms = {
            name: ParadigmForm.from_dict(lexeme, name, form)
            for name, form in raw.get("forms", {}).items()
        }
        if not forms:
            raise Refusal(f"paradigm {lexeme!r} carries no forms")
        return cls(
            lexeme=lexeme,
            roles=tuple(raw.get("roles", ())),
            forms=forms,
            family=family,
        )

    def form(self, form_name: str) -> ParadigmForm:
        """The only crossing seam: an unattested form is a refusal,
        never an approximation (the collapsed-form cure, Intent 3)."""
        try:
            return self.forms[form_name]
        except KeyError:
            raise UnattestedCrossing(
                f"paradigm {self.lexeme!r} has no attested form {form_name!r}"
            ) from None


def load_paradigms(root: Path | None = None) -> dict[str, ParadigmRecord]:
    """All paradigms by lexeme, sorted. One lexeme, one home."""
    base = root if root is not None else paths.PARADIGMS_DIR
    index: dict[str, ParadigmRecord] = {}
    for path in paths.json_files(base):
        data = load_json(path)
        for raw in data.get("paradigms", []):
            record = ParadigmRecord.from_dict(raw, family=path.stem)
            if record.lexeme in index:
                raise Refusal(f"duplicate paradigm lexeme {record.lexeme!r}")
            index[record.lexeme] = record
    return dict(sorted(index.items()))
