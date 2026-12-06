"""The issuer and own-share instrument family (step 6e, E7).
Truth is decided by facts in state: side, accounting classification,
and bifurcation. Covers issued warrants, convertibles, PRIDES, held
warrants, and the mined sold-put, preferred-unit, settlement forms.
"""

from __future__ import annotations

import random

from derivative_user.apps.generator2.contracts import (
    Era,
    InstrumentClassification,
    InstrumentSide,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_version

_EQ = RiskClass.EQ


def _state(
    *,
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
            "family": "issuer_warrant",
        },
    )


def issued_warrant_specimen(
    seed: int,
    era: Era,
    classification: InstrumentClassification,
    *,
    fiscal_year: int = 2024,
) -> Specimen:
    """An issued own-share warrant under a named classification.
    Equity classification proves the issuer truth; liability proves an
    eq position under the R-B2 exception. Other forms are unpriced."""
    if classification not in (
        InstrumentClassification.EQUITY,
        InstrumentClassification.DERIVATIVE,
    ):
        raise ValueError(
            "the issued-warrant family is priced on the equity / "
            "liability-classified-as-derivative split (R-B2 v2–v4); "
            f"{classification.value} is not a form of it"
        )
    rng = random.Random(seed)
    shares = rng.randint(1, 900) * 1000
    price = rng.randint(2, 90)
    expiry = fiscal_year + rng.randint(1, 9)
    date = f"December 31, {fiscal_year}"
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="warrant",
        position=PositionKind.HELD,
        side=InstrumentSide.ISSUED,
        classification=classification,
        own_share=True,
        entry_year=fiscal_year - 1,
        maturity_year=expiry,
    )
    if classification is InstrumentClassification.EQUITY:
        text = (
            f"At {date}, warrants to purchase {shares:,} shares of "
            f"the Company's common stock at an exercise price of "
            f"${price} per share were outstanding; the warrants "
            f"expire in {expiry} and are classified within equity."
        )
        truth = "issuer_instrument"
    else:
        variant = rng.randrange(3)
        if variant == 0:
            # w_emb: warrant fair-value determination.
            text = (
                f"At {date}, warrants to purchase {shares:,} shares "
                f"of the Company's common stock at an exercise price "
                f"of ${price} per share were outstanding. The "
                f"warrants are classified as liabilities, as they "
                f"do not meet the conditions for equity "
                f"classification, and their fair value is "
                f"determined using an option pricing model."
            )
        elif variant == 1:
            # w_emb: warrant remeasurement.
            text = (
                f"The warrant liability is remeasured at fair value "
                f"at each reporting date, with changes in fair value "
                f"recognized in earnings. At {date}, warrants to "
                f"purchase {shares:,} shares at ${price} per share "
                f"were outstanding under the warrant agreement."
            )
        else:
            # w_emb: down-round features among the liability reasons.
            text = (
                f"The warrants contain a down-round feature that "
                f"reduces the exercise price upon a subsequent "
                f"issuance of shares below the current exercise "
                f"price of ${price} per share; accordingly the "
                f"warrants, covering {shares:,} shares and expiring "
                f"in {expiry}, are classified as a liability and "
                f"accounted for as a derivative instrument."
            )
        truth = "eq_position_liability_classified"
    scenario = {
        "family": "issuer_warrant",
        "form": "issued_warrant",
        "classification": classification.value,
        "truth": truth,
        "positions": (
            {_EQ.value: PositionKind.HELD.value}
            if truth == "eq_position_liability_classified"
            else {}
        ),
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def convertible_specimen(seed: int, era: Era, *, fiscal_year: int = 2024) -> Specimen:
    """Issued convertible notes with an equity component (F17).

    The conversion feature is equity-classified: the instrument
    is an issuer instrument, and its state proves no position.
    """
    rng = random.Random(seed)
    principal = rng.randint(50, 900)
    rate = rng.choice(["1.25", "2.00", "2.75", "3.50"])
    maturity = fiscal_year + rng.randint(3, 8)
    text = (
        f"During the year, the Company issued ${principal} million "
        f"of {rate}% convertible senior notes due {maturity}. The "
        f"notes are convertible into shares of the Company's common "
        f"stock at the holder's option. The conversion feature is "
        f"classified within equity, and the notes are not accounted "
        f"for as derivative instruments."
    )
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="convertible_note",
        position=PositionKind.HELD,
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=fiscal_year,
        maturity_year=maturity,
    )
    scenario = {
        "family": "issuer_warrant",
        "form": "convertible_equity_component",
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "issuer_instrument",
        "positions": {},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def prides_specimen(seed: int, era: Era, *, fiscal_year: int = 2024) -> Specimen:
    """A PRIDES unit: the eq.issuer boundary hard form (M16).
    Senior note plus a forward purchase contract on the issuer stock,
    with a not-a-derivative statement; the contract proves issuer truth."""
    rng = random.Random(seed)
    amount = rng.randint(25, 400)
    settlement = fiscal_year + rng.randint(2, 5)
    text = (
        f"The Company issued ${amount} million of PRIDES units, "
        f"each consisting of a senior note and a forward purchase "
        f"contract obligating the holder to purchase shares of "
        f"the Company's common stock in {settlement}. The forward "
        f"purchase contracts are classified within equity and, in "
        f"accordance with EITF 00-19, are not derivative "
        f"instruments."
    )
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="forward_purchase_contract",
        position=PositionKind.HELD,
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=fiscal_year,
        maturity_year=settlement,
    )
    scenario = {
        "family": "issuer_warrant",
        "form": "prides_unit",
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "issuer_instrument",
        "positions": {},
        "express_not_a_derivative_statement": True,
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def sold_put_specimen(seed: int, era: Era, *, fiscal_year: int = 2000) -> Specimen:
    """Put options the firm sold on its own shares (mined T1).
    Repurchase-program puts, expired unexercised; issued, own-share,
    equity-classified, so issuer truth and no position (R-B10)."""
    if era is not Era.PRE2001:
        raise ValueError(
            "the sold-put repurchase form is attested in the "
            f"pre2001 register only; {era.value} is not a form of it"
        )
    rng = random.Random(seed)
    count = rng.randint(20, 400)
    proceeds = rng.randint(1, 60)
    strike = rng.randint(10, 80)
    expiry = fiscal_year + rng.randint(1, 3)
    text = (
        f"In connection with a stock repurchase program approved "
        f"by the Board of Directors, the Company sold {count:,} "
        f"put options to a financial institution for proceeds "
        f"totaling ${proceeds} million. Each put option entitled "
        f"the holder to sell one share of the Company's common "
        f"stock to the Company at ${strike} per share, exercisable "
        f"only at maturity and expiring in {expiry}. The put "
        f"options expired without being exercised."
    )
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="equity_option",
        position=PositionKind.EXITED,
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=fiscal_year - 1,
        maturity_year=expiry,
    )
    scenario = {
        "family": "issuer_warrant",
        "form": "sold_put_own_shares",
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "issuer_instrument",
        "outcome": "expired_unexercised",
        "positions": {},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def preferred_unit_warrant_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2000
) -> Specimen:
    """Warrants issued with convertible preferred stock (mined T2).
    One leg of a preferred-stock unit issued for cash: issuer-side,
    equity-classified paper proving issuer truth and no position."""
    if era is not Era.PRE2001:
        raise ValueError(
            "the preferred-unit warrant form is attested in the "
            f"pre2001 register only; {era.value} is not a form of it"
        )
    rng = random.Random(seed)
    amount = rng.randint(10, 250)
    shares = rng.randint(100, 900) * 1000
    warrants = rng.randint(100, 900) * 100
    rate = rng.choice(["6.00", "7.25", "8.50", "9.75"])
    price = rng.randint(5, 60)
    text = (
        f"During the year, the Company received ${amount} "
        f"million in cash from an investor in exchange for "
        f"{shares:,} shares of the Company's {rate}% Convertible "
        f"Preferred Stock and warrants to purchase {warrants:,} "
        f"shares of the Company's common stock at an exercise "
        f"price of ${price} per share."
    )
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="warrant",
        position=PositionKind.HELD,
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=fiscal_year,
        maturity_year=fiscal_year + rng.randint(3, 7),
    )
    scenario = {
        "family": "issuer_warrant",
        "form": "warrant_with_convertible_preferred",
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "issuer_instrument",
        "positions": {},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def prides_settlement_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2005
) -> Specimen:
    """The settlement leg of the PRIDES units (mined T5).
    Forward purchase contracts mature: holders pay, issuer delivers
    shares; the state instrument is that contract, exited."""
    if era is not Era.FAS133:
        raise ValueError(
            "the PRIDES settlement form is attested in the "
            f"fas133 register only; {era.value} is not a form of it"
        )
    rng = random.Random(seed)
    shares = rng.randint(1, 40)
    unit = rng.choice(["FELINE PRIDES", "Upper DECS"])
    issued_year = fiscal_year - rng.randint(2, 5)
    text = (
        f"{shares} million shares of common stock were issued "
        f"during the year in connection with the settlement of "
        f"purchase contracts issued in {issued_year} in "
        f"conjunction with the {unit} financing."
    )
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="forward_purchase_contract",
        position=PositionKind.EXITED,
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=issued_year,
        maturity_year=fiscal_year,
    )
    scenario = {
        "family": "issuer_warrant",
        "form": "prides_settlement",
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "issuer_instrument",
        "positions": {},
        "express_not_a_derivative_statement": True,
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def held_warrant_specimen(
    seed: int, era: Era, *, recorded: bool, fiscal_year: int = 2024
) -> Specimen:
    """A warrant the firm holds on another firm stock (R-D6).
    `recorded` selects the prose only; instrument state is identical
    across the pair, so non-recognition does not negate the holding."""
    rng = random.Random(seed)
    shares = rng.randint(10, 500) * 1000
    price = rng.randint(2, 60)
    expiry = fiscal_year + rng.randint(1, 6)
    date = f"December 31, {fiscal_year}"
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="warrant",
        position=PositionKind.HELD,
        side=InstrumentSide.ENTERED,
        classification=InstrumentClassification.DERIVATIVE,
        own_share=False,
        entry_year=fiscal_year - 1,
        maturity_year=expiry,
    )
    if recorded:
        text = (
            f"At {date}, the Company held warrants to purchase "
            f"{shares:,} shares of the issuer's common stock at an "
            f"exercise price of ${price} per share, exercisable "
            f"through {expiry}. The warrants are carried at fair "
            f"value within other assets."
        )
    else:
        text = (
            f"The Company holds warrants to purchase {shares:,} "
            f"shares of the issuer's common stock at an exercise "
            f"price of ${price} per share, exercisable through "
            f"{expiry}. No amount has been recorded for the "
            f"warrants, as realization of any gain is dependent on "
            f"the issuer's future performance and collectability "
            f"is not assured."
        )
    scenario = {
        "family": "issuer_warrant",
        "form": "held_warrant",
        "recognition_prose": "recorded" if recorded else "unrecorded",
        "truth": "eq_position_held",
        "positions": {_EQ.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)
