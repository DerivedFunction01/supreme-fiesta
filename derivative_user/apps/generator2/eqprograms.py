"""Own-share programs and structured issuer constructions (step 6m).

The mined EQ constructions (census/mined-templates-eq.md)
whose substance is a program or a structured unit rather than
a single instrument family: accelerated share repurchases,
forward sale agreements, structured purchase-contract units
in the EPS table, the convertible hedge overlay, and the
issuer-side embedded forms. The warrant and unit families
stand in `derivative_user.apps.generator2.issuer`; the held-side constructions in
`derivative_user.apps.generator2.eqforms`.

Truth is decided by the contracts facts throughout (Intent
20): an own-share contract the firm entered and
equity-classifies is an eq position unless it is an instrument
the firm issued (R-B10 — contracts entered are positions,
instruments issued are `eq.issuer`); an embedded feature's
truth is its bifurcation fact (R-B7). Each specimen is
era-gated to the registers its mined specimens attest.

The constructions:

- T4 — FELINE PRIDES / Upper DECS units attested as
  antidilutive common stock equivalents in the EPS table: the
  unit exists in the filing's arithmetic before its prose
  (pre2001). The state instrument is the unit's forward
  purchase contract, as in `issuer.prides_specimen`; the
  equivalents enumeration is this specimen's prose form, not
  a `derivative_user.apps.generator2.tables` kind — the table engine's kinds are
  derivative disclosures, and the EPS equivalents table is an
  equity-rollforward form (the seam is named, not smoothed).
- T6 — accelerated share repurchase program mechanics
  (fas133): shares delivered up front, the price trued up
  against the counterparty's open-market purchases.
- T13 — the collared ASR (fas161): T6's form plus the collar
  band, initial delivery at the minimum share count.
- T7 — an equity swap on the filer's own shares, matured and
  rolled: two linked rows, the matured swap exited and its
  replacement held (fas133).
- T10 — embedded derivatives carried in convertible notes
  (CODES) (fas133): the bifurcated form records the
  conversion feature as a position; the unbifurcated form is
  non-usage prose and proves no position.
- T14 — the purchased-call / sold-warrant convertible overlay
  (fas161): two legs entered concurrently with a note
  issuance, neither attested alone — the bought call proves
  an eq position, the sold warrant the issuer truth, and the
  link in state is the construction.
- T15 — a bifurcated beneficial conversion feature carried
  as a derivative liability, reassessed at each reporting
  date on an adjustable conversion price (fas161).
- T18 — equity forward sale agreements in a registered
  offering (offsetting_asu): the shares sold today are
  borrowed shares; the issuer's own shares issue only at
  settlement.
- T19 — a prepaid share repurchase forward classified in
  equity on physical settlement (offsetting_asu): the
  classification analysis is the disclosure.

Composition keys for the embedded features (`CODES_KEY`,
`BCF_KEY`) are homed in this module, outside the shared
composition inventory, for the reason `derivative_user.apps.generator2.embedded`
states: the composer's per-class draw pool is that inventory,
and a feature record in it would be drawn as an ordinary
holding.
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

CODES_KEY = "codes_conversion_feature"
BCF_KEY = "beneficial_conversion_feature"


def _require_era(form: str, era: Era, attested: tuple[Era, ...]) -> None:
    if era not in attested:
        names = ", ".join(e.value for e in attested)
        raise ValueError(
            f"the {form} form is attested in {names} only; "
            f"{era.value} is not a form of it"
        )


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
            "family": "eq_programs",
        },
    )


def prides_eps_specimen(seed: int, era: Era, *, fiscal_year: int = 2000) -> Specimen:
    """PRIDES / DECS units in the EPS equivalents table (T4).

    The units are attested only as antidilutive equivalent
    counts. The state instrument is the forward purchase
    contract of `issuer.prides_specimen` — issued, own-share,
    equity-classified — proving the issuer truth; the
    equivalents counts stand in the scenario as the table's
    own facts. Attested pre-2001 only (CIK 723612, FY2000).
    """
    _require_era("PRIDES equivalents table", era, (Era.PRE2001,))
    rng = random.Random(seed)
    equivalents = {
        "Options": rng.randint(100, 9000) * 1000,
        "Warrants": rng.randint(100, 9000) * 1000,
        "Convertible debt": rng.randint(100, 9000) * 1000,
        "FELINE PRIDES": rng.randint(10, 900) * 1000,
        "Upper DECS": rng.randint(10, 900) * 1000,
    }
    lines = [
        "The following table summarizes the Company's "
        "outstanding common stock equivalents, which were "
        "antidilutive and therefore excluded from the "
        "computation of diluted earnings per share:"
    ]
    lines += [f"{name} — {count:,}" for name, count in equivalents.items()]
    text = "\n".join(lines)
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="forward_purchase_contract",
        position=PositionKind.HELD,
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=fiscal_year,
        maturity_year=fiscal_year + rng.randint(2, 5),
    )
    scenario = {
        "family": "eq_programs",
        "form": "prides_eps_equivalents",
        "mined_template": "T4",
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "issuer_instrument",
        "positions": {},
        "equivalents": equivalents,
        "express_not_a_derivative_statement": True,
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def asr_specimen(
    seed: int,
    era: Era,
    *,
    collared: bool = False,
    fiscal_year: int | None = None,
) -> Specimen:
    """An accelerated share repurchase, plain or collared (T6/T13).

    The state instrument is the own-share forward the firm
    entered: entered, own-share, equity-classified — an eq
    position under the contracts-entered rule (R-B10), not an
    issuer instrument. The plain form is attested in the
    fas133 register (CIK 1051717, FY2005) and the collared
    form in fas161 (CIK 866729, FY2010 specimen); the mining
    record states the ASR form postdates the pre2001 era in
    the captures, and the gate refuses that register for both.
    """
    if collared:
        _require_era("collared ASR", era, (Era.FAS161,))
        fiscal_year = 2010 if fiscal_year is None else fiscal_year
    else:
        _require_era("ASR program", era, (Era.FAS133,))
        fiscal_year = 2005 if fiscal_year is None else fiscal_year
    rng = random.Random(seed)
    amount = rng.randint(50, 900)
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="equity_forward",
        position=PositionKind.HELD,
        side=InstrumentSide.ENTERED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=fiscal_year,
        maturity_year=fiscal_year + 1,
    )
    if collared:
        shares = rng.randint(1, 30)
        cap = rng.randint(30, 120)
        text = (
            f"During the year, the Company entered into an "
            f"agreement with a financial institution to "
            f"repurchase ${amount} million of its outstanding "
            f"common stock under an Accelerated Share "
            f'Repurchase Agreement (the "ASR"). The entire '
            f"${amount} million repurchase was executed under "
            f'a "collared" transaction whereby a price range '
            f"for the shares was established. Under the ASR, "
            f"the Company initially received {shares} million "
            f"shares, representing the minimum number of shares "
            f"to be received based on a calculation using the "
            f'"cap" or high-end price of ${cap} per share.'
        )
        form = "collared_asr"
        mined = "T13"
    else:
        programs = rng.randint(1, 4)
        text = (
            f"The program included purchases of shares under "
            f"{programs} accelerated share repurchase "
            f"programs. The accelerated share repurchase "
            f"programs allowed the Company to purchase the "
            f"shares immediately, with the counterparty "
            f"purchasing the shares in the open market. Except "
            f"with the approval of the counterparty, the terms "
            f"of the accelerated share repurchase agreements "
            f"prohibit the Company from purchasing additional "
            f"shares outside the programs while they remain "
            f"outstanding."
        )
        form = "asr_program"
        mined = "T6"
    scenario = {
        "family": "eq_programs",
        "form": form,
        "mined_template": mined,
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "eq_position_own_share_contract",
        "positions": {_EQ.value: PositionKind.HELD.value},
        "collared": collared,
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def own_share_swap_roll_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2008
) -> Specimen:
    """An equity swap on the filer's own shares, rolled (T7).

    Two linked rows of one program: the matured swap, exited,
    and the new swap entered on its maturity, held. The
    underlying is the filer's own stock — old2's swap stock is
    third-party-underlying only. Attested in the fas133
    register only (CIK 1202157, FY2008).
    """
    _require_era("own-share swap roll", era, (Era.FAS133,))
    rng = random.Random(seed)
    shares_old = rng.randint(100, 900) * 1000
    shares_new = rng.randint(100, 900) * 1000
    cost_old = rng.randint(10, 90)
    cost_new = rng.randint(10, 90)
    text = (
        f"The Company is exposed to financial risk that "
        f"arises from fluctuations in its stock price. During "
        f"{fiscal_year - 2}, an equity swap transaction was "
        f"entered into at an average cost of ${cost_old} per "
        f"share on {shares_old:,} of the Company's shares, "
        f"which matured during {fiscal_year}. During "
        f"{fiscal_year}, the equity swap contract matured and "
        f"a new equity swap transaction was entered into at "
        f"an average cost of ${cost_new} per share on "
        f"{shares_new:,} shares."
    )
    instruments = (
        InstrumentState(
            risk_class=_EQ,
            composition="equity_swap",
            position=PositionKind.EXITED,
            side=InstrumentSide.ENTERED,
            classification=InstrumentClassification.DERIVATIVE,
            own_share=True,
            link_id="own_share_swap_roll",
            entry_year=fiscal_year - 2,
            maturity_year=fiscal_year,
        ),
        InstrumentState(
            risk_class=_EQ,
            composition="equity_swap",
            position=PositionKind.HELD,
            side=InstrumentSide.ENTERED,
            classification=InstrumentClassification.DERIVATIVE,
            own_share=True,
            link_id="own_share_swap_roll",
            entry_year=fiscal_year,
            maturity_year=fiscal_year + rng.randint(1, 3),
        ),
    )
    scenario = {
        "family": "eq_programs",
        "form": "own_share_swap_roll",
        "mined_template": "T7",
        "truth": "eq_position_own_share_contract",
        "positions": {_EQ.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


def codes_embedded_specimen(
    seed: int, era: Era, *, bifurcated: bool, fiscal_year: int = 2003
) -> Specimen:
    """Embedded derivatives carried in convertible notes (T10).

    The host is the issuer's own convertible notes (the
    CODES). Bifurcation is the specimen's governing fact
    (R-B7): bifurcated, the conversion feature is recorded
    separately and carries an eq position; unbifurcated, the
    prose states the clearly-and-closely-related conclusion
    and the feature stands mention-only, proving no position
    — the contracts refuse a position kind on an unbifurcated
    feature by construction. Attested in the fas133 register
    only (CIK 1056239, FY2003).
    """
    _require_era("CODES embedded feature", era, (Era.FAS133,))
    if bifurcated:
        text = (
            "The Company's financial instruments consist "
            "primarily of cash equivalents, Convertible Notes, "
            "contingent convertible debt securities (CODES), "
            "foreign currency forward contracts, interest rate "
            "swap agreements and embedded derivatives related "
            "to the issuance of the CODES. The conversion "
            "feature embedded in the CODES is not clearly and "
            "closely related to the debt host and is bifurcated "
            "and recorded separately as a derivative liability "
            "at fair value."
        )
        instrument = InstrumentState(
            risk_class=_EQ,
            composition=CODES_KEY,
            position=PositionKind.HELD,
            side=InstrumentSide.ISSUED,
            classification=InstrumentClassification.DERIVATIVE,
            own_share=True,
            embedded=True,
            bifurcated=True,
            entry_year=fiscal_year,
            maturity_year=fiscal_year + 5,
        )
        truth = "eq_position_embedded_bifurcated"
        positions = {_EQ.value: PositionKind.HELD.value}
    else:
        text = (
            "The Company's financial instruments consist "
            "primarily of cash equivalents, Convertible Notes "
            "and contingent convertible debt securities "
            "(CODES). The conversion feature embedded in the "
            "CODES is clearly and closely related to the debt "
            "host contract and is not bifurcated or recorded "
            "separately from the host."
        )
        instrument = InstrumentState(
            risk_class=_EQ,
            composition=CODES_KEY,
            position=PositionKind.MENTION_ONLY,
            side=InstrumentSide.ISSUED,
            classification=InstrumentClassification.EQUITY,
            own_share=True,
            embedded=True,
            bifurcated=False,
            entry_year=fiscal_year,
            maturity_year=fiscal_year + 5,
        )
        truth = "nonuse_embedded_unbifurcated"
        positions = {_EQ.value: PositionKind.MENTION_ONLY.value}
    scenario = {
        "family": "eq_programs",
        "form": "codes_embedded",
        "mined_template": "T10",
        "truth": truth,
        "positions": positions,
        "embedded": {
            "class": _EQ.value,
            "feature": "eq.embedded",
            "bifurcated": bifurcated,
            "host": "convertible_notes_codes",
        },
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def convertible_overlay_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2011
) -> Specimen:
    """The purchased-call / sold-warrant convertible overlay (T14).

    Two legs entered concurrently with a note issuance,
    neither attested alone: the purchased call (entered,
    own-share, derivative-classified) proves an eq position;
    the sold warrant (issued, own-share, equity-classified)
    proves the issuer truth; the shared link is the
    construction. Attested in the fas161 register only
    (CIK 52795, FY2011).
    """
    _require_era("convertible overlay", era, (Era.FAS161,))
    rng = random.Random(seed)
    shares = rng.randint(1, 40)
    call_strike = rng.randint(20, 90)
    warrant_strike = call_strike + rng.randint(5, 60)
    due = fiscal_year + rng.randint(4, 8)
    text = (
        f"In connection with the issuance of the Notes due "
        f"{due}, the Company purchased a call option that "
        f"covers {shares} million shares of its common stock, "
        f"subject to customary anti-dilution adjustments. The "
        f"purchased call option currently has an exercise "
        f"price of ${call_strike} per share. Concurrently "
        f"with purchasing the call option, the Company sold "
        f"to the counterparty a warrant to purchase shares of "
        f"its common stock. The sold warrant currently has an "
        f"exercise price of ${warrant_strike} per share and "
        f"may not be exercised prior to the maturity of the "
        f"notes."
    )
    instruments = (
        InstrumentState(
            risk_class=_EQ,
            composition="equity_option",
            position=PositionKind.HELD,
            side=InstrumentSide.ENTERED,
            classification=InstrumentClassification.DERIVATIVE,
            own_share=True,
            link_id="convertible_overlay",
            entry_year=fiscal_year,
            maturity_year=due,
        ),
        InstrumentState(
            risk_class=_EQ,
            composition="warrant",
            position=PositionKind.HELD,
            side=InstrumentSide.ISSUED,
            classification=InstrumentClassification.EQUITY,
            own_share=True,
            link_id="convertible_overlay",
            entry_year=fiscal_year,
            maturity_year=due,
        ),
    )
    scenario = {
        "family": "eq_programs",
        "form": "convertible_overlay",
        "mined_template": "T14",
        "truth": "eq_position_and_issuer_legs",
        "positions": {_EQ.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


def bcf_specimen(seed: int, era: Era, *, fiscal_year: int = 2009) -> Specimen:
    """A bifurcated beneficial conversion feature (T15).

    The feature is an embedded derivative liability because
    the debentures' conversion price adjusts — the reset is
    the mechanism the prose names, and the state carries the
    feature bifurcated, issued, derivative-classified: an eq
    position under R-B7's gate. Attested in the fas161
    register only (CIK 1277270, FY2009).
    """
    _require_era("beneficial conversion feature", era, (Era.FAS161,))
    rng = random.Random(seed)
    mechanism = rng.choice(
        [
            "upon the issuance of shares at a price below the "
            "then-current conversion price",
            "under a down-round anti-dilution provision in the indenture",
            "by reference to the market price at each reset date",
        ]
    )
    date = f"December 31, {fiscal_year}"
    text = (
        f"At {date} and again at each subsequent reporting "
        f"date, the Company assessed the then outstanding "
        f"convertible debentures and determined that the "
        f"beneficial conversion feature represented an "
        f"embedded derivative liability. Accordingly, the "
        f"Company bifurcated the embedded beneficial "
        f"conversion feature and accounted for it as a "
        f"derivative liability because the conversion price "
        f"of the debentures could be adjusted {mechanism}."
    )
    instrument = InstrumentState(
        risk_class=_EQ,
        composition=BCF_KEY,
        position=PositionKind.HELD,
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.DERIVATIVE,
        own_share=True,
        embedded=True,
        bifurcated=True,
        entry_year=fiscal_year - 1,
        maturity_year=fiscal_year + rng.randint(3, 7),
    )
    scenario = {
        "family": "eq_programs",
        "form": "bifurcated_bcf",
        "mined_template": "T15",
        "truth": "eq_position_embedded_bifurcated",
        "positions": {_EQ.value: PositionKind.HELD.value},
        "embedded": {
            "class": _EQ.value,
            "feature": "eq.embedded",
            "bifurcated": True,
            "host": "convertible_debentures",
        },
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def forward_sale_specimen(seed: int, era: Era, *, fiscal_year: int = 2023) -> Specimen:
    """Equity forward sale agreements in a registered offering (T18).

    The shares the market buys today are borrowed shares; the
    issuer's own shares issue only at forward settlement, so
    the offering and the issuance are different events. The
    forward is an entered, own-share, equity-classified
    contract — an eq position under the contracts-entered
    rule. Attested in the offsetting_asu register (CIK 49648,
    FY2023; CIK 354707, FY2016).
    """
    _require_era("forward sale agreement", era, (Era.OFFSETTING_ASU,))
    rng = random.Random(seed)
    shares = rng.randint(1, 60)
    price = rng.randint(15, 120)
    amount = shares * price
    text = (
        f"Equity Forward Sale Agreements. During the year, "
        f"the Company announced a registered public offering "
        f"of {shares} million shares of its common stock at a "
        f"public offering price of ${price} per share, for an "
        f"aggregate amount of ${amount} million. In "
        f"conjunction with this offering, the Company entered "
        f"into equity forward sale agreements under which the "
        f"forward counterparty borrowed {shares} million "
        f"shares of the Company's common stock from third "
        f"parties and such borrowed shares were sold pursuant "
        f"to the Company's registered public offering; the "
        f"Company will issue and deliver shares only upon "
        f"settlement of the forwards."
    )
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="equity_forward",
        position=PositionKind.HELD,
        side=InstrumentSide.ENTERED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=fiscal_year,
        maturity_year=fiscal_year + rng.randint(1, 3),
    )
    scenario = {
        "family": "eq_programs",
        "form": "forward_sale_agreement",
        "mined_template": "T18",
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "eq_position_own_share_contract",
        "positions": {_EQ.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def prepaid_repurchase_forward_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2021
) -> Specimen:
    """A prepaid share repurchase forward classified in equity (T19).

    The ASR's sibling without the acceleration: a prepaid
    own-share forward requiring physical settlement in the
    filer's own shares, taken out of derivative accounting
    into equity with the prepayment charged to additional
    paid-in capital. The disclosure's substance is the
    classification analysis; the state carries the contract
    entered, own-share, equity-classified — an eq position
    under the contracts-entered rule. Attested in the
    offsetting_asu register only (CIK 1400810, FY2021).
    """
    _require_era("prepaid repurchase forward", era, (Era.OFFSETTING_ASU,))
    rng = random.Random(seed)
    shares = rng.randint(100, 900) * 1000
    price = rng.randint(15, 110)
    prepayment = rng.randint(10, 400)
    text = (
        f"A prepaid share repurchase forward contract is "
        f"generally a contract that allows the Company to buy "
        f"from the counterparty a specified number of common "
        f"shares at a specific time at a given forward price. "
        f"The Company entered into such a contract covering "
        f"{shares:,} shares at a forward price of ${price} "
        f"per share and evaluated the characteristics of the "
        f"forward contract to determine whether it met the "
        f"definition of a derivative financial instrument. "
        f"The Company determined the forward contract is an "
        f"equity contract on the Company's own shares "
        f"requiring physical settlement in common shares of "
        f"the Company. As such, the transaction is recognized "
        f"as a component of stockholders' equity with a "
        f"charge to additional paid-in capital of "
        f"${prepayment} million, equal to the prepayment "
        f"amount."
    )
    instrument = InstrumentState(
        risk_class=_EQ,
        composition="prepaid_forward",
        position=PositionKind.HELD,
        side=InstrumentSide.ENTERED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
        entry_year=fiscal_year,
        maturity_year=fiscal_year + rng.randint(1, 3),
    )
    scenario = {
        "family": "eq_programs",
        "form": "prepaid_repurchase_forward",
        "mined_template": "T19",
        "classification": InstrumentClassification.EQUITY.value,
        "truth": "eq_position_own_share_contract",
        "positions": {_EQ.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)
