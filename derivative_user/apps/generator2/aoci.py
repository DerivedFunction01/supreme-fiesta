"""AOCI and era-transition families (plan step 6f, E6 + E2(e)).

Accumulated other comprehensive income is where discontinued
hedges leave their residue, and the register prices that residue
by a three-part signature (final-pass M10, coverage F13): a
nonzero reclassification out of AOCI, zero current-period OCI
recognition, and no current fair-value-table position. This
module carries the families that realize the signature and its
neighbours:

- the AOCI-residue specimen: reclassification prose over a state
  proving no live position — the discontinued instrument stands
  in the scenario as history, never in the instruments, because
  the residue is exactly what remains when the position is gone;
- the non-derivative AOCI specimen: pension, securities, and
  translation components — AOCI prose that is never evidence for
  any class, generated deliberately so the distinction is priced
  against specimens, not asserted;
- the adoption/transition specimen (E2(e)): the FAS 133
  adoption frame the fas133 era register declares as its
  exclusive form — the cumulative-effect adjustment recorded in
  AOCI at adoption, which is also M10's FAS 133
  transition-adjustment line. The frame text is the register's
  own, filled from the register data, so the era's declared form
  is what renders.

The table kinds that display AOCI (the reclassification table)
are the table engine's (step 6c); these are the prose families.
"""

from __future__ import annotations

from derivative_user.apps.generator2.contracts import (
    Era,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
)
from derivative_user.apps.generator2.eras import load_register, register_version
from derivative_user.apps.generator2.generate import _Composer
from derivative_user.apps.generator2.inventory import load_compositions

_COMPOSITIONS = load_compositions()

_INCOME_LOCATIONS = (
    "interest expense",
    "other nonoperating income",
    "selling, general and administrative expense",
)


def _empty_state(seed: int, era: Era, scenario: dict) -> StateRecord:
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


def _services(seed: int, era: Era, cls: RiskClass, kind: PositionKind):
    """A composer borrowed for its services (subject, date, verb
    engine, seeded draw). Its document is never composed; the
    families here assemble their own text and state."""
    return _Composer(SpecimenRequest(seed=seed, era=era, positions={cls: kind}))


def adoption_specimen(seed: int, era: Era) -> Specimen:
    """The FAS 133 adoption / cumulative-effect specimen.

    The frame is the fas133 register's exclusive adoption form,
    read from the register data and filled with the drawn
    cumulative-effect amount. No other era's register declares
    the form, so the family refuses every other era — an
    adoption specimen is an artifact of the transition itself.
    """
    if era is not Era.FAS133:
        raise ValueError(
            "the adoption frame is the fas133 register's "
            "exclusive form; no other era declares it"
        )
    register = load_register(era)
    frame = next(
        (
            candidate
            for candidate in register.exclusive_frames
            if "adoption" in candidate
        ),
        None,
    )
    if frame is None:  # pragma: no cover - the register carries it
        raise ValueError("the fas133 register declares no adoption frame")
    composer = _services(seed, era, RiskClass.IR, PositionKind.NONUSE)
    amount = composer.rng.randint(1, 85)
    text = frame.format(amount=f"${amount} million")
    state = _empty_state(
        seed,
        era,
        {
            "family": "adoption_transition",
            "register_frame": frame,
            "cumulative_effect_amount": amount,
            "recorded_in": "accumulated other comprehensive income",
        },
    )
    return Specimen(text=text, state=state)


def adoption_no_adjustment_specimen(seed: int, era: Era) -> Specimen:
    """The SFAS 133 adoption form with no transition adjustment.

    The mined form (census/mined-templates-ir.md T7, FY2002):
    the standard's summary, the transition outcome stated as
    none, the embedded-derivative recognition sentence, and the
    program statement that follows it. It is a distinct state
    from the cumulative-effect form above — the scenario records
    a transition adjustment of zero, proved from the scenario,
    and the specimen places no instrument: the adoption prose is
    era-transition text, not a position. Era-bound like the
    cumulative-effect form, to the fas133 register alone.
    """
    if era is not Era.FAS133:
        raise ValueError(
            "the adoption form is the fas133 register's exclusive "
            "form; no other era declares it"
        )
    composer = _services(seed, era, RiskClass.IR, PositionKind.NONUSE)
    subject = composer.subj()
    text = " ".join(
        [
            (
                "The Financial Accounting Standards Board issued "
                "SFAS No. 133, which requires that all derivatives, "
                "including those embedded in other contracts, be "
                "recognized as assets or liabilities in the "
                "statement of financial position and measured at "
                "fair value; the accounting for changes in fair "
                "value depends on the intended use of the "
                "derivative and its designation."
            ),
            ("The adoption of SFAS No. 133 resulted in no transition adjustment."),
            (
                f"As part of its risk management program, {subject} "
                f"uses currency hedges and interest rate swaps to "
                f"hedge known market exposures."
            ),
        ]
    )
    state = _empty_state(
        seed,
        era,
        {
            "family": "adoption_no_transition_adjustment",
            "transition_adjustment": 0,
            "recorded_in": None,
        },
    )
    return Specimen(text=text, state=state)


