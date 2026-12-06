"""Construction families: the instrument menu (plan step 6f, E2).
The menu lists a class full composition set and places every listed
instrument in state. Also here: de minimis (R-D7), cross-class
presence (R-D8), and compound-context forms (F26).
"""

from __future__ import annotations

import random
from dataclasses import replace

from derivative_user.apps.generator2.contracts import (
    Era,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StatementLocation,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.formats import amount_phrase
from derivative_user.apps.generator2.generate import _Composer
from derivative_user.apps.generator2.inventory import (
    load_compositions,
    load_compound_contexts,
    load_frame_families,
    stance_for,
)
from derivative_user.apps.generator2.sentences import initiate_sentence

_COMPOSITIONS = load_compositions()
_FAMILIES = load_frame_families()
_CONTEXTS = load_compound_contexts()

# The market-risk section heading each class's discussion runs
# under, in the filings' own section vocabulary (R-D8's judged
# class is named by its section).
_SECTION_TITLES = {
    RiskClass.IR: "Interest Rate Risk",
    RiskClass.FX: "Foreign Currency Risk",
    RiskClass.CP: "Commodity Price Risk",
    RiskClass.CR: "Credit Risk",
    RiskClass.EQ: "Equity Price Risk",
}


def _join(items: list[str]) -> str:
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def class_compositions(cls: RiskClass) -> tuple:
    """The class's composition set, in inventory order."""
    return tuple(
        record for record in _COMPOSITIONS.values() if record.risk_class is cls
    )


def menu_sentence(c, cls: RiskClass, kind: PositionKind) -> str:
    """Render the menu for one class and place its instruments.
    Every composition in the class set is listed and placed; the
    closing term is aggregate notional at the statement date."""
    records = class_compositions(cls)
    subject = c.subj()
    total = c.rng.randint(25, 2400)
    for record in records:
        c.instruments.append(
            InstrumentState(
                risk_class=cls,
                composition=record.key,
                position=kind,
                stance=stance_for(record, len(c.instruments)),
                designated=kind is PositionKind.DESIGNATED,
            )
        )
    c._placed[cls] = list(records)
    listing = _join([record.plural() for record in records])
    return (
        f"{subject} holds derivative instruments, including "
        f"{listing}, with an aggregate notional amount of "
        f"${total} million at {c.date}."
    )


def menu_specimen(
    seed: int,
    era: Era,
    cls: RiskClass,
    kind: PositionKind = PositionKind.HELD,
) -> Specimen:
    """One instrument-menu specimen for a class.
    The frame family record gates the realization; state carries the
    listed set by composition key, provable without reading prose."""
    family = _FAMILIES["menu"]
    if not family.allows(
        era=era, location=StatementLocation.NOTES, role=kind.value, cls=cls
    ):
        raise ValueError(
            f"the menu family does not allow era {era.value} in role {kind.value}"
        )
    composer = _Composer(SpecimenRequest(seed=seed, era=era, positions={cls: kind}))
    text = menu_sentence(composer, cls, kind)
    instruments = tuple(composer.instruments)
    counts = {c: 0 for c in RiskClass}
    for inst in instruments:
        if is_position_instrument(inst):
            counts[inst.risk_class] += 1
    state = StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario={
            "family": "instrument_menu",
            "class": cls.value,
            "listed": [inst.composition for inst in instruments],
            "positions": {cls.value: kind.value},
        },
        instruments=instruments,
        exposure_counts=counts,
        exposure_map={c: counts[c] > 0 for c in RiskClass},
        realized_near_pairs=(),
        json_summary={
            "derivatives": [
                {"class": inst.risk_class.value, "composition": inst.composition}
                for inst in instruments
            ],
            "stub": False,
        },
    )
    return Specimen(text=text, state=state)


def _article(noun_phrase: str) -> str:
    return "an" if noun_phrase[0].lower() in "aeiou" else "a"


