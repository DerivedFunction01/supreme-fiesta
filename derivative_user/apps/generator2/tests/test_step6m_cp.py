"""Step-6m tests: the mined CP constructions.

The fixture-mining record (census/mined-templates-cp.md) attested
the filer's stance and election facts as the axis old2 never
carried. These tests pin the builds: every family generates with
its truth proved from state, era availability follows the
specimens, and the stance table rows carry their sides in the
table's state.
"""

from __future__ import annotations

import pytest

from derivative_user.apps.generator2.commodity import (
    NPNS_FORMS,
    collar_basis_specimen,
    exchange_settlement_specimen,
    input_hedge_specimen,
    not_designated_book_specimen,
    npns_election_specimen,
    physical_book_specimen,
    program_none_at_anchor_specimen,
    trading_program_specimen,
    uncovered_short_specimen,
    weather_product_specimen,
)
from derivative_user.apps.generator2.contracts import (
    Era,
    FuturesStance,
    InstrumentSide,
    InstrumentState,
    PositionKind,
    RiskClass,
    is_position_instrument,
)
from derivative_user.apps.generator2.inventory import (
    compositions_for,
    load_compositions,
)
from derivative_user.apps.generator2.tables import (
    TableKind,
    TableUnavailableError,
    realize_table,
)

CP = RiskClass.CP


def _futures(stance, **overrides):
    kwargs = {
        "risk_class": CP,
        "composition": "commodity_futures",
        "position": PositionKind.HELD,
        "stance": stance,
    }
    kwargs.update(overrides)
    return InstrumentState(**kwargs)


# -- compositions -------------------------------------------------------


def test_mined_compositions_stand_in_the_cp_pool():
    keys = {c.key for c in compositions_for(load_compositions(), CP, Era.FAS161)}
    assert {
        "commodity_collar",
        "commodity_costless_collar",
        "commodity_basis_swap",
        "commodity_floor",
        "three_way_collar",
        "forward_freight_agreement",
        "weather_derivative",
    } <= keys


# -- NPNS election forms (T7, T11, T15) ---------------------------------


@pytest.mark.parametrize("form", NPNS_FORMS)
def test_npns_forms_generate_with_the_election_in_state(form):
    era = {
        "portfolio": Era.FAS133,
        "physical_delivery": Era.FAS161,
        "blanket_policy": Era.OFFSETTING_ASU,
    }[form]
    specimen = npns_election_specimen(form, 11, era, fiscal_year=2007)
    scenario = specimen.state.scenario
    assert scenario["family"] == "npns_election"
    assert scenario["npns_form"] == form
    assert scenario["npns_election"] is True
    # The elected contracts are non-usage: no instrument, no proof.
    assert specimen.state.instruments == ()
    assert not specimen.state.proves_position(CP)


def test_npns_forms_are_distinct_texts():
    texts = {
        npns_election_specimen("portfolio", 3, Era.FAS133).text,
        npns_election_specimen("physical_delivery", 3, Era.FAS161).text,
        npns_election_specimen("blanket_policy", 3, Era.OFFSETTING_ASU).text,
    }
    assert len(texts) == 3


def test_npns_physical_delivery_names_title_exchange():
    specimen = npns_election_specimen(
        "physical_delivery", 5, Era.FAS161, fiscal_year=2012
    )
    assert "exchange of title" in specimen.text
    assert "accrual basis" in specimen.text


def test_npns_era_bounds_follow_the_specimens():
    with pytest.raises(ValueError):
        npns_election_specimen("portfolio", 1, Era.PRE2001)
    with pytest.raises(ValueError):
        npns_election_specimen("physical_delivery", 1, Era.FAS133)
    with pytest.raises(ValueError):
        npns_election_specimen("blanket_policy", 1, Era.FAS161)
    with pytest.raises(ValueError):
        npns_election_specimen("unknown", 1, Era.FAS133)


# -- not-designated book with regulatory offset (T10) -------------------


