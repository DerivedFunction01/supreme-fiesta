"""Loader for entity records (spec §4.3) — data/entities/** only.

Entities are structured records; no field holds prose. Instruments
load as raw records here and are typed by inventory.py, their one
home. Underlyings are what the classes are classes OF: classing is by
underlying, never by label (R-B15, M34).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from generator2 import paths
from generator2.contracts import RiskClass
from generator2.records import Provenance, Refusal, load_json

# The context roles an underlying declares: the roles in which it
# appears in a class's risk-context prose WITHOUT a derivative
# (denomination, translation, operations, input cost, pricing,
# issuance, valuation). A context role is not an instrument prefix:
# the two uses of an underlying are distinct fields, and the prefix
# validator (inventory.py) reads only the axis / live-era fields.
CONTEXT_ROLES = frozenset(
    {
        "denomination",
        "translation",
        "operations",
        "input cost",
        "pricing",
        "issuance",
        "valuation",
    }
)


@dataclass(frozen=True)
class EntityRecord:
    id: str
    kind: str
    name: str
    provenance: Provenance
    code: str | None = None
    adjectives: tuple[str, ...] = ()
    units: tuple[str, ...] = ()
    cost_types: tuple[str, ...] = ()
    underlying_class: str | None = None
    # Era gating for axis fills: the eras this entity is live in as a
    # naming fill (None = every era). LIBOR-named fills die at the
    # transition era; SOFR fills are born there (M29).
    live_eras: tuple[str, ...] | None = None
    # The roles in which this underlying appears without a
    # derivative, in its class's risk-context prose.
    context_roles: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, raw: dict) -> EntityRecord:
        live = raw.get("live_eras")
        roles = tuple(raw.get("context_roles", ()))
        unknown = set(roles) - CONTEXT_ROLES
        if unknown:
            raise Refusal(
                f"underlying {raw.get('id')!r} declares unknown "
                f"context roles {sorted(unknown)}"
            )
        return cls(
            id=str(raw["id"]),
            kind=str(raw.get("kind", "")),
            name=str(raw.get("name", "")),
            provenance=Provenance.from_dict(raw.get("provenance", {})),
            code=raw.get("code"),
            adjectives=tuple(raw.get("adjectives", ())),
            units=tuple(raw.get("units", ())),
            cost_types=tuple(raw.get("cost_types", ())),
            underlying_class=raw.get("underlying_class"),
            live_eras=tuple(live) if live is not None else None,
            context_roles=roles,
        )

    def live_in(self, era: str) -> bool:
        return self.live_eras is None or era in self.live_eras


@dataclass(frozen=True)
class Pronouncement:
    """Standards as registered data (Intent 9): metadata only; their
    prose lives in templates/standards/. The phase axis reads the
    phase windows: announcement runs from issuance, adoption lands
    at effectiveness."""

    id: str
    issuer: str
    number: str
    title: str
    era_first_citable: str
    topics: tuple[str, ...]
    provenance: Provenance
    # (first effective year, last effective year or None = open)
    effective_window: tuple[int, int | None] = (0, None)
    # {"announcement_from": issuance year, "adoption_at": effective year}
    phase_windows: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict) -> Pronouncement:
        window = raw.get("effective_window", [])
        return cls(
            id=str(raw["id"]),
            issuer=str(raw.get("issuer", "")),
            number=str(raw.get("number", "")),
            title=str(raw.get("title", "")),
            era_first_citable=str(raw.get("era_first_citable", "")),
            topics=tuple(raw.get("topics", ())),
            provenance=Provenance.from_dict(raw.get("provenance", {})),
            effective_window=(
                int(window[0]) if window else 0,
                int(window[1]) if len(window) > 1 and window[1] else None,
            ),
            phase_windows=dict(raw.get("phase_windows", {})),
        )


@dataclass(frozen=True)
class CompanyOverride:
    """A persona-pinned name. The only company names in the package;
    each is population-checked by the name-form validator (§7.4)."""

    name: str
    ticker: str | None = None


def load_underlyings(root: Path | None = None) -> dict[str, tuple[EntityRecord, ...]]:
    """Underlying entity sets by file stem (rates, currencies,
    commodities, credit, equity), each sorted by id."""
    base = root if root is not None else paths.UNDERLYINGS_DIR
    sets: dict[str, tuple[EntityRecord, ...]] = {}
    for path in paths.json_files(base):
        data = load_json(path)
        records = tuple(
            sorted(
                (EntityRecord.from_dict(r) for r in data.get("records", [])),
                key=lambda r: r.id,
            )
        )
        sets[path.stem] = records
    return sets


def load_institutions(root: Path | None = None) -> tuple[EntityRecord, ...]:
    """Exchanges, clearing venues, and counterparties as entities."""
    path = (root if root is not None else paths.ENTITIES_DIR) / "institutions.json"
    if not path.is_file():
        return ()
    data = load_json(path)
    return tuple(
        sorted(
            (EntityRecord.from_dict(r) for r in data.get("records", [])),
            key=lambda r: r.id,
        )
    )


def load_pronouncements(root: Path | None = None) -> tuple[Pronouncement, ...]:
    path = (root if root is not None else paths.ENTITIES_DIR) / "pronouncements.json"
    if not path.is_file():
        return ()
    data = load_json(path)
    return tuple(
        sorted(
            (Pronouncement.from_dict(r) for r in data.get("records", [])),
            key=lambda r: r.id,
        )
    )


def load_company_overrides(root: Path | None = None) -> tuple[CompanyOverride, ...]:
    base = root if root is not None else paths.COMPANIES_DIR
    overrides: list[CompanyOverride] = []
    for path in paths.json_files(base):
        data = load_json(path)
        for raw in data.get("records", []):
            overrides.append(
                CompanyOverride(name=str(raw["name"]), ticker=raw.get("ticker"))
            )
    return tuple(sorted(overrides, key=lambda o: o.name))


def instrument_records(root: Path | None = None) -> dict[str, list[dict]]:
    """Raw instrument composition records by class file stem.
    inventory.py types and attestation-checks them."""
    base = root if root is not None else paths.INSTRUMENTS_DIR
    by_class: dict[str, list[dict]] = {}
    for path in paths.json_files(base):
        data = load_json(path)
        by_class[path.stem] = list(data.get("records", []))
    return by_class


def class_for_index(record: EntityRecord) -> RiskClass:
    """An index instrument classes by its underlying (M34)."""
    if record.kind != "index" or record.underlying_class is None:
        raise Refusal(f"{record.id}: not an index record with an underlying class")
    return RiskClass(record.underlying_class)


def entity_set_names(root: Path | None = None) -> frozenset[str]:
    """The resolvable entity-set names a template slot may name:
    derived from the tree (underlyings files, instruments, venues)."""
    base = root if root is not None else paths.ENTITIES_DIR
    names = {p.stem for p in paths.json_files(base / "underlyings")}
    names |= {"instruments", "institutions", "pronouncements"}
    return frozenset(names)
