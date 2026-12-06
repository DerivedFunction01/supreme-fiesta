"""Designation-status and manner families (plan step 6f, E2).

The register's designation vocabulary stood in the era registers
as data the composer did not consume (coverage F11): a firm can
hold instruments it never designated, and that truth — never-
designated — is a different state from dedesignation, which is an
event (register R-B6: "not designated" is never "dedesignated";
the DEDESIGNATED flag is an event read). This module carries the
families that realize those distinctions:

- the not-designated family: never-designated language for a held
  class, realized in the co-occurrence composer for held classes
  that carry no designation (frame family `not_designated`,
  fas133 forward — the designation regime's eras);
- the designation event forms (final-pass M18): lane 14's event-
  form inventory for dedesignate/discontinue realizations — the
  de-designation stems, the discontinuation stems, the cessation
  stems (ceased / lost / criteria failure), and the designation
  phrases (cash flow / fair value hedge) — with the bare
  `designation` term dropped as unanchored and "discontinued
  hedge accounting" the one contiguous construction;
- the pre-2001 dedesignation specimens (F3, ruled): the
  DEDESIGNATED flag is a substance flag under R-B6, valid before
  2001 — a position held at the anchor was hedge-accounted and
  then ceased to be, the instrument remaining held — in both
  attested forms, the event predating the anchor year and the
  event falling in-year;
- the documentation-failure framing pair (final-pass M31, R-B6's
  priced specimens): the same documentation failure framed by the
  filer as non-qualification from inception (no flag) or as
  discontinuation (flag set) — the filer's framing of the failure
  is the discriminator, so the pair's state differs exactly on the
  flag;
- the classification-prose trap (final-pass M11): accounting-
  classification prose that mentions trading categories in the
  classification sense. It must not read as a no-trading
  statement: the specimen's state carries trading stance silent
  and no no-trading statement, whatever the prose's surface. (The
  genuine no-trading form — the persona's stated no-trading fact
  realized by the purpose family — is the composer's, in
  `derivative_user.apps.generator2.sentences`.)

Every family's truth is proved from its state record, never from
a prose read.
"""

from __future__ import annotations

import random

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

# Lane 14's designation event-form inventory (M18): the distinct
# stems of the family's 22 base leaves (the remaining leaves are
# NEAR-width tuning companions of these stems). The bare term
# `designation` is dropped as unanchored; "discontinued hedge
# accounting" is the one contiguous construction in the set.
EVENT_FORMS = (
    "dedesignated",
    "de_designated",
    "de_designation",
    "removed_designation",
    "discontinued_hedge_accounting",
    "discontinuance_of_hedge_accounting",
    "discontinued_hedging",
    "ceased_hedge_accounting",
    "lost_hedge_accounting",
    "criteria_failure",
    "designated_cash_flow_hedge",
    "designated_fair_value_hedge",
)

# The pre-2001 dedesignation forms (F3): where the cessation
# event falls against the anchor (fiscal) year.
FORM_PRIOR_EVENT = "prior_event"
FORM_IN_YEAR_EVENT = "in_year_event"
PRE2001_DEDESIG_FORMS = (FORM_PRIOR_EVENT, FORM_IN_YEAR_EVENT)

# The documentation-failure framings (M31): the same failure, two
# filer framings, two different states.
FRAMING_NONQUALIFICATION = "nonqualification"
FRAMING_DISCONTINUATION = "discontinuation"
FRAMINGS = (FRAMING_NONQUALIFICATION, FRAMING_DISCONTINUATION)


def doc_failure_dedesignated(framing: str) -> bool:
    """The flag the framing carries: the pair's discriminator.

    A documentation failure framed as non-qualification from
    inception sets no flag — the instruments never qualified, so
    there is no designation event to read. The same failure
    framed by the filer as a discontinuation of hedge accounting
    is a designation event, and the flag is set (R-B6).
    """
    if framing == FRAMING_NONQUALIFICATION:
        return False
    if framing == FRAMING_DISCONTINUATION:
        return True
    raise ValueError(
        f"unknown documentation-failure framing {framing!r}; "
        f"the priced framings are {FRAMINGS}"
    )


def _article(noun_phrase: str) -> str:
    return "an" if noun_phrase[0].lower() in "aeiou" else "a"


