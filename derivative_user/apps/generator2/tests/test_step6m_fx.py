"""Step-6m FX specimens: the mined FX constructions.

Every claim is proved from the specimen's state record; prose is
read only in construction checks, which assert that a priced
construction's surface form occurs — never that a proof follows
from it. Sources: census/mined-templates-fx.md (T1–T20).
"""

from __future__ import annotations

import random

import pytest

from derivative_user.apps.generator2 import fxforms
from derivative_user.apps.generator2.contracts import (
    CcirsForm,
    CrossCurrencySwap,
    Era,
    InstrumentState,
    PositionKind,
    RiskClass,
    SpecimenRequest,
    position_at_anchor,
)
from derivative_user.apps.generator2.generate import generate
from derivative_user.apps.generator2.inventory import (
    compositions_for,
    load_compositions,
    load_exposure_compositions,
)
from derivative_user.apps.generator2.tables import (
    TableKind,
    TableUnavailableError,
    realize_table,
)

FX = RiskClass.FX


# -- T1: deferral-era forwards (pre2001, era-locked) -------------------


def test_t1_deferral_forward_state_and_era_lock():
    specimen = fxforms.deferral_forward_specimen(11, Era.PRE2001)
    assert specimen.state.proves_position(FX)
    assert all(not inst.designated for inst in specimen.state.instruments)
    settlement = specimen.state.scenario["settlement"]
    assert settlement["direction"] in ("inflows", "outflows")
    assert len(settlement) == 3  # direction plus the two years' amounts
    assert specimen.state.scenario["designation_vocabulary"] is False
    # Construction check: no designation-era vocabulary in the form.
    assert "designat" not in specimen.text
    assert "fair value" not in specimen.text
    with pytest.raises(ValueError):
        fxforms.deferral_forward_specimen(11, Era.FAS133)


# -- T2: definition enumeration (no position) ---------------------------


def test_t2_definition_enumeration_proves_no_position():
    specimen = fxforms.definition_enumeration_specimen(11, Era.PRE2001)
    assert specimen.state.instruments == ()
    for cls in RiskClass:
        assert not specimen.state.proves_position(cls)
    scenario = specimen.state.scenario
    assert scenario["defined_term"] == "Swap Contract"
    assert "foreign exchange agreement" in scenario["enumerated_instruments"]
    assert "cross-currency rate swap agreement" in specimen.text


# -- T3: translation rollforward (arithmetic proved from state) ---------


def test_t3_translation_rollforward_arithmetic():
    for seed in range(10):
        specimen = fxforms.translation_rollforward_specimen(seed, Era.FAS161)
        scenario = specimen.state.scenario
        assert (
            scenario["beginning_balance"] + scenario["translation_change"]
            == scenario["ending_balance"]
        )
        assert not specimen.state.proves_position(FX)


# -- T5: guideline co-occurrence ----------------------------------------


def test_t5_guideline_cooccurrence_legs():
    specimen = fxforms.guideline_cooccurrence_specimen(11, Era.FAS133)
    assert specimen.state.scenario["legs"] == [
        "guidelines",
        "natural_mechanisms",
        "dated_none_in_place",
    ]
    assert specimen.state.instruments == ()
    assert "no such hedging instruments in place" in specimen.text
    with pytest.raises(ValueError):
        fxforms.guideline_cooccurrence_specimen(11, Era.PRE2001)


# -- T7: designation split ----------------------------------------------


def test_t7_designation_split_flags():
    specimen = fxforms.designation_split_specimen(11, Era.FAS133)
    flags = sorted(inst.designated for inst in specimen.state.instruments)
    assert flags == [False, True]
    assert specimen.state.proves_position(FX)
    assert specimen.state.scenario["designated"] == 1
    assert specimen.state.scenario["undesignated"] == 1


# -- T8: valuation source ------------------------------------------------


def test_t8_valuation_source_state():
    specimen = fxforms.valuation_source_specimen(11, Era.FAS133)
    assert specimen.state.proves_position(FX)
    assert specimen.state.scenario["valuation_source"] == "bank quotes"
    assert "quotes from banks" in specimen.text