def aoci_residue_specimen(seed: int, era: Era, cls: RiskClass) -> Specimen:
    """The discontinued-hedge reclassification tail (M10, F13).

    Three prose legs carry the priced signature: a nonzero
    reclassification from AOCI into earnings on hedging
    relationships discontinued in prior periods; zero
    current-period OCI recognition, stated; and no current
    position, stated and proved — the state record places no
    instrument, and the discontinued instrument stands in the
    scenario as history with its composition named.
    """
    if era is Era.PRE2001:
        raise ValueError(
            "the AOCI residue family is a FAS 133 hedge-"
            "accounting artifact; the pre2001 register carries "
            "no discontinued-hedge residue"
        )
    composer = _services(seed, era, cls, PositionKind.NONUSE)
    subject = composer.subj()
    amount = composer.rng.randint(1, 60)
    location = composer.rng.choice(_INCOME_LOCATIONS)
    composition = next(
        record.key for record in _COMPOSITIONS.values() if record.risk_class is cls
    )
    reclassified = composer.engine.place("reclassify", "past")
    text = " ".join(
        [
            (
                f"During the year ended {composer.date}, {subject} "
                f"{reclassified} ${amount} million from accumulated "
                f"other comprehensive income into {location} upon "
                f"the discontinuation of cash flow hedging "
                f"relationships in prior periods."
            ),
            (
                f"No gains or losses were recognized in other "
                f"comprehensive income during the year ended "
                f"{composer.date}, as {subject} held no derivative "
                f"instruments designated as cash flow hedges "
                f"during the period."
            ),
            (f"{subject} held no derivative instruments at {composer.date}."),
        ]
    )
    state = _empty_state(
        seed,
        era,
        {
            "family": "aoci_residue",
            "aoci": {
                "reclassified_amount": amount,
                "current_oci_recognition": 0,
                "fv_table_position": False,
                "discontinued_class": cls.value,
                "discontinued_composition": composition,
            },
        },
    )
    return Specimen(text=text, state=state)


def aoci_nonderivative_specimen(seed: int, era: Era) -> Specimen:
    """Non-derivative AOCI: never evidence, in any era (M10).

    Pension, available-for-sale securities, and foreign currency
    translation components are the AOCI population a loose read
    mistakes for derivative residue. The specimen carries one
    component's prose, names the component in its state, and
    places no instrument.
    """
    composer = _services(seed, era, RiskClass.IR, PositionKind.NONUSE)
    subject = composer.subj()
    component = composer.rng.choice(("pension", "securities", "translation"))
    if component == "pension":
        text = (
            f"Accumulated other comprehensive income includes "
            f"unrecognized pension costs, prior service costs, "
            f"and net actuarial losses arising from "
            f"{composer.possessive(subject)} defined benefit "
            f"pension and other postretirement plans, net of "
            f"related tax effects."
        )
    elif component == "securities":
        text = (
            "Accumulated other comprehensive income includes "
            "unrealized gains and losses on available-for-sale "
            "securities, net of related tax effects, which are "
            "reclassified into earnings when the securities are "
            "sold or otherwise disposed of."
        )
    else:
        text = (
            f"Accumulated other comprehensive income includes "
            f"foreign currency translation adjustments arising "
            f"from the translation of the financial statements "
            f"of {composer.possessive(subject)} foreign "
            f"subsidiaries into U.S. dollars."
        )
    state = _empty_state(
        seed,
        era,
        {
            "family": "aoci_nonderivative",
            "truth": "never_evidence",
            "aoci_component": component,
        },
    )
    return Specimen(text=text, state=state)