def not_designated_sentence(c, cls: RiskClass) -> str:
    """Never-designated language for a held class (F11).

    The class's instruments are held and were never designated;
    the sentence is the not-designated family, distinct from any
    dedesignation event — nothing is removed, because nothing was
    designated. The fas161 register's form ("not designated as
    hedging instruments", economic hedges) is one variant; the
    plain never-designated forms serve every designation-regime
    era the frame family allows.
    """
    placed = c.place_instruments(cls, PositionKind.HELD)
    record = placed[0]
    subject = c.subj()
    variant = c.rng.randrange(3)
    if variant == 0:
        designate = c.verb("designate", "present", subject, negated=True)
        return (
            f"{subject} {designate} its {record.plural()} as "
            f"hedging instruments; the instruments are carried at "
            f"fair value, with changes in fair value recognized in "
            f"earnings as they occur."
        )
    if variant == 1 and c.request.era is not Era.FAS133:
        hedged = c.exposure_phrase(cls, PositionKind.HELD)
        return (
            f"Derivatives not designated as hedging instruments, "
            f"including economic hedges of {hedged}, are carried "
            f"at fair value with changes recognized in earnings."
        )
    held_form = c.engine.place("hold", "past_participle")
    return (
        f"None of {c.possessive(subject)} {record.plural()} are "
        f"designated as hedging instruments; the instruments are "
        f"{held_form} for economic hedging purposes and are "
        f"carried at fair value through earnings."
    )


def dedesignation_event_sentence(c, cls: RiskClass, form: str) -> str:
    """One event form from lane 14's inventory (M18).

    The position is held; the form realizes the designation event
    the state record's flag reads. `form` is one of EVENT_FORMS.
    """
    placed = c.place_instruments(cls, PositionKind.HELD)
    record = placed[0]
    subject = c.subj()
    if form == "dedesignated":
        verb = c.verb("dedesignate", "past", subject)
        return (
            f"During the year ended {c.date}, {subject} {verb} "
            f"{_article(record.phrase())} {record.phrase()} as a "
            f"hedging instrument; the instrument remains "
            f"outstanding and is carried at fair value through "
            f"earnings."
        )
    if form == "de_designated":
        # The hyphenated surface form is attested era vocabulary
        # (the fas133 register's exclusive set), carried as frame
        # text; it is not a paradigm crossing.
        return (
            f"During the year ended {c.date}, {subject} "
            f"de-designated {_article(record.phrase())} "
            f"{record.phrase()} and discontinued hedge accounting "
            f"prospectively for the related hedged item."
        )
    if form == "removed_designation":
        removed = c.verb("remove", "past", subject)
        return (
            f"During the year ended {c.date}, {subject} {removed} "
            f"the designation of {_article(record.phrase())} "
            f"{record.phrase()} as a hedging instrument; the "
            f"instrument remains outstanding at fair value."
        )
    if form == "discontinued_hedge_accounting":
        # The one contiguous construction in the inventory.
        return (
            f"During the year ended {c.date}, {subject} "
            f"discontinued hedge accounting for "
            f"{_article(record.phrase())} {record.phrase()}; the "
            f"instrument remains outstanding and is carried at "
            f"fair value through earnings."
        )
    if form == "de_designation":
        return (
            f"During the year ended {c.date}, {subject} recorded "
            f"the de-designation of {_article(record.phrase())} "
            f"{record.phrase()}; the instrument remains "
            f"outstanding and is carried at fair value through "
            f"earnings."
        )
    if form == "discontinuance_of_hedge_accounting":
        return (
            f"During the year ended {c.date}, {subject} effected "
            f"the discontinuance of hedge accounting for "
            f"{_article(record.phrase())} {record.phrase()}; the "
            f"instrument remains outstanding at fair value."
        )
    if form == "discontinued_hedging":
        return (
            f"During the year ended {c.date}, {subject} "
            f"discontinued hedging activities involving its "
            f"{record.plural()}; the instruments remain "
            f"outstanding and are carried at fair value through "
            f"earnings."
        )
    if form == "ceased_hedge_accounting":
        return (
            f"During the year ended {c.date}, {subject} ceased "
            f"hedge accounting for {_article(record.phrase())} "
            f"{record.phrase()}; the instrument remains "
            f"outstanding and is carried at fair value through "
            f"earnings."
        )
    if form == "lost_hedge_accounting":
        return (
            f"During the year ended {c.date}, "
            f"{c.possessive(subject)} {record.phrase()} lost "
            f"hedge accounting treatment; the instrument remains "
            f"outstanding and is carried at fair value through "
            f"earnings."
        )
    if form == "criteria_failure":
        return (
            f"During the year ended {c.date}, {subject} "
            f"determined that {_article(record.phrase())} "
            f"{record.phrase()} no longer met the criteria for "
            f"hedge accounting; hedge accounting was discontinued "
            f"prospectively, and the instrument remains "
            f"outstanding at fair value."
        )
    if form in ("designated_cash_flow_hedge", "designated_fair_value_hedge"):
        # Lane 14's designation phrases (D5): the statement of
        # the designation itself, in the attested contiguous
        # form — "designated as a cash flow hedge" / "designated
        # as a fair value hedge".
        designated = c.verb("designate", "past", subject)
        kind = "cash flow" if form == "designated_cash_flow_hedge" else "fair value"
        hedged = c.exposure_phrase(cls, PositionKind.HELD)
        return (
            f"During the year ended {c.date}, {subject} "
            f"{designated} {_article(record.phrase())} "
            f"{record.phrase()} as a {kind} hedge of {hedged}; "
            f"the instrument remains outstanding."
        )
    raise ValueError(
        f"unknown designation event form {form!r}; the inventory is {EVENT_FORMS}"
    )


