"""The mined CP constructions (step 6m). The fixture-mining pass over the CP class
(census generator2-coverage's companion record, mined-templates-cp.md) attested a
second axis old2 never carried: the filer's stance and election facts."""

from __future__ import annotations

import random

from derivative_user.apps.generator2.contracts import (
    Era,
    FuturesStance,
    InstrumentSide,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.inventory import load_compositions, pool_values
from derivative_user.apps.generator2.tables import TableKind, realize_table

_COMPOSITIONS = load_compositions()
_CP = RiskClass.CP

_ALL_ERAS = (Era.PRE2001, Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU)
_DESIGNATION_ERAS = (Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU)
_TABULAR_ERAS = (Era.FAS161, Era.OFFSETTING_ASU)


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
                {"class": inst.risk_class.value, "composition": inst.composition}
                for inst in instruments
            ],
            "family": scenario.get("family", ""),
            "stub": False,
        },
    )


def _require(family: str, era: Era, allowed: tuple[Era, ...]) -> None:
    if era not in allowed:
        raise ValueError(
            f"the {family} form is attested in "
            f"{[e.value for e in allowed]}, not {era.value}"
        )


def _held(composition: str, **overrides) -> InstrumentState:
    kwargs = {
        "risk_class": _CP,
        "composition": composition,
        "position": PositionKind.HELD,
    }
    kwargs.update(overrides)
    return InstrumentState(**kwargs)


# -- the NPNS election's documentary forms (T7, T11, T15) -------------

NPNS_FORMS = ("portfolio", "physical_delivery", "blanket_policy")

_NPNS_ERAS = {
    "portfolio": _DESIGNATION_ERAS,
    "physical_delivery": _TABULAR_ERAS,
    "blanket_policy": (Era.OFFSETTING_ASU,),
}

_NPNS_TRUTHS = {
    "portfolio": "npns_election_over_agreements",
    "physical_delivery": "npns_election_physical_delivery",
    "blanket_policy": "npns_blanket_policy",
}


def npns_election_specimen(
    form: str, seed: int, era: Era, *, fiscal_year: int = 2024
) -> Specimen:
    """One NPNS election specimen in a named documentary form."""
    if form not in NPNS_FORMS:
        raise ValueError(f"unknown NPNS form {form!r}; the set is {NPNS_FORMS}")
    _require(f"npns_{form}", era, _NPNS_ERAS[form])
    rng = random.Random(seed)
    if form == "portfolio":
        standard = rng.choice(["SFAS 133", "the accounting guidance"])
        text = (
            "Upon election, many of the Company's purchase and "
            "sale agreements that otherwise would be required to "
            f"follow derivative accounting qualify as normal "
            f"purchases and normal sales under {standard} and are "
            "therefore exempt from fair value accounting "
            "treatment. The presentation of settled derivative "
            "instruments on a gross or net basis depends on "
            "whether the instrument is (i) held for trading, "
            "(ii) financially settled, (iii) results in physical "
            "delivery, and (iv) qualifies for the normal purchase "
            "or sale exception."
        )
    elif form == "physical_delivery":
        commodity = rng.choice(["natural gas", "electricity", "fuel oil"])
        text = (
            "Accounting guidance permits an exception for "
            "certain commodity contracts intended for normal "
            "purchases and normal sales for which physical "
            "delivery is probable. The Company had elected to "
            "designate its physical commodity contracts as normal "
            "and record the deliveries on an accrual basis. As a "
            "result, the Company recognized the related "
            "liabilities incurred and assets acquired in the "
            "period associated with the exchange of title to "
            f"the underlying {commodity}."
        )
    else:  # blanket_policy
        text = (
            "All other contracts that contain provisions meeting "
            "the definition of a derivative also meet the "
            "requirements for the normal purchases and normal "
            "sales scope exception. The Company's policy is not "
            "to enter into contracts with terms that cannot be "
            "designated as normal purchases or sales."
        )
    scenario = {
        "family": "npns_election",
        "npns_form": form,
        "npns_election": True,
        "truth": _NPNS_TRUTHS[form],
        "positions": {_CP.value: PositionKind.NONUSE.value},
    }
    return Specimen(text=text, state=_state(seed=seed, era=era, scenario=scenario))


