"""Held-side EQ constructions (step 6m, mined EQ templates).

The mining record (census/mined-templates-eq.md) found old2's
EQ stock naming four instruments and no constructions: every
held-side form below is a construction the fixtures attest and
old2 lacks. Each specimen is built directly from its mined
template, era-gated to the registers the specimens attest, and
its state proves the position truth from instrument facts —
never from the prose. The issuer-side mined constructions
stand in `derivative_user.apps.generator2.issuer` (the warrant and unit families)
and `derivative_user.apps.generator2.eqprograms` (own-share programs and structured
units); the indexed-to-own-stock failure forms (mined T16/T20)
are non-user forms and are lane 6j's falsepos build, not
carried here.

The constructions:

- T3 — a prepaid forward on investee shares with its equity
  collar component fair-valued inside the forward (pre2001).
- T8 — a no-cost equity collar named in the instrument menu:
  the collar is the firm's equity book, designated at
  inception; the menu sentence names an interest rate swap
  beside it, and that naming places no IR instrument — the
  state proves the menu's other class is mention only.
- T9 — equity index futures held in insurance separate
  accounts, the exposure presented net against the contract
  liabilities it offsets (fas133). The futures row carries its
  party stance (R-B11): bought, held long.
- T11 — a zero-premium collar over a named investee position,
  extended by covered calls sold on the same shares: two legs
  over one equity holding, linked in state (fas133/fas161).
- T12 — a held warrant carried at fair value as an investment,
  the valuation model and the comparative amount stated
  (fas133). `derivative_user.apps.generator2.issuer.held_warrant_specimen` carries
  the recorded/unrecorded trap pair; this is the mined
  fair-value-investment form, a different prose construction
  over the same position truth.
- T17 — total return swaps on equity indices inside an
  annuity-guarantee hedging program, with index futures
  alongside (fas161). The TRS composition key is homed in this
  module, outside the shared inventory, for the reason
  `derivative_user.apps.generator2.embedded` homes its feature keys: the shared
  inventory keys a composition to one class, and a total
  return swap's class is its underlying (the CR lane's
  TRS-by-underlying correction) — an inventory record under
  one class would be drawn by the composer as that class's
  ordinary holding. This specimen's instruments take their
  class from the index-underlying rule
  (`inventory.class_for_index`, M34), their underlying stated
  in the scenario.
"""

from __future__ import annotations

import random

from derivative_user.apps.generator2.contracts import (
    Era,
    FuturesStance,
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
from derivative_user.apps.generator2.inventory import class_for_index

_EQ = RiskClass.EQ

# The equity-underlying total return swap's composition key,
# homed here (see the module docstring): the class is the
# underlying, so no single-class inventory record may carry it.
EQ_INDEX_TRS_KEY = "equity_index_total_return_swap"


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
            "family": "eq_held_constructions",
        },
    )


def _instrument(
    composition: str,
    position: PositionKind,
    *,
    designated: bool = False,
    link_id: str = "",
    stance: FuturesStance | None = None,
    entry_year: int | None = None,
    maturity_year: int | None = None,
    underlying: str | None = None,
) -> InstrumentState:
    # An index-referencing instrument takes its class from the
    # underlying (M34, inventory.class_for_index); every other
    # construction in this module is EQ by construction.
    risk_class = class_for_index(underlying) if underlying else _EQ
    return InstrumentState(
        risk_class=risk_class,
        composition=composition,
        position=position,
        designated=designated,
        side=InstrumentSide.ENTERED,
        classification=InstrumentClassification.DERIVATIVE,
        own_share=False,
        stance=stance,
        link_id=link_id,
        entry_year=entry_year,
        maturity_year=maturity_year,
    )