def _state(
    *,
    seed: int,
    era: Era,
    scenario: dict,
    instruments: tuple[InstrumentState, ...] = (),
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


def documentation_failure_specimen(
    seed: int, era: Era, cls: RiskClass, framing: str
) -> Specimen:
    """The documentation-failure pair, one framing per specimen.

    The stem is identical across the pair — the hedge
    documentation for the class's instrument did not satisfy the
    designation regime's documentation requirements — and the
    filer's framing of that failure decides the state: framed as
    non-qualification from inception, no DEDESIGNATED flag;
    framed as a discontinuation, the flag is set (M31, R-B6's
    priced specimens: U.S. Bancorp 36104 FY2006 against FSA
    913357 FY2004).
    """
    flag = doc_failure_dedesignated(framing)
    if era is Era.PRE2001:
        raise ValueError(
            "a documentation failure is a designation-regime "
            "event; the pre2001 register carries no designation "
            "regime for it to fail under"
        )
    composer = _Composer(
        SpecimenRequest(seed=seed, era=era, positions={cls: PositionKind.HELD})
    )
    placed = composer.place_instruments(cls, PositionKind.HELD)
    record = placed[0]
    subject = composer.subj()
    stem = (
        f"During the year ended {composer.date}, {subject} "
        f"determined that the formal documentation for "
        f"{_article(record.phrase())} {record.phrase()} did not "
        f"satisfy the documentation requirements for hedge "
        f"accounting at the inception of the hedging relationship"
    )
    if framing == FRAMING_NONQUALIFICATION:
        text = (
            stem + "; accordingly, the instrument did not qualify for "
            "hedge accounting from its inception, and its changes "
            "in fair value were recognized in earnings in each "
            "period presented."
        )
    else:
        text = (
            stem + f"; {subject} discontinued hedge accounting for the "
            "instrument from that date, and subsequent changes in "
            "its fair value are recognized in earnings as they "
            "occur."
        )
    placed_state = next(i for i in composer.instruments if i.composition == record.key)
    instrument = InstrumentState(
        risk_class=cls,
        composition=record.key,
        position=PositionKind.HELD,
        stance=placed_state.stance,
        designated=False,
        dedesignated=flag,
    )
    state = _state(
        seed=seed,
        era=era,
        scenario={
            "family": "documentation_failure",
            "framing": framing,
            "class": cls.value,
        },
        instruments=(instrument,),
    )
    return Specimen(text=text, state=state)


def pre2001_dedesignation_specimen(
    seed: int,
    era: Era,
    cls: RiskClass,
    form: str,
    *,
    fiscal_year: int = 1997,
) -> Specimen:
    """Pre-2001 dedesignation, in both attested forms (F3).

    Ruled: the DEDESIGNATED flag is valid pre-2001 — a substance
    flag under R-B6 semantics, not a FAS 133 term-of-art. A
    position held at the anchor was hedge-accounted and then
    ceased to be, by an event the filing states, the instrument
    remaining held. The prose is the pre-133 substance register
    (accounted for as a hedge; ceased hedge accounting; carried
    at market value), not designation-regime vocabulary.

    The two forms differ in where the event falls:

    - `prior_event`: the cessation predates the anchor year —
      the swap ceased hedge accounting in an earlier year and
      was still held at the anchor year-end (the Ball Corp
      1996/1997 shape: event 1995, held at both year-ends);
    - `in_year_event`: the instrument was designated and moved
      to mark-to-market within the anchor year itself (the
      Dominion Resources 2000 shape).

    State proves designated-then-ceased with the instrument
    still held at the anchor: designated and dedesignated both
    set, position HELD, the event year named in the scenario —
    distinct from never-designated (no flags) and from expiry
    or termination (no held position at the anchor).
    """
    if era is not Era.PRE2001:
        raise ValueError(
            "the pre-2001 dedesignation family stands under the "
            f"pre2001 register only; {era.value} is not a form of it"
        )
    if form not in PRE2001_DEDESIG_FORMS:
        raise ValueError(
            f"unknown pre-2001 dedesignation form {form!r}; "
            f"the forms are {PRE2001_DEDESIG_FORMS}"
        )
    if not 1996 <= fiscal_year <= 2000:
        raise ValueError(
            f"fiscal_year {fiscal_year} is outside the pre2001 "
            "register's year band (1996-2000)"
        )
    rng = random.Random(f"pre2001-dedesig|{seed}|{cls.value}|{form}")
    if form == FORM_PRIOR_EVENT:
        event_year = fiscal_year - rng.randint(1, 3)
        entry_year = event_year - rng.randint(1, 3)
    else:
        event_year = fiscal_year
        entry_year = fiscal_year
    composer = _Composer(
        SpecimenRequest(
            seed=seed,
            era=era,
            positions={cls: PositionKind.HELD},
            fiscal_year=fiscal_year,
        )
    )
    placed = composer.place_instruments(cls, PositionKind.HELD)
    record = placed[0]
    subject = composer.subj()
    hedged = composer.exposure_phrase(cls, PositionKind.HELD)
    placed_state = next(i for i in composer.instruments if i.composition == record.key)
    if form == FORM_PRIOR_EVENT:
        text = (
            f"{subject} entered into {_article(record.phrase())} "
            f"{record.phrase()} in {entry_year}, which was "
            f"accounted for as a hedge of {hedged}. In "
            f"{event_year}, the {record.phrase()} ceased hedge "
            f"accounting and was thereafter carried at market "
            f"value, with changes in market value recognized in "
            f"earnings. The {record.phrase()} remained "
            f"outstanding at December 31, {fiscal_year}."
        )
    else:
        text = (
            f"Early in {fiscal_year}, {subject} designated "
            f"{_article(record.phrase())} {record.phrase()} as a "
            f"hedge of {hedged}. Later in {fiscal_year}, "
            f"{subject} discontinued that treatment, and the "
            f"{record.phrase()} was thereafter carried at market "
            f"value, with changes in market value recognized in "
            f"earnings. The {record.phrase()} remained "
            f"outstanding at December 31, {fiscal_year}."
        )
    instrument = InstrumentState(
        risk_class=cls,
        composition=record.key,
        position=PositionKind.HELD,
        stance=placed_state.stance,
        designated=True,
        dedesignated=True,
        entry_year=entry_year,
        maturity_year=fiscal_year + rng.randint(1, 5),
    )
    state = _state(
        seed=seed,
        era=era,
        scenario={
            "family": "pre2001_dedesignation",
            "form": form,
            "class": cls.value,
            "anchor_year": fiscal_year,
            "event_year": event_year,
            "entry_year": entry_year,
            "designated_then_ceased": True,
            "truth": f"{cls.value}_position_held_dedesignated",
        },
        instruments=(instrument,),
    )
    return Specimen(text=text, state=state)


def classification_trap_specimen(seed: int, era: Era) -> Specimen:
    """Accounting-classification prose that is not a no-trading
    statement (M11's named residual false class).

    The prose classifies securities and derivative instruments in
    the accounting sense — trading, available-for-sale, and
    held-to-maturity categories; instruments recorded at fair
    value — and the word "trading" in it is a classification
    label, not a stance. The state record carries the truth the
    manner spotter must not override: trading stance silent, no
    no-trading statement made, no position placed. A specimen of
    the genuine form (the persona's stated no-trading fact) is
    the composer's purpose family, not this one.
    """
    composer = _Composer(
        SpecimenRequest(
            seed=seed,
            era=era,
            positions={RiskClass.IR: PositionKind.NONUSE},
        )
    )
    subject = composer.subj()
    classifies = composer.verb("classify", "present", subject)
    variant = composer.rng.randrange(2)
    if variant == 0:
        text = (
            f"{subject} {classifies} its marketable securities as "
            f"trading, available-for-sale, or held-to-maturity at "
            f"the time of purchase. Unrealized gains and losses "
            f"on trading securities are included in earnings; "
            f"unrealized gains and losses on available-for-sale "
            f"securities are reported in accumulated other "
            f"comprehensive income until realized."
        )
    else:
        recorded = composer.engine.place("record", "past_participle")
        text = (
            f"Derivative instruments are {recorded} on the "
            f"balance sheet as assets or liabilities at fair "
            f"value, classified according to the nature of the "
            f"underlying exposure and the remaining maturity of "
            f"the contract. Securities classified as trading are "
            f"carried at fair value, with unrealized gains and "
            f"losses recognized in current earnings."
        )
    state = _state(
        seed=seed,
        era=era,
        scenario={
            "family": "classification_trap",
            "trading_stance": "silent",
            "no_trading_statement": False,
            "truth": "classification_prose_only",
        },
    )
    return Specimen(text=text, state=state)
