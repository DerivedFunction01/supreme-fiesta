"""Aliasing: state-tracked short-form reference. A filing introduces an
instrument class by its full form, then refers to it by a short alias;
both phrases stand in the document; the NO_ALIAS form never binds. The
binding is recorded in scenario state and proved from it, not prose."""

from __future__ import annotations

from derivative_user.apps.generator2.contracts import (
    Era,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.generate import _Composer


def alias_pair(record) -> tuple[str, str]:
    """A composition record's (introduction, alias) pair: the record's
    full plural form, and the definite short form filings bind to it
    ("interest rate swaps" → "the swaps")."""
    introduction = record.plural()
    short = introduction.split()[-1]
    return introduction, f"the {short}"


def _state(
    seed: int,
    era: Era,
    scenario: dict,
    instruments: tuple[InstrumentState, ...],
) -> StateRecord:
    counts = {cls: 0 for cls in RiskClass}
    for inst in instruments:
        if is_position_instrument(inst):
            counts[inst.risk_class] += 1
    return StateRecord(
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
                {"class": inst.risk_class.value, "composition": inst.composition}
                for inst in instruments
            ],
            "stub": False,
        },
    )


def _placed(seed: int, era: Era, cls: RiskClass):
    composer = _Composer(
        SpecimenRequest(seed=seed, era=era, positions={cls: PositionKind.HELD})
    )
    placed = composer.place_instruments(cls, PositionKind.HELD)
    return composer, placed[0]


def alias_specimen(seed: int, era: Era, cls: RiskClass) -> Specimen:
    """The alias-binding form: introduction phrase AND alias
    phrase, the binding recorded in state."""
    composer, record = _placed(seed, era, cls)
    introduction, alias = alias_pair(record)
    subject = composer.subj()
    holds = composer.verb("hold", "present", subject)
    hedged = composer.exposure_phrase(cls, PositionKind.HELD)
    alias_capitalized = alias[0].upper() + alias[1:]
    text = (
        f"{subject} {holds} {introduction} to manage {hedged}. "
        f"{alias_capitalized} are carried at fair value, with "
        f"changes in fair value recognized in earnings as they "
        f"occur."
    )
    scenario = {
        "family": "alias_binding",
        "class": cls.value,
        "introduction": introduction,
        "alias": alias,
        "binding": "document_level",
        "positions": {cls.value: PositionKind.HELD.value},
        "truth": f"{cls.value}_position_held",
    }
    return Specimen(
        text=text,
        state=_state(seed, era, scenario, tuple(composer.instruments)),
    )


def no_alias_specimen(seed: int, era: Era, cls: RiskClass) -> Specimen:
    """The NO_ALIAS form: full-form references only — no binding is made
    and the alias phrase never appears, so no document-level short form
    exists for a reader to resolve."""
    composer, record = _placed(seed, era, cls)
    introduction, alias = alias_pair(record)
    subject = composer.subj()
    holds = composer.verb("hold", "present", subject)
    hedged = composer.exposure_phrase(cls, PositionKind.HELD)
    text = (
        f"{subject} {holds} {introduction} to manage {hedged}. "
        f"The {introduction} are carried at fair value, with "
        f"changes in fair value recognized in earnings as they "
        f"occur."
    )
    scenario = {
        "family": "no_alias",
        "class": cls.value,
        "introduction": introduction,
        "alias": None,
        "binding": "none",
        "positions": {cls.value: PositionKind.HELD.value},
        "truth": f"{cls.value}_position_held",
    }
    return Specimen(
        text=text,
        state=_state(seed, era, scenario, tuple(composer.instruments)),
    )
