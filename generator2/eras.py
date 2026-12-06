"""Era registers for the generator2 revival (plan step 5).

Era branching is data, not code paths. Each era in `contracts.Era`
carries one JSON register under `generator2/data/eras/`, holding the
era-scoped frame set, the era's distinctive vocabulary and standards
citations, the register's exclusive forms (forms no other era's
register may serve), its designation-language availability, and its
era-typical disclosure placements. A register's `version` is what
the state record stamps onto every specimen generated from it
(`StateRecord.era_register_version`).

Vocabulary carries the era's distinctive forms. Language families an
era inherits from an earlier era — designation, dedesignation, and
discontinuation language from the FAS 133 era forward; tabular
disclosure from the FAS 161 era forward — are declared through the
availability flags rather than re-listed, so an inherited form is
never mistaken for the later era's own form. Offsetting presentation
is available only in the offsetting era.

Table placement is marked per era in the register data
(`table_placement`): before FAS 161, tables ride as financial
statement schedules; the tabular disclosure placement in the notes
arrives with the FAS 161 register and is carried into the offsetting
era. No era inherits a table placement its register does not name —
the comparative census (census/generator2-comparative-census.md)
records that the predecessor generators' table text is
era-undifferentiated, which is exactly the habit this field exists
to keep out of the registers.

Frame templates use the placeholders `{subject}`, `{instrument}`,
`{hedged_item}`, `{notional}`, `{amount}`, `{period_end}`,
`{adoption_date}`, and `{income_location}`; the generation engine
(step 3) fills them.

Resolution fails loudly: an unknown era id raises `UnknownEraError`,
and a malformed register raises `EraRegisterError`. Nothing falls
back to a default era.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from generator2.contracts import Era, StatementLocation

_DATA_DIR = Path(__file__).resolve().parent / "data" / "eras"

_AVAILABILITY_FORMS = (
    "designation",
    "dedesignation",
    "discontinuation",
    "tabular_disclosure",
    "offsetting_presentation",
)


class UnknownEraError(ValueError):
    """An era id that names no register."""


class EraRegisterError(ValueError):
    """A register file that does not carry the required shape."""


@dataclass(frozen=True)
class LanguageAvailability:
    """Which designation-era language families a register carries.

    Dedesignation and discontinuation are forms of the designation
    regime: a register that carries either must carry designation.
    """

    designation: bool
    dedesignation: bool
    discontinuation: bool
    tabular_disclosure: bool
    offsetting_presentation: bool

    def __post_init__(self) -> None:
        if (self.dedesignation or self.discontinuation) and not self.designation:
            raise EraRegisterError(
                "dedesignation/discontinuation language requires the "
                "designation regime"
            )

    def allows(self, form: str) -> bool:
        if form not in _AVAILABILITY_FORMS:
            raise ValueError(
                f"unknown availability form {form!r}; "
                f"known forms: {', '.join(_AVAILABILITY_FORMS)}"
            )
        return bool(getattr(self, form))


@dataclass(frozen=True)
class EraRegister:
    """One era's register, loaded whole from its data file."""

    era: Era
    version: str
    label: str
    year_rule: str
    provenance: str
    standards: tuple[str, ...]
    vocabulary: tuple[str, ...]
    exclusive_vocabulary: tuple[str, ...]
    frames: tuple[str, ...]
    exclusive_frames: tuple[str, ...]
    availability: LanguageAvailability
    placements: tuple[StatementLocation, ...]
    table_placement: StatementLocation

    def served_items(self) -> tuple[str, ...]:
        """Every language item this register can serve."""
        return self.standards + self.vocabulary + self.frames

    def allows(self, form: str) -> bool:
        return self.availability.allows(form)


def _require(data: dict, key: str, era_id: str) -> object:
    if key not in data:
        raise EraRegisterError(f"register {era_id!r} is missing key {key!r}")
    return data[key]


def _str_tuple(data: dict, key: str, era_id: str) -> tuple[str, ...]:
    value = _require(data, key, era_id)
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item for item in value
    ):
        raise EraRegisterError(
            f"register {era_id!r} key {key!r} must be a list of strings"
        )
    return tuple(value)


