"""Document-set forms (plan step 6f, E8).
Truths here are set properties: EX-13 delegation, combined filings,
and feeder look-through. `DocumentSet` unions document instruments
in a set record whose scenario carries the attribution.
"""

from __future__ import annotations

from dataclasses import dataclass

from derivative_user.apps.generator2.contracts import (
    Era,
    ExposureState,
    MagnitudeBand,
    Persona,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.generate import generate

_POSITION_KINDS = (
    PositionKind.HELD,
    PositionKind.DESIGNATED,
    PositionKind.EXITED,
)

_ERA_YEARS = {
    Era.PRE2001: 1999,
    Era.FAS133: 2005,
    Era.FAS161: 2011,
    Era.OFFSETTING_ASU: 2019,
}

# Docform branches (M8): B1 combined filing in first-person voice;
# B2 first-person voice over position evidence.
DOCFORMS = ("B1", "B2")


@dataclass(frozen=True)
class DocumentSet:
    """A specimen that is a set of documents, with set-level state.
    `documents` hold per-document records; `state` is their union under
    the set attribution scenario, proved and attributed from it."""

    documents: tuple[Specimen, ...]
    state: StateRecord


def assemble_set(
    seed: int, era: Era, documents: tuple[Specimen, ...], scenario: dict
) -> DocumentSet:
    """Assemble a document set state from its documents.
    Counts and map derive from the union of document instruments; the
    scenario is the caller attribution record, the pair seam."""
    instruments = tuple(
        inst for document in documents for inst in document.state.instruments
    )
    counts = {cls: 0 for cls in RiskClass}
    for inst in instruments:
        if is_position_instrument(inst):
            counts[inst.risk_class] += 1
    state = StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario=scenario,
        instruments=instruments,
        exposure_counts=counts,
        exposure_map={cls: counts[cls] > 0 for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={
            "derivatives": [
                {
                    "class": inst.risk_class.value,
                    "composition": inst.composition,
                    "position": inst.position.value,
                }
                for inst in instruments
            ],
            "stub": False,
        },
    )
    return DocumentSet(documents=documents, state=state)


def _empty_document_state(seed: int, era: Era, scenario: dict) -> StateRecord:
    counts = {cls: 0 for cls in RiskClass}
    return StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario=scenario,
        instruments=(),
        exposure_counts=counts,
        exposure_map={cls: False for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={"derivatives": [], "stub": False},
    )


def ex13_set(
    seed: int, era: Era, positions: dict[RiskClass, PositionKind]
) -> DocumentSet:
    """A delegating primary stub plus the EX-13 substance (M9, R-B4).
    Primary carries nothing and proves no position; the exhibit is a
    full specimen, and the set attributes every class to it."""
    exhibit = generate(SpecimenRequest(seed=seed, era=era, positions=positions))
    primary_text = (
        "The information required by this item is incorporated "
        "by reference to the information under the caption "
        '"Derivative Instruments and Hedging Activities" in '
        "Exhibit 13 to this annual report, which is incorporated "
        "herein by reference. No derivative positions are stated "
        "in this document."
    )
    primary = Specimen(
        text=primary_text,
        state=_empty_document_state(
            seed,
            era,
            {
                "role": "primary",
                "delegates_to": "ex13",
                "carries": [],
            },
        ),
    )
    carried = sorted(
        cls.value for cls, kind in positions.items() if kind in _POSITION_KINDS
    )
    scenario = {
        "form": "ex13_delegation",
        "evidence_document": "ex13",
        "documents": [
            {"role": "primary", "carries": []},
            {"role": "ex13", "carries": carried},
        ],
    }
    return assemble_set(seed, era, (primary, exhibit), scenario)


def _registrant_persona(
    name: str, era: Era, positions: dict[RiskClass, PositionKind]
) -> Persona:
    held = {cls for cls, kind in positions.items() if kind in _POSITION_KINDS}
    return Persona(
        name=name,
        industry="combined filing registrant",
        era=era,
        fiscal_year=_ERA_YEARS[era],
        exposures={
            cls: ExposureState(
                MagnitudeBand.MATERIAL if cls in held else MagnitudeBand.NONE
            )
            for cls in RiskClass
        },
        policy_coverage="full",
        # Hedge accounting is firm-level: a registrant stating any
        # designated class applies it; each document records its projection.
        hedge_accounting=any(
            kind is PositionKind.DESIGNATED for kind in positions.values()
        ),
    )


def _first_person_document(
    seed: int,
    era: Era,
    name: str,
    positions: dict[RiskClass, PositionKind],
) -> Specimen:
    """Generate one registrant document in first-person voice.
    Seed advances until state carries the first-person subject form;
    search is bounded, deterministic in the caller seed, persona fixed."""
    persona = _registrant_persona(name, era, positions)
    for offset in range(500):
        specimen = generate(
            SpecimenRequest(
                seed=seed + offset,
                era=era,
                positions=positions,
                persona=persona,
            )
        )
        if specimen.state.scenario.get("subject") == "We":
            return specimen
    raise ValueError(
        f"no first-person draw found for registrant {name!r} "
        f"within the bounded seed search"
    )


def combined_filing_set(
    seed: int,
    era: Era,
    registrants: list[tuple[str, dict[RiskClass, PositionKind]]],
    *,
    docform: str = "B1",
) -> DocumentSet:
    """A combined-filing document set (M8, R-B13).
    `registrants` is parent first, each with its own positions; every
    instrument belongs to one registrant, positions flow up only."""
    if docform not in DOCFORMS:
        raise ValueError(
            f"unknown docform branch {docform!r}; the branches are {DOCFORMS}"
        )
    if not registrants:
        raise ValueError("a combined filing names at least one registrant")
    documents: list[Specimen] = []
    entries: list[dict] = []
    for index, (name, positions) in enumerate(registrants):
        document = _first_person_document(seed + 1000 * index, era, name, positions)
        documents.append(document)
        entries.append(
            {
                "registrant": name,
                "parent": index == 0,
                "carries": sorted(
                    cls.value
                    for cls, kind in positions.items()
                    if kind in _POSITION_KINDS
                ),
                "instruments": [
                    inst.composition for inst in document.state.instruments
                ],
                "voice": document.state.scenario.get("subject"),
            }
        )
    scenario = {
        "form": "combined_filing",
        "docform": docform,
        "parent": registrants[0][0],
        "attribution": (
            "each position is attributed to exactly one "
            "registrant; positions flow up to the parent, never "
            "down or sideways"
        ),
        "registrants": entries,
    }
    return assemble_set(seed, era, tuple(documents), scenario)


def feeder_set(
    seed: int,
    era: Era,
    master_positions: dict[RiskClass, PositionKind],
    *,
    feeder_name: str = "Feeder Fund",
    master_name: str = "Master Fund",
) -> DocumentSet:
    """A master-feeder look-through set (M8).
    Feeder states its master interest and no positions of its own; the
    master document is a full specimen, positions attribute to it."""
    master = generate(
        SpecimenRequest(
            seed=seed,
            era=era,
            positions=master_positions,
            persona=_registrant_persona(master_name, era, master_positions),
        )
    )
    feeder_text = (
        f"The {feeder_name} invests all of its investable assets "
        f"in the {master_name}, a registered investment company "
        f"with the same investment objective. The financial "
        f"statements of the {feeder_name} reflect its "
        f"proportionate share of the net assets and the results "
        f"of operations of the {master_name}, including the "
        f"master's derivative positions, which are stated in the "
        f"master's financial statements. The {feeder_name} holds "
        f"no derivative positions directly."
    )
    feeder = Specimen(
        text=feeder_text,
        state=_empty_document_state(
            seed,
            era,
            {
                "role": "feeder",
                "invests_in": master_name,
                "look_through": True,
                "carries": [],
            },
        ),
    )
    carried = sorted(
        cls.value for cls, kind in master_positions.items() if kind in _POSITION_KINDS
    )
    scenario = {
        "form": "master_feeder_look_through",
        "master": master_name,
        "feeder": feeder_name,
        "attribution": (
            "positions attribute to the master registrant; the "
            "feeder's statements carry the master's results by "
            "look-through and state no positions of their own"
        ),
        "documents": [
            {"role": "feeder", "registrant": feeder_name, "carries": []},
            {"role": "master", "registrant": master_name, "carries": carried},
        ],
    }
    return assemble_set(seed, era, (feeder, master), scenario)