def test_not_designated_book_proves_position_without_designation():
    specimen = not_designated_book_specimen(7, Era.FAS161, fiscal_year=2012)
    assert specimen.state.proves_position(CP)
    assert specimen.state.scenario["regulatory_asset_offset"] is True
    for inst in specimen.state.instruments:
        assert not inst.designated
        assert not inst.dedesignated  # never-designated is not dedesignated
    assert "regulatory asset" in specimen.text
    with pytest.raises(ValueError):
        not_designated_book_specimen(7, Era.FAS133, fiscal_year=2007)


# -- stance in its fixture forms (T2, T3, T5, T14) ----------------------


def test_stance_table_rows_carry_their_sides_in_state():
    import random

    instruments = (
        _futures(FuturesStance.LONG),
        _futures(FuturesStance.SHORT),
        InstrumentState(
            risk_class=CP,
            composition="commodity_forward",
            position=PositionKind.HELD,
        ),
    )
    text, state = realize_table(
        TableKind.NOTIONAL_STANCE,
        era=Era.PRE2001,
        rng=random.Random(4),
        instruments=instruments,
        date="December 31, 2000",
        year=2000,
    )
    rows = {row.label: row for row in state.rows}
    futures_rows = [r for r in state.rows if r.composition == "commodity_futures"]
    assert {r.stance for r in futures_rows} == {"purchased", "sold"}
    assert any("purchased" in label for label in rows)
    assert any("sold" in label for label in rows)
    scenario_rows = state.as_scenario()["rows"]
    assert {r.get("stance") for r in scenario_rows if r["composition"]} >= {
        "purchased",
        "sold",
    }
    assert "Futures contracts purchased" not in text  # labels are phrases
    assert "purchased" in text and "sold" in text


def test_physical_book_hedges_the_named_stance():
    for stance in (FuturesStance.LONG, FuturesStance.SHORT):
        specimen = physical_book_specimen(9, Era.PRE2001, stance=stance)
        assert specimen.state.scenario["book_stance"] == stance.value
        assert specimen.state.scenario["hedged_item"] == "physical_contract_book"
        assert specimen.state.proves_position(CP)
        assert f"hedging its {stance.value} positions" in specimen.text


def test_uncovered_short_is_stance_without_an_instrument():
    specimen = uncovered_short_specimen(2, Era.PRE2001)
    assert specimen.state.instruments == ()
    assert not specimen.state.proves_position(CP)
    assert specimen.state.scenario["truth"] == "physical_short_position_uncovered"
    with pytest.raises(ValueError):
        uncovered_short_specimen(2, Era.FAS161)


def test_program_none_at_anchor_carries_exited_long_futures():
    specimen = program_none_at_anchor_specimen(13, Era.OFFSETTING_ASU, fiscal_year=2020)
    (inst,) = specimen.state.instruments
    assert inst.position is PositionKind.EXITED
    assert inst.stance is FuturesStance.LONG
    assert is_position_instrument(inst)
    assert specimen.state.scenario["none_at_anchor_attested"] is True
    assert specimen.state.scenario["margin_deposits"] is True
    assert "no" in specimen.text and "outstanding commodity futures" in specimen.text
    with pytest.raises(ValueError):
        program_none_at_anchor_specimen(13, Era.FAS133, fiscal_year=2007)


# -- collar + basis swap and the production-share table (T4) ------------


def test_collar_basis_pairing_and_production_table():
    specimen = collar_basis_specimen(21, Era.PRE2001, fiscal_year=2000)
    compositions = {inst.composition for inst in specimen.state.instruments}
    assert compositions == {"commodity_costless_collar", "commodity_basis_swap"}
    assert specimen.state.proves_position(CP)
    share = specimen.state.scenario["hedged_share_percent"]
    assert 35 <= share <= 85
    (table,) = specimen.state.scenario["tables"]
    assert table["kind"] == "production_share"
    assert len(table["rows"]) == 4
    assert {row["composition"] for row in table["rows"]} == {
        "commodity_costless_collar"
    }
    assert "Floor" in table["columns"] and "Ceiling" in table["columns"]