@lru_cache(maxsize=None)
def _load(era: Era) -> EraRegister:
    path = _DATA_DIR / f"{era.value}.json"
    if not path.is_file():
        raise UnknownEraError(
            f"no register file for era {era.value!r} at {path.name}"
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise EraRegisterError(f"register {era.value!r} is not valid JSON: {exc}")
    if not isinstance(data, dict):
        raise EraRegisterError(f"register {era.value!r} must be a JSON object")
    if data.get("era") != era.value:
        raise EraRegisterError(
            f"register file {path.name} declares era {data.get('era')!r}, "
            f"expected {era.value!r}"
        )
    version = _require(data, "version", era.value)
    if not isinstance(version, str) or not version.strip():
        raise EraRegisterError(f"register {era.value!r} carries no version")
    label = _require(data, "label", era.value)
    year_rule = _require(data, "year_rule", era.value)
    provenance = _require(data, "provenance", era.value)
    standards = _str_tuple(data, "standards", era.value)
    vocabulary = _str_tuple(data, "vocabulary", era.value)
    exclusive_vocabulary = _str_tuple(data, "exclusive_vocabulary", era.value)
    frames = _str_tuple(data, "frames", era.value)
    exclusive_frames = _str_tuple(data, "exclusive_frames", era.value)
    served_language = set(standards) | set(vocabulary)
    stray = [term for term in exclusive_vocabulary if term not in served_language]
    if stray:
        raise EraRegisterError(
            f"register {era.value!r} declares exclusive vocabulary it "
            f"does not serve: {stray}"
        )
    stray_frames = [frame for frame in exclusive_frames if frame not in frames]
    if stray_frames:
        raise EraRegisterError(
            f"register {era.value!r} declares exclusive frames it "
            f"does not serve: {stray_frames}"
        )
    raw_availability = _require(data, "availability", era.value)
    if not isinstance(raw_availability, dict) or set(raw_availability) != set(
        _AVAILABILITY_FORMS
    ):
        raise EraRegisterError(
            f"register {era.value!r} availability must name exactly "
            f"the forms {', '.join(_AVAILABILITY_FORMS)}"
        )
    if not all(isinstance(flag, bool) for flag in raw_availability.values()):
        raise EraRegisterError(
            f"register {era.value!r} availability flags must be booleans"
        )
    availability = LanguageAvailability(
        **{form: raw_availability[form] for form in _AVAILABILITY_FORMS}
    )
    raw_placements = _str_tuple(data, "placements", era.value)
    if not raw_placements:
        raise EraRegisterError(f"register {era.value!r} carries no placements")
    try:
        placements = tuple(StatementLocation(name) for name in raw_placements)
    except ValueError as exc:
        raise EraRegisterError(
            f"register {era.value!r} names an unknown statement location: {exc}"
        )
    if len(set(placements)) != len(placements):
        raise EraRegisterError(
            f"register {era.value!r} repeats a placement: {raw_placements}"
        )
    raw_table_placement = _require(data, "table_placement", era.value)
    try:
        table_placement = StatementLocation(str(raw_table_placement))
    except ValueError:
        raise EraRegisterError(
            f"register {era.value!r} names an unknown table "
            f"placement: {raw_table_placement!r}"
        ) from None
    if (
        table_placement is StatementLocation.NOTES
        and not availability.tabular_disclosure
    ):
        raise EraRegisterError(
            f"register {era.value!r} places tables in the notes "
            "without carrying tabular disclosure"
        )
    return EraRegister(
        era=era,
        version=version,
        label=str(label),
        year_rule=str(year_rule),
        provenance=str(provenance),
        standards=standards,
        vocabulary=vocabulary,
        exclusive_vocabulary=exclusive_vocabulary,
        frames=frames,
        exclusive_frames=exclusive_frames,
        availability=availability,
        placements=placements,
        table_placement=table_placement,
    )


def load_register(name: Era | str) -> EraRegister:
    """Resolve an era (enum member or id string) to its register.

    Fails loudly: an id that names no era in `contracts.Era` raises
    `UnknownEraError`; a register file that is missing or malformed
    raises `UnknownEraError` or `EraRegisterError`. No default era is
    ever substituted.
    """
    if isinstance(name, Era):
        era = name
    elif isinstance(name, str):
        try:
            era = Era(name)
        except ValueError:
            known = ", ".join(member.value for member in Era)
            raise UnknownEraError(
                f"unknown era {name!r}; known eras: {known}"
            ) from None
    else:
        known = ", ".join(member.value for member in Era)
        raise UnknownEraError(
            f"unknown era {name!r}; known eras: {known}"
        )
    return _load(era)


def register_for(era: Era) -> EraRegister:
    """The register for one `contracts.Era` member."""
    return load_register(era)


def all_registers() -> tuple[EraRegister, ...]:
    """Every era's register, in `contracts.Era` declaration order."""
    return tuple(_load(era) for era in Era)


def register_version(era: Era) -> str:
    """The version string the state record stamps for an era."""
    return _load(era).version