# -- T9: FX leg schedule table -------------------------------------------


def test_t9_leg_schedule_rows_carry_leg_direction():
    instruments = (
        InstrumentState(
            risk_class=FX, composition="fx_forward", position=PositionKind.HELD
        ),
        InstrumentState(
            risk_class=FX,
            composition="fx_forward",
            position=PositionKind.DESIGNATED,
            designated=True,
        ),
    )
    text, state = realize_table(
        TableKind.FX_LEG_SCHEDULE,
        era=Era.FAS133,
        rng=random.Random(7),
        instruments=instruments,
        date="December 31, 2001",
        year=2001,
    )
    assert len(state.rows) == 2
    for row in state.rows:
        values = dict(row.values)
        assert values["Receive"] != values["Pay"]
        assert row.composition == "fx_forward"
        assert row.risk_class is FX
    assert "Functional currency" in text
    with pytest.raises(TableUnavailableError):
        realize_table(
            TableKind.FX_LEG_SCHEDULE,
            era=Era.PRE2001,
            rng=random.Random(7),
            instruments=instruments,
        )


# -- T10: anchor pair ------------------------------------------------------


def test_t10_anchor_pair_truth():
    specimen = fxforms.anchor_pair_specimen(11, Era.FAS133)
    (inst,) = specimen.state.instruments
    anchor_year = inst.entry_year
    assert anchor_year is not None
    assert position_at_anchor(inst, anchor_year) is PositionKind.EXITED
    assert specimen.state.scenario["in_year_use"] is True
    assert specimen.state.scenario["open_at_anchor"] is False
    assert "no open contracts related to accounts receivable" in specimen.text


# -- T11: parent on behalf ---------------------------------------------------


def test_t11_parent_on_behalf_facts_render_from_state():
    specimen = fxforms.parent_on_behalf_specimen(11, Era.FAS133)
    scenario = specimen.state.scenario
    assert scenario["actor"] == "parent"
    assert scenario["exposure_owner"] == "subsidiary"
    assert f"{scenario['percent_hedged']}%" in specimen.text
    assert f"sale of ${scenario['sell_notional']} million" in specimen.text
    assert f"purchase of ${scenario['buy_notional']} million" in specimen.text
    assert f"{scenario['horizon_months']}-month period" in specimen.text
    assert specimen.state.proves_position(FX)


# -- T12: EX-13 intercompany loan set -----------------------------------------


def test_t12_ex13_loan_set_carriage():
    docset = fxforms.ex13_loan_set(11, Era.FAS161)
    assert len(docset.documents) == 2
    primary, exhibit = docset.documents
    assert primary.state.instruments == ()
    assert exhibit.state.instruments == ()
    # The loan carries the FX truth; no derivative position exists.
    assert not docset.state.proves_position(FX)
    scenario = docset.state.scenario
    assert scenario["form"] == "ex13_intercompany_loan"
    assert scenario["fx_carrier"] == "intercompany_loans"
    assert scenario["evidence_document"] == "ex13"
    assert "analogous to equity" in exhibit.text
    with pytest.raises(ValueError):
        fxforms.ex13_loan_set(11, Era.FAS133)


# -- T15: acquisition forward ---------------------------------------------------


def test_t15_acquisition_forward_state():
    specimen = fxforms.acquisition_forward_specimen(11, Era.FAS161)
    scenario = specimen.state.scenario
    assert scenario["hedged_item"] == "fx_business_combination"
    (inst,) = specimen.state.instruments
    assert inst.position is PositionKind.EXITED
    assert inst.entry_year == scenario["gain_year"]
    exposures = load_exposure_compositions()
    assert exposures["fx_business_combination"].pairs_with(PositionKind.EXITED)
    assert exposures["fx_receivables_balance"].pairs_with(PositionKind.HELD)


# -- T16: not-designated offset ---------------------------------------------------