def test_production_share_table_requires_a_collar():
    import random

    with pytest.raises(TableUnavailableError):
        realize_table(
            TableKind.PRODUCTION_SHARE,
            era=Era.PRE2001,
            rng=random.Random(1),
            instruments=(_futures(FuturesStance.LONG),),
            date="December 31, 2000",
            year=2000,
        )


# -- exchange settlement with an unhedged year (T6) ---------------------


def test_exchange_settlement_places_no_futures_instrument():
    specimen = exchange_settlement_specimen(31, Era.FAS133, fiscal_year=2004)
    compositions = {inst.composition for inst in specimen.state.instruments}
    assert compositions == {"commodity_swap", "commodity_floor", "commodity_collar"}
    assert not any(key.endswith("_futures") for key in compositions)
    assert specimen.state.proves_position(CP)
    scenario = specimen.state.scenario
    assert scenario["settlement_reference"] == "exchange_futures_prices"
    assert scenario["unhedged_year"] > 2004
    assert f"did not hedge any of its {scenario['unhedged_year']}" in specimen.text
    with pytest.raises(ValueError):
        exchange_settlement_specimen(31, Era.PRE2001, fiscal_year=2000)


# -- capped controlled trading program (T9) ------------------------------


def test_trading_program_is_capped_and_two_sided():
    specimen = trading_program_specimen(41, Era.FAS133, fiscal_year=2007)
    scenario = specimen.state.scenario
    assert scenario["trading_program"] is True
    assert scenario["daily_cap"]["volume"] > 0
    assert scenario["speculation_policy"] == "no_speculation"
    stances = {inst.stance for inst in specimen.state.instruments if inst.stance}
    assert stances == {FuturesStance.LONG, FuturesStance.SHORT}
    assert specimen.state.proves_position(CP)
    assert "controlled trading program" in specimen.text


# -- input-cost hedges: three-way collars and freight (T12) --------------


def test_input_hedges_carry_the_three_way_construction_and_freight():
    specimen = input_hedge_specimen(51, Era.FAS161, fiscal_year=2012)
    compositions = {inst.composition for inst in specimen.state.instruments}
    assert "three_way_collar" in compositions
    assert "forward_freight_agreement" in compositions
    scenario = specimen.state.scenario
    assert scenario["construction"] == "three_way_collar"
    assert scenario["sold_put_below_floor"] is True
    assert scenario["freight_sibling"] is True
    assert specimen.state.proves_position(CP)
    assert "forward freight agreements" in specimen.text
    with pytest.raises(ValueError):
        input_hedge_specimen(51, Era.FAS133, fiscal_year=2007)


# -- weather derivatives as a written product line (T8) ------------------


def test_weather_product_line_is_written_and_a_position():
    specimen = weather_product_specimen(61, Era.FAS133, fiscal_year=2005)
    (inst,) = specimen.state.instruments
    assert inst.composition == "weather_derivative"
    assert inst.side is InstrumentSide.ISSUED
    assert is_position_instrument(inst)
    assert specimen.state.proves_position(CP)
    assert specimen.state.scenario["writer"] is True
    assert "weather derivatives" in specimen.text


# -- determinism ----------------------------------------------------------


def test_mined_families_are_deterministic():
    builders = [
        lambda: npns_election_specimen("portfolio", 99, Era.FAS133),
        lambda: not_designated_book_specimen(99, Era.OFFSETTING_ASU),
        lambda: collar_basis_specimen(99, Era.FAS161, fiscal_year=2012),
        lambda: trading_program_specimen(99, Era.OFFSETTING_ASU),
        lambda: input_hedge_specimen(99, Era.OFFSETTING_ASU),
        lambda: program_none_at_anchor_specimen(99, Era.OFFSETTING_ASU),
    ]
    for build in builders:
        first, second = build(), build()
        assert first.text == second.text
        assert first.state.instruments == second.state.instruments