# -- the not-designated book with regulatory offset (T10) -------------


def not_designated_book_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2024
) -> Specimen:
    """A financial commodity book never designated, with the rate-recovery offset (mined
    T10)."""
    _require("cp_not_designated_book", era, _TABULAR_ERAS)
    rng = random.Random(seed)
    instruments = (
        _held("commodity_futures", stance=FuturesStance.LONG),
        _held("commodity_swap"),
        _held("commodity_option"),
    )
    commodity = rng.choice(["natural gas", "electricity", "heating oil"])
    mechanism = rng.choice(
        [
            "the Company's purchased gas adjustment clause",
            "the fuel adjustment clause in its rate schedules",
            "its base rate proceedings",
        ]
    )
    text = (
        "Since the Company chooses not to designate its "
        "financial commodity derivatives as accounting hedges, "
        "changes in the fair value of the Company's financial "
        "derivatives are recognized in earnings as they occur. "
        "Gains and losses associated with derivatives utilized "
        f"to manage the price risk inherent in {commodity} "
        f"purchasing activities are recoverable through "
        f"{mechanism}; accordingly, the offset to the change in "
        "fair value is recorded as a regulatory asset or "
        "liability."
    )
    scenario = {
        "family": "cp_not_designated_book",
        "truth": "not_designated_with_regulatory_offset",
        "regulatory_asset_offset": True,
        "positions": {_CP.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


# -- futures stance in its fixture forms (T3, T5, T14) ----------------


def physical_book_specimen(
    seed: int,
    era: Era,
    *,
    stance: FuturesStance,
    fiscal_year: int = 2000,
) -> Specimen:
    """Hedging the position the firm's own contracts create (T3)."""
    rng = random.Random(seed)
    instruments = (_held("commodity_forward"), _held("commodity_forward"))
    side = stance.value
    commodity = rng.choice(["natural gas", "crude oil", "electric power"])
    text = (
        f"The Company seeks to mitigate risks associated with "
        f"{commodity} market volatility by hedging its {side} "
        f"positions, including the position created by its "
        f"long-term sales contract described above. The Company "
        f"has entered into forward contracts for the sale of "
        f"portions of this {commodity} and for the purchase of "
        f"{commodity} for delivery to its facilities."
    )
    scenario = {
        "family": "cp_physical_book",
        "book_stance": side,
        "hedged_item": "physical_contract_book",
        "truth": "physical_position_hedged",
        "positions": {_CP.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


def uncovered_short_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2000
) -> Specimen:
    """A physical short position with no generation cover (T5). No derivative instrument
    appears: the stance is the whole content — an obligation to deliver output into a
    pool, with the absence of cover stated as the risk."""
    _require("cp_uncovered_short", era, (Era.PRE2001,))
    text = (
        "The restructuring of the electric industry required "
        "generating companies to sell their output to the power "
        "pool. Therefore, the Company's short positions were "
        "not covered by generation assets and were exposed to "
        "increases in pool prices."
    )
    scenario = {
        "family": "cp_physical_book",
        "book_stance": "short",
        "cover": "none",
        "truth": "physical_short_position_uncovered",
        "positions": {},
    }
    return Specimen(text=text, state=_state(seed=seed, era=era, scenario=scenario))


def program_none_at_anchor_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2024
) -> Specimen:
    """A standing purchase program, none outstanding at the anchor (mined T14)."""
    _require("cp_futures_program", era, _TABULAR_ERAS)
    rng = random.Random(seed)
    instrument = InstrumentState(
        risk_class=_CP,
        composition="commodity_futures",
        position=PositionKind.EXITED,
        stance=FuturesStance.LONG,
        entry_year=fiscal_year - 1,
        maturity_year=fiscal_year,
    )
    metal = rng.choice(["aluminum", "copper", "zinc"])
    text = (
        "The Company enters into futures contracts to fix the "
        f"cost of certain raw material purchases, principally "
        f"{metal}. The strategy is to purchase {metal} futures "
        "contracts on the New York Mercantile Exchange and "
        "London Metal Exchange. With the exchanges, the Company "
        "is required to make cash deposits on unrealized losses "
        f"on {metal} derivative contracts. There were no "
        "outstanding commodity futures contracts as of "
        f"December 31, {fiscal_year} and December 31, "
        f"{fiscal_year - 1}."
    )
    scenario = {
        "family": "cp_futures_program",
        "truth": "program_purchases_none_at_anchor",
        "none_at_anchor_attested": True,
        "margin_deposits": True,
        "positions": {_CP.value: PositionKind.EXITED.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


# -- collar + basis swap over production (T4) --------------------------


def collar_basis_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2000, with_table: bool = True
) -> Specimen:
    """Costless collars paired with basis swaps (mined T4). Two instruments in a stated
    mechanical relation: the basis swap exists to correlate the exchange-based collar
    back to the index delivery points where the commodity is produced."""
    rng = random.Random(seed)
    instruments = (
        _held("commodity_costless_collar"),
        _held("commodity_basis_swap"),
    )
    commodity = rng.choice(["natural gas", "crude oil"])
    # The exchange is drawn from the carried pool inventory
    # (Intent 4: the shared-context exchange set, drawn by a
    # generating surface beyond the tagger-glue consumer).
    exchange = rng.choice(pool_values("shared_context", "EXCHANGE_ACRONYMS"))
    percent = rng.randint(35, 85)
    text = (
        f"The Company entered into several {commodity} costless "
        f"collars (put and call options) and {commodity} basis "
        f"swaps to correlate the {exchange}-based costless "
        f"collars back to the various index delivery points "
        f"where the Company's {commodity} is produced. These "
        f"positions were intended to hedge approximately "
        f"{percent}% of the Company's expected "
        f"{fiscal_year + 1} production."
    )
    scenario: dict = {
        "family": "cp_collar_basis",
        "truth": "costless_collar_with_basis_swap",
        "hedged_share_percent": percent,
        "exchange": exchange,
        "positions": {_CP.value: PositionKind.HELD.value},
    }
    if with_table:
        table_text, table = realize_table(
            TableKind.PRODUCTION_SHARE,
            era=era,
            rng=rng,
            instruments=instruments,
            date=f"December 31, {fiscal_year}",
            year=fiscal_year,
        )
        text = f"{text}\n{table_text}"
        scenario["tables"] = [table.as_scenario()]
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


# -- exchange settlement with an unhedged year (T6) --------------------


def exchange_settlement_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2004
) -> Specimen:
    """Swaps, floors and collars settled against exchange futures prices, one year
    unhedged (mined T6)."""
    _require("cp_exchange_settlement", era, _DESIGNATION_ERAS)
    rng = random.Random(seed)
    instruments = (
        _held("commodity_swap"),
        _held("commodity_floor"),
        _held("commodity_collar"),
    )
    commodity = rng.choice(["natural gas", "crude oil"])
    exchange = rng.choice(pool_values("shared_context", "EXCHANGE_ACRONYMS"))
    unhedged_year = fiscal_year + rng.randint(1, 3)
    text = (
        f"The Company uses swaps, floors and collars to hedge "
        f"{commodity} prices. Swaps are settled monthly based "
        "on differences between the prices specified in the "
        "instruments and the settlement prices of futures "
        f"contracts quoted on {exchange}. "
        "When the settlement price is less than the contract "
        "price, the Company receives the difference multiplied "
        "by the contract volume; when it exceeds the contract "
        "price, the Company pays the difference. The Company "
        f"did not hedge any of its {unhedged_year} {commodity} "
        "production."
    )
    scenario = {
        "family": "cp_exchange_settlement",
        "truth": "exchange_settled_program_with_unhedged_year",
        "settlement_reference": "exchange_futures_prices",
        "exchange": exchange,
        "unhedged_year": unhedged_year,
        "positions": {_CP.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


# -- the capped controlled trading program (T9) ------------------------


def trading_program_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2007
) -> Specimen:
    """A controlled trading program with a daily volume cap (mined T9)."""
    _require("cp_trading_program", era, _DESIGNATION_ERAS)
    rng = random.Random(seed)
    instruments = (
        _held("commodity_futures", stance=FuturesStance.LONG),
        _held("commodity_futures", stance=FuturesStance.SHORT),
        _held("commodity_option"),
    )
    volume = rng.choice([25, 50, 75, 100, 150, 200])
    product = rng.choice(["crude oil", "refined products", "natural gas"])
    unit = "barrels" if product != "natural gas" else "MMBtu"
    text = (
        "In connection with managing these positions, the "
        "Company engages in a controlled trading program for "
        f"up to an aggregate of {volume} thousand {unit} of "
        f"{product} on any day. The Company's general policy is "
        f"not to hold {product}, futures contracts or other "
        "derivative products for the sole purpose of speculating "
        "on price change. The term \u201cbasis risk\u201d is used "
        "to describe the risk that the price of the hedged item "
        "will not move in exact correlation with the price of "
        "the derivative contract used to manage the exposure."
    )
    scenario = {
        "family": "cp_trading_program",
        "truth": "capped_controlled_trading",
        "trading_program": True,
        "daily_cap": {"volume": volume * 1000, "unit": unit},
        "speculation_policy": "no_speculation",
        "positions": {_CP.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


# -- input-cost hedges: three-way collars and freight (T12) ------------


def input_hedge_specimen(seed: int, era: Era, *, fiscal_year: int = 2012) -> Specimen:
    """Input-cost hedging with three-way collars, and the freight sibling class (mined
    T12)."""
    _require("cp_input_hedges", era, _TABULAR_ERAS)
    rng = random.Random(seed)
    instruments = (
        _held("commodity_forward"),
        _held("commodity_swap"),
        _held("three_way_collar"),
        _held("forward_freight_agreement"),
    )
    commodity = rng.choice(["resin", "aluminum", "natural gas", "corn"])
    text = (
        "Commodity Derivatives \u2014 The Company enters into "
        "derivative contracts to reduce the risk of price "
        "fluctuation in the purchases of certain of its product "
        f"inputs. Its commodity derivatives contracts primarily "
        f"relate to purchases of {commodity}. The Company uses "
        "forward purchase contracts, swaps, and three-way "
        "collars to reduce these risks; under a three-way "
        "collar, the Company purchases a put at the floor and "
        "sells a call at the ceiling, and sells an additional "
        "put below the floor, which limits the protection the "
        "collar provides if prices fall below that level.\n"
        "Freight Derivatives \u2014 The Company uses forward "
        "freight agreements to reduce the risk of price "
        "fluctuation in the purchases of its freight."
    )
    scenario = {
        "family": "cp_input_hedges",
        "truth": "input_cost_hedges_with_freight",
        "construction": "three_way_collar",
        "sold_put_below_floor": True,
        "freight_sibling": True,
        "positions": {_CP.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=instruments)
    return Specimen(text=text, state=state)


# -- weather derivatives as a written product line (T8) ----------------


def weather_product_specimen(
    seed: int, era: Era, *, fiscal_year: int = 2005
) -> Specimen:
    """Weather derivatives written as a product line (T8). The filer is the writer:
    weather derivatives are a product it supplies to clients, classed by the
    underlying (weather) rather than by the seller's book."""
    _require("cp_weather_products", era, _DESIGNATION_ERAS)
    instrument = InstrumentState(
        risk_class=_CP,
        composition="weather_derivative",
        position=PositionKind.HELD,
        side=InstrumentSide.ISSUED,
    )
    text = (
        "The Company supplies reinsurance and financial "
        "products that provide various types of property and "
        "casualty, weather and credit protection to clients. "
        "These products include weather derivatives. Clients "
        "for these products include insurance companies, "
        "financial institutions and industrial companies."
    )
    scenario = {
        "family": "cp_weather_products",
        "truth": "written_product_line",
        "writer": True,
        "product_line": "weather",
        "positions": {_CP.value: PositionKind.HELD.value},
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)
