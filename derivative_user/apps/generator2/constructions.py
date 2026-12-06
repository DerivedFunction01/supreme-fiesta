"""Construction families: the instrument menu (plan step 6f, E2).

The menu construction (final-pass M19, lane 14's instrument-menu
family): a disclosure sentence listing instrument nouns from one
class's set, closed by a position term — "Derivative instruments,
including interest rate swaps, caps, floors and collars, with
aggregate notional amounts of…" — priced by pairwise clique, not
wide-window span. Its template source is generator2's own
archetype stock. The realization here lists the class's full
composition set from the inventory and places every listed
instrument in the state record, so the state proves the listed
instruments as a set: a noun in the prose with no instrument
behind it, or an instrument placed but not listed, is a
construction defect this form cannot produce.

Two register constructions stand here beside the menu (M31):
the de minimis present-use form (R-D7) — a held position whose
aggregate amount is small, the amount carrying no truth weight —
and the cross-class presence form (R-D8) — a position of one
class realized inside another class's section, the section's
class untouched in state.

The compound-context realization (F26) also stands here: the
inventory's 97 compound contexts (a modifier over a head base —
"conditional variance swap") are consumed by a sentence
builder that realizes the compound instrument form over a
placed composition whose base the context's head names, the
state naming the cell and the composition it rides.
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

    Every composition in the class's set is listed and placed;
    the closing position term is the aggregate notional at the
    composer's statement date.
    """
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

    The frame family's record gates the realization (family
    `menu`, notes, the held/designated roles); the state record
    carries the listed set by composition key, so the listed set
    is provable without reading the prose.
    """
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
    """A compound-context instrument realized over a placed
    composition (F26).

    The compound contexts are modifier-over-head instrument
    forms ("conditional variance swap", "asian option"). The
    builder places the class's instruments, selects a context
    whose head base names one of the placed compositions'
    bases, and realizes the compound form in a sentence over
    that composition. The state names the context's cell and
    the composition the compound form rides, so the realization
    is provable without reading the prose. A draw placing no
    composition any context heads is refused, naming the class.
    """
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

    The register's de minimis rule: presence is presence at any
    amount — a small aggregate states a position, and the amount
    decides nothing. The specimen places the class's instruments
    with notionals drawn small (the aggregate stays in single
    digits of $ millions), states the holding and the aggregate,
    and its state proves the position from the instruments; the
    scenario names the de minimis form so the priced truth —
    position held, amount notwithstanding — travels with it.
    """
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
    """A position of one class inside another class's section (R-D8).

    The named construction: the prose runs under the judged
    class's section heading and realizes the present class's
    position there. The state proves the present class's
    position and proves nothing for the judged class — section
    placement is not class evidence, and the scenario names
    both classes so the construction is checkable from state.
    """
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
