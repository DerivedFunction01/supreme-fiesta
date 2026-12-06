"""The issuer and own-share instrument family (step 6e, item E7).

Intent 20's truth is decided by facts, not prose families: the
side the firm stands on, its accounting classification, and —
for embedded features — bifurcation (step 6a's contracts facts).
This module realizes the EQ issuer/warrant forms the coverage
record priced as partial (F17 remainder, F18), each specimen's
state carrying the facts its truth is decided by:

- The equity-classified issued warrant: an instrument the firm
  issued on its own shares, equity-classified — the `eq.issuer`
  truth (R-B2 v4): the state proves an issuer instrument and no
  position.
- The liability-classified issued warrant: the same prose family
  with the classification fact flipped — a freestanding own-share
  instrument the filing liability-classifies as a derivative is
  an eq position (R-B2's priced exception), and the state proves
  exactly that split. The liability form carries the alt's
  w_emb stock's forms: fair-value determination, remeasurement
  through earnings, and down-round features (the sets the final
  pass inventoried in `main/old/bert/template/w_emb.py`:
  warrant_fv_determination, warrant_remeasurement,
  down_round_features, warrant_liability_reasons).
- The convertible family: issued convertible notes with an
  equity component — the conversion feature equity-classified,
  the instrument an issuer instrument, not a position.
- PRIDES units (matrix M16, the eq.issuer boundary's named hard
  form): a senior note plus a freestanding forward purchase
  contract obligating the holder to purchase the issuer's stock,
  with an express not-a-derivative statement in the EITF 00-19
  form. The forward purchase contract is the state instrument:
  issued, own-share, equity-classified — an issuer instrument.
- The held warrant (R-D6): a warrant the firm holds on another
  firm's stock is an eq position, held unexercised at the
  anchor. The trap pair (M30) realizes it twice — recorded at
  fair value, and unrecorded on collectability grounds — with
  identical instrument state: non-recognition is a measurement
  event, not the position's absence, and the pair's states prove
  the two proses are one truth.
- Step 6m (mined EQ constructions, census
  mined-templates-eq.md): puts the firm sold on its own shares
  under a repurchase program, expired unexercised (T1); warrants
  issued as one leg of a convertible preferred unit (T2); and
  the PRIDES settlement leg, the forward purchase contract
  exited by share delivery (T5). The remaining mined
  constructions stand in `derivative_user.apps.generator2.eqforms` (held side) and
  `derivative_user.apps.generator2.eqprograms` (own-share programs and structured
  issuer constructions).

Composition keys for the convertible note and the forward
purchase contract are named here ahead of the composition
inventory's carry (lane 6d's E4 owns the inventory); the state
shapes do not depend on the inventory loader.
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

    The classification fact is the specimen's variable: equity
    classification proves the issuer truth; derivative (liability)
    classification proves an eq position under R-B2's exception.
    Any other classification is not a priced form of this family.
    """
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
    """A PRIDES unit: the eq.issuer boundary's hard form (M16).

    A senior note plus a freestanding forward purchase contract
    obligating the holder to purchase the issuer's stock, with
    the express not-a-derivative statement. The forward purchase
    contract is the state instrument — issued, own-share,
    equity-classified — and proves the issuer truth.
    """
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

    The repurchase-program leg: the firm wrote puts obligating
    it to repurchase its own stock, and the puts expired
    unexercised. The instrument is issued, own-share, and
    equity-classified, so the state proves the issuer truth and
    no position — the expiry is the position kind, and an issuer
    instrument carries no position at any kind (R-B10). The form
    is attested pre-2001 only (CIK 792985, FY2000); the era gate
    refuses the later registers.
    """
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

    The warrant is one leg of a preferred-stock unit issued for
    cash: issuer-side paper, equity-classified, proving the
    issuer truth and no position. Attested pre-2001 only
    (CIK 906347, FY2000).
    """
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

    The forward purchase contracts of `prides_specimen` mature:
    the holders pay, the issuer delivers shares, and the fact is
    attested as a share issuance in the equity rollforward. The
    state instrument is the same forward purchase contract,
    exited — an issuer instrument at any position kind. Attested
    in the fas133 register (CIK 59558, FY2005 specimen).
    """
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
    """A warrant the firm holds on another firm's stock (R-D6).

    The pair form: `recorded` selects the prose — carried at
    fair value, or unrecorded on collectability grounds — and
    nothing else. The instrument state is identical across the
    pair, which is the trap's proof: non-recognition does not
    negate the holding.
    """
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