def prepaid_forward_collar_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2000
) -> Specimen:
    """A prepaid forward on investee shares, collar inside (T3).

    Two linked instruments over one held equity investment: the
    prepaid forward and the collar component the filing
    fair-values separately within it. Both are entered, neither
    is own-share paper; the state proves an eq position.
    Attested pre-2001 only (CIK 1053112, FY2000).
    """
    _require_era("prepaid forward with collar", era, (Era.PRE2001,))
    rng = random.Random(seed)
    amount = rng.randint(5, 400)
    side = rng.choice(["asset", "liability"])
    date = f"December 31, {fiscal_year}"
    text = (
        f"As of {date}, the net fair value and the carrying "
        f"value of the equity collar component of the prepaid "
        f"forward contracts entered into to hedge the equity "
        f"price risk of an equity investee aggregated "
        f"${amount} million, a net {side} position."
    )
    instruments = (
        _instrument(
            "prepaid_forward",
            PositionKind.HELD,
            link_id="prepaid_forward_collar",
            entry_year=fiscal_year - 1,
            maturity_year=fiscal_year + rng.randint(1, 4),
        ),
        _instrument(
            "equity_collar",
            PositionKind.HELD,
            link_id="prepaid_forward_collar",
            entry_year=fiscal_year - 1,
            maturity_year=fiscal_year + rng.randint(1, 4),
        ),
    )
    scenario = {
        "family": "eq_held_constructions",
        "form": "prepaid_forward_collar",
        "mined_template": "T3",
        "truth": "eq_position_held",
        "positions": {_EQ.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


def no_cost_collar_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2001
) -> Specimen:
    """A no-cost equity collar named in the instrument menu (T8).

    The policy-note form: the collar is the filer's entire
    equity-derivative book, designated at inception. The menu
    sentence names interest rate swaps beside it; that naming
    is prose only — no IR instrument stands in the state, and
    the scenario records the menu mention as such. Attested in
    the fas133 register only (CIK 2135, FY2001).
    """
    _require_era("no-cost collar menu", era, (Era.FAS133,))
    rng = random.Random(seed)
    note = rng.randint(2, 18)
    text = (
        f"Such instruments to date have been limited to "
        f"interest rate swap contracts and a no-cost equity "
        f"collar (see Note {note}). The collar was designated "
        f"at inception as a hedge of the Company's equity "
        f"investment."
    )
    instrument = _instrument(
        "equity_collar",
        PositionKind.DESIGNATED,
        designated=True,
        entry_year=fiscal_year,
        maturity_year=fiscal_year + rng.randint(1, 5),
    )
    scenario = {
        "family": "eq_held_constructions",
        "form": "no_cost_collar_menu",
        "mined_template": "T8",
        "truth": "eq_position_designated",
        "positions": {_EQ.value: PositionKind.DESIGNATED.value},
        "menu_mentions": [RiskClass.IR.value],
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def index_futures_specimen(seed: int, era: Era, *, fiscal_year: int = 2003) -> Specimen:
    """Equity index futures in insurance separate accounts (T9).

    The position is presented net against the contract-holder
    liabilities it offsets; the co-occurrence is the
    disclosure. The futures row carries its party stance
    (R-B11) — bought, held long — without which a futures
    state proves no position. Attested in the fas133 register
    only (CIK 60086, FY2003).
    """
    _require_era("separate-account index futures", era, (Era.FAS133,))
    rng = random.Random(seed)
    pct = rng.choice(["5", "10", "15"])
    risk_now = rng.randint(5, 300)
    risk_prior = rng.randint(5, 300)
    text = (
        f"In addition, the Separate Accounts carry positions "
        f"in equity index futures. A decrease in equity prices "
        f"of {pct}% would result in market risk amounting to "
        f"${risk_now} million and ${risk_prior} million at "
        f"December 31, {fiscal_year} and {fiscal_year - 1}, "
        f"respectively. This market risk would be offset by "
        f"decreases in liabilities to customers under variable "
        f"insurance contracts."
    )
    instrument = _instrument(
        "equity_index_futures",
        PositionKind.HELD,
        stance=FuturesStance.LONG,
        entry_year=fiscal_year,
        maturity_year=fiscal_year + 1,
        underlying="equity_index",
    )
    scenario = {
        "family": "eq_held_constructions",
        "form": "separate_account_index_futures",
        "mined_template": "T9",
        "truth": "eq_position_held",
        "positions": {_EQ.value: PositionKind.HELD.value},
        "offsetting_exposure": "eq_variable_contract_liabilities",
        "index_underlying": "equity_index",
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def zero_premium_collar_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2008
) -> Specimen:
    """A zero-premium collar plus covered calls, one holding (T11).

    Two linked legs over the same investee shares: the collar
    with its floor and cap prices, and covered calls sold on
    the same position in a later period of the same program.
    Attested in the fas133 and fas161 registers (CIK 917225,
    FY2008 collar; FY2009 covered-call leg).
    """
    _require_era("zero-premium collar program", era, (Era.FAS133, Era.FAS161))
    rng = random.Random(seed)
    shares = rng.randint(100, 900) * 1000
    call_shares = rng.randint(50, 400) * 1000
    floor = rng.randint(10, 60)
    cap = floor + rng.randint(5, 40)
    year = fiscal_year
    text = (
        f"On March 15, {year}, the Company entered into a "
        f"Zero-Premium Equity Collar pursuant to a Master "
        f"Agreement for Equity Collars and a Pledge Agreement, "
        f"covering {shares:,} shares of an investee's common "
        f"stock, with a lower threshold price of no less than "
        f'${floor} per share (the "Floor Price") and an upper '
        f"threshold price of no more than ${cap} per share. As "
        f"of December 31, {year}, the Company had also sold "
        f"covered call options for {call_shares:,} shares of "
        f"the same investee's common stock."
    )
    instruments = (
        _instrument(
            "equity_collar",
            PositionKind.HELD,
            link_id="investee_collar_program",
            entry_year=year,
            maturity_year=year + rng.randint(1, 4),
        ),
        _instrument(
            "covered_call",
            PositionKind.HELD,
            link_id="investee_collar_program",
            entry_year=year,
            maturity_year=year + rng.randint(1, 3),
        ),
    )
    scenario = {
        "family": "eq_held_constructions",
        "form": "zero_premium_collar_covered_calls",
        "mined_template": "T11",
        "truth": "eq_position_held",
        "positions": {_EQ.value: PositionKind.HELD.value},
        "hedged_item": "eq_investee_shares",
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


def held_warrant_fv_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2008
) -> Specimen:
    """A held warrant carried at fair value as an investment (T12).

    The thin held-side form: the warrant is an asset of the
    holder, remeasured each period with the valuation model
    named and the comparative amount stated. The position
    truth is the same truth `issuer.held_warrant_specimen`
    proves for its recorded form; the construction — model
    named, two dates carried — is the mined one (CIK 913144,
    FY2008, fas133 register).
    """
    _require_era("held warrant at fair value", era, (Era.FAS133,))
    rng = random.Random(seed)
    shares = rng.randint(10, 900) * 1000
    strike = rng.randint(2, 60)
    value_now = rng.randint(1, 90)
    value_prior = rng.randint(1, 90)
    text = (
        f"The Company holds a warrant to purchase up to "
        f"{shares:,} common shares of the issuer for ${strike} "
        f"per share. The Company has recorded its investment "
        f"in the warrant at fair value. At December 31, "
        f"{fiscal_year}, the fair value of the warrant was "
        f"${value_now} million (December 31, {fiscal_year - 1} "
        f"- ${value_prior} million). The fair value of the "
        f"warrant is estimated using the Black-Scholes option "
        f"pricing model."
    )
    instrument = _instrument(
        "warrant",
        PositionKind.HELD,
        entry_year=fiscal_year - rng.randint(1, 4),
        maturity_year=fiscal_year + rng.randint(1, 5),
    )
    scenario = {
        "family": "eq_held_constructions",
        "form": "held_warrant_fair_value",
        "mined_template": "T12",
        "truth": "eq_position_held",
        "positions": {_EQ.value: PositionKind.HELD.value},
        "valuation_model": "Black-Scholes",
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def index_trs_specimen(seed: int, era: Era, *, fiscal_year: int = 2011) -> Specimen:
    """Index total return swaps hedging annuity guarantees (T17).

    A held-side program form: the swaps reference public
    market equity indices chosen to replicate the contract
    owners' fund returns, and index futures stand alongside
    in the same program. The instruments are classed by the
    index-underlying rule (M34) under the module-homed key
    (see the module docstring). Attested in the fas161
    register only (CIK 836658, FY2011).
    """
    _require_era("index TRS annuity hedge", era, (Era.FAS161,))
    rng = random.Random(seed)
    book = rng.choice(
        [
            "the variable annuity guarantee book",
            "the living-benefit guarantee obligations",
            "the guaranteed minimum benefit riders",
        ]
    )
    text = (
        f"In order to hedge equity risk associated with "
        f"{book}, the Company enters into futures positions "
        f"and total return swaps on various public market "
        f"equity indices chosen to closely replicate contract "
        f"owner variable fund returns."
    )
    instruments = (
        _instrument(
            EQ_INDEX_TRS_KEY,
            PositionKind.HELD,
            link_id="annuity_hedge_program",
            entry_year=fiscal_year,
            maturity_year=fiscal_year + rng.randint(1, 3),
            underlying="equity_index",
        ),
        _instrument(
            "equity_index_futures",
            PositionKind.HELD,
            link_id="annuity_hedge_program",
            stance=FuturesStance.LONG,
            entry_year=fiscal_year,
            maturity_year=fiscal_year + 1,
            underlying="equity_index",
        ),
    )
    scenario = {
        "family": "eq_held_constructions",
        "form": "index_trs_annuity_hedge",
        "mined_template": "T17",
        "truth": "eq_position_held",
        "positions": {_EQ.value: PositionKind.HELD.value},
        "trs_underlying": "equity_index",
        "hedged_item": "eq_annuity_guarantees",
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)