def test_t16_not_designated_never_dedesignated():
    specimen = fxforms.not_designated_offset_specimen(11, Era.FAS161)
    assert specimen.state.proves_position(FX)
    for inst in specimen.state.instruments:
        assert inst.designated is False
        assert inst.dedesignated is False
    assert "not designated as hedges" in specimen.text
    notionals = specimen.state.scenario["notionals"]
    assert len(notionals) == 2


# -- T18: subsidiary book ---------------------------------------------------------


def test_t18_subsidiary_book_splits():
    specimen = fxforms.subsidiary_book_specimen(11, Era.OFFSETTING_ASU)
    scenario = specimen.state.scenario
    splits = scenario["splits"]
    assert len(splits) == 3
    assert len({split["country"] for split in splits}) == 3
    for split in splits:
        assert f"${split['notional']} million" in specimen.text
        assert split["country"] in specimen.text
    assert scenario["fair_value_hedges_designated"] is False
    assert all(inst.designated for inst in specimen.state.instruments)
    with pytest.raises(ValueError):
        fxforms.subsidiary_book_specimen(11, Era.FAS161)


# -- T19: CCIRS combination ---------------------------------------------------------


def test_t19_ccirs_combination_members():
    specimen = fxforms.ccirs_combination_specimen(11, Era.OFFSETTING_ASU)
    by_composition = {inst.composition: inst for inst in specimen.state.instruments}
    assert set(by_composition) == {
        "fx_forward",
        "cross_currency_swap",
        "fx_collar",
    }
    # The swap is a plain FX-book instrument here, not the R-B1
    # projection: no ccirs flag, no ir row.
    swap = by_composition["cross_currency_swap"]
    assert swap.ccirs is False
    assert swap.risk_class is FX
    assert by_composition["fx_forward"].designated is True
    assert by_composition["fx_collar"].designated is False
    scenario = specimen.state.scenario
    assert f"${scenario['average_notional']} million" in specimen.text
    with pytest.raises(ValueError):
        fxforms.ccirs_combination_specimen(11, Era.FAS161)


def test_fx_collar_composition_carried():
    compositions = load_compositions()
    collar = compositions["fx_collar"]
    assert collar.risk_class is FX
    pool = compositions_for(compositions, FX, Era.OFFSETTING_ASU)
    assert collar in pool


# -- T20: fixed-to-fixed CCIRS as net investment hedge ------------------------------


def test_t20_net_investment_hedge_double_grounds():
    swap = CrossCurrencySwap(form=CcirsForm.FIXED_TO_FIXED, net_investment_hedge=True)
    assert swap.grounded_classes() == (FX, RiskClass.IR)
    specimen = generate(
        SpecimenRequest(
            seed=5,
            era=Era.OFFSETTING_ASU,
            positions={FX: PositionKind.DESIGNATED, RiskClass.IR: PositionKind.HELD},
            ccirs=swap,
        )
    )
    assert specimen.state.proves_ccirs(FX)
    assert specimen.state.proves_ccirs(RiskClass.IR)
    # Construction checks: the conversion prose occurs.
    assert "net investment" in specimen.text
    assert "economically converting" in specimen.text


def test_t20_contract_bans():
    with pytest.raises(ValueError):
        CrossCurrencySwap(form=CcirsForm.FLOATING_LEG, net_investment_hedge=True)
    with pytest.raises(ValueError):
        CrossCurrencySwap(
            form=CcirsForm.FIXED_TO_FIXED,
            net_investment_hedge=True,
            no_ir_swaps_statement=True,
        )
    # The unframed form still grounds fx alone (R-B1 v3).
    unframed = CrossCurrencySwap(form=CcirsForm.FIXED_TO_FIXED)
    assert unframed.grounded_classes() == (FX,)


# -- determinism ---------------------------------------------------------------------


def test_fxforms_determinism():
    for build in (
        lambda: fxforms.parent_on_behalf_specimen(42, Era.FAS133),
        lambda: fxforms.subsidiary_book_specimen(42, Era.OFFSETTING_ASU),
        lambda: fxforms.translation_rollforward_specimen(42, Era.PRE2001),
    ):
        first, second = build(), build()
        assert first.text == second.text
        assert first.state.scenario == second.state.scenario