def compound_context_specimen(seed: int, era: Era, cls: RiskClass) -> Specimen:
    """A compound-context instrument over a placed composition (F26).
    Builder selects a context whose head names a placed composition
    base and realizes it; a draw no context heads is refused."""
    composer = _Composer(
        SpecimenRequest(seed=seed, era=era, positions={cls: PositionKind.HELD})
    )
    placed = composer.place_instruments(cls, PositionKind.HELD)
    candidates = [
        (record, context)
        for record in placed
        for context in _CONTEXTS.values()
        if record.base == context.head_base
        or record.base.startswith(context.head_base + " ")
    ]
    if not candidates:
        raise ValueError(
            f"no compound context heads a composition placed for "
            f"class {cls.value} in this draw; placed bases are "
            f"{sorted({record.base for record in placed})}"
        )
    record, context = candidates[seed % len(candidates)]
    phrase = f"{context.modifier} {context.head_base}"
    subject = composer.subj()
    entered = composer.verb("enter", "past", subject, role="position")
    purpose = composer.rng.choice(composer.class_data(cls)["purposes"])
    text = (
        f"During the year ended {composer.date}, {subject} "
        f"{entered} into {_article(phrase)} {phrase} {purpose}. "
        f"The {phrase} is carried at fair value, with changes "
        f"in fair value recognized in earnings as they occur."
    )
    scenario = {
        "family": "compound_context",
        "cell": context.cell,
        "compound_family": context.family,
        "modifier": context.modifier,
        "head_base": context.head_base,
        "compound_phrase": phrase,
        "rides_composition": record.key,
        "class": cls.value,
        "positions": {cls.value: PositionKind.HELD.value},
        "truth": f"{cls.value}_position_held",
    }
    return Specimen(text=text, state=_state_from(composer, seed, era, scenario))


def _state_from(
    composer: _Composer,
    seed: int,
    era: Era,
    scenario: dict,
) -> StateRecord:
    instruments = tuple(composer.instruments)
    counts = {c: 0 for c in RiskClass}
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
        exposure_map={c: counts[c] > 0 for c in RiskClass},
        realized_near_pairs=(),
        json_summary={
            "derivatives": [
                {"class": inst.risk_class.value, "composition": inst.composition}
                for inst in instruments
            ],
            "stub": False,
        },
    )


def de_minimis_specimen(seed: int, era: Era, cls: RiskClass) -> Specimen:
    """A held position of de minimis aggregate amount (R-D7).
    Presence is presence at any amount: notionals are drawn small, the
    holding is stated, and state proves the position regardless."""
    composer = _Composer(
        SpecimenRequest(seed=seed, era=era, positions={cls: PositionKind.HELD})
    )
    body = initiate_sentence(composer, cls, PositionKind.HELD)
    rng = random.Random(f"de-minimis|{seed}|{cls.value}")
    composer.instruments = [
        replace(inst, notional_amount=rng.randint(1, 4))
        for inst in composer.instruments
    ]
    total = sum(inst.notional_amount for inst in composer.instruments)
    text = (
        f"{body} The aggregate notional amount of the position "
        f"was {amount_phrase(total)} at {composer.date}."
    )
    scenario = {
        "family": "de_minimis_presence",
        "rule": "R-D7",
        "de_minimis": True,
        "class": cls.value,
        "aggregate_notional_millions": total,
        "positions": {cls.value: PositionKind.HELD.value},
        "truth": f"{cls.value}_position_held",
    }
    return Specimen(text=text, state=_state_from(composer, seed, era, scenario))


def cross_class_presence_specimen(
    seed: int,
    era: Era,
    present_class: RiskClass,
    judged_class: RiskClass,
) -> Specimen:
    """A position of one class inside another class section (R-D8).
    Prose runs under the judged class heading; state proves the present
    class position and nothing for the judged class."""
    if present_class is judged_class:
        raise ValueError(
            "cross-class presence needs two distinct classes; "
            f"got {present_class.value} for both"
        )
    composer = _Composer(
        SpecimenRequest(
            seed=seed, era=era, positions={present_class: PositionKind.HELD}
        )
    )
    body = initiate_sentence(composer, present_class, PositionKind.HELD)
    text = f"{_SECTION_TITLES[judged_class]}\n{body}"
    scenario = {
        "family": "cross_class_presence",
        "rule": "R-D8",
        "present_class": present_class.value,
        "judged_class": judged_class.value,
        "section_class": judged_class.value,
        "positions": {present_class.value: PositionKind.HELD.value},
        "judged_truth": "no_position",
        "truth": f"{present_class.value}_position_held",
    }
    return Specimen(text=text, state=_state_from(composer, seed, era, scenario))
