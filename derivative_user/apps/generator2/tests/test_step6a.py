"""Step-6a amendment tests: the CCIRS double-grounding projection,
instrument-side / classification facts, the gen state dimension,
anchor dating, the batch panel form, and the era reconciliation.

Shapes under test are the contracts amendments of census matrix
Intents 18–20 and final-pass rows M6 / M10, under the port map's
bindings (vocabularies local, shapes general).
"""

from __future__ import annotations

import pytest

from derivative_user.apps.generator2.contracts import (
    CcirsForm,
    CrossCurrencySwap,
    Era,
    InstrumentClassification,
    InstrumentSide,
    InstrumentState,
    PositionKind,
    RiskClass,
    SpecimenRequest,
    StateRecord,
    is_issuer_instrument,
    is_position_instrument,
    position_at_anchor,
)
from derivative_user.apps.generator2.eras import (
    UnknownEraError,
    all_registers,
    load_register,
)
from derivative_user.apps.generator2.generate import generate, generate_panel


def _record(instruments, **overrides) -> StateRecord:
    kwargs = {
        "seed": 1,
        "era": Era.FAS161,
        "era_register_version": "fas161-1",
        "scenario": {},
        "instruments": tuple(instruments),
        "exposure_counts": {cls: 0 for cls in RiskClass},
        "exposure_map": {cls: False for cls in RiskClass},
        "realized_near_pairs": (),
        "json_summary": {},
    }
    kwargs.update(overrides)
    return StateRecord(**kwargs)


def _inst(cls=RiskClass.EQ, **overrides) -> InstrumentState:
    kwargs = {
        "risk_class": cls,
        "composition": "warrant",
        "position": PositionKind.HELD,
    }
    kwargs.update(overrides)
    return InstrumentState(**kwargs)


# -- CCIRS configurations (Intent 18, R-B1 v1–v3) ---------------------


def test_ccirs_floating_leg_double_grounds_both_classes():
    request = SpecimenRequest(
        seed=61,
        era=Era.FAS161,
        positions={RiskClass.FX: PositionKind.HELD, RiskClass.IR: PositionKind.HELD},
        ccirs=CrossCurrencySwap(CcirsForm.FLOATING_LEG),
    )
    specimen = generate(request)
    state = specimen.state
    assert state.proves_ccirs(RiskClass.FX)
    assert state.proves_ccirs(RiskClass.IR)
    rows = state.linked_instruments("ccirs")
    assert {row.risk_class for row in rows} == {RiskClass.FX, RiskClass.IR}
    assert all(row.ccirs for row in rows)
    assert state.exposure_map[RiskClass.FX] and state.exposure_map[RiskClass.IR]
    assert "cross-currency" in specimen.text


def test_ccirs_plain_currency_swap_defeats_the_ir_leg():
    request = SpecimenRequest(
        seed=62,
        era=Era.FAS133,
        positions={RiskClass.FX: PositionKind.HELD},
        ccirs=CrossCurrencySwap(
            CcirsForm.PLAIN_CURRENCY_SWAP, no_ir_swaps_statement=True
        ),
    )
    state = generate(request).state
    assert state.proves_ccirs(RiskClass.FX)
    assert not state.proves_ccirs(RiskClass.IR)
    assert not state.proves_position(RiskClass.IR)
    defeated = [
        row
        for row in state.linked_instruments("ccirs")
        if row.risk_class is RiskClass.IR
    ]
    # The defeated class carries its defeating evidence in state:
    # the linked row in non-use form, proving no position.
    assert len(defeated) == 1
    assert defeated[0].position is PositionKind.NONUSE
    assert defeated[0].ccirs
    assert not state.exposure_map[RiskClass.IR]
    assert state.scenario["ccirs"]["grounded"] == ["FX"]


def test_ccirs_plain_configuration_requires_its_statement():
    with pytest.raises(ValueError):
        CrossCurrencySwap(CcirsForm.PLAIN_CURRENCY_SWAP)
    with pytest.raises(ValueError):
        CrossCurrencySwap(CcirsForm.PLAIN_CURRENCY_SWAP, rate_framing=True)
    with pytest.raises(ValueError):
        CrossCurrencySwap(CcirsForm.FLOATING_LEG, no_ir_swaps_statement=True)


def test_ccirs_fixed_to_fixed_framing_decides_the_ir_leg():
    framed = generate(
        SpecimenRequest(
            seed=63,
            era=Era.FAS161,
            positions={
                RiskClass.FX: PositionKind.HELD,
                RiskClass.IR: PositionKind.HELD,
            },
            ccirs=CrossCurrencySwap(CcirsForm.FIXED_TO_FIXED, rate_framing=True),
        )
    ).state
    assert framed.proves_ccirs(RiskClass.FX) and framed.proves_ccirs(RiskClass.IR)

    unframed = generate(
        SpecimenRequest(
            seed=63,
            era=Era.FAS161,
            positions={RiskClass.FX: PositionKind.HELD},
            ccirs=CrossCurrencySwap(CcirsForm.FIXED_TO_FIXED, rate_framing=False),
        )
    ).state
    assert unframed.proves_ccirs(RiskClass.FX)
    assert not unframed.proves_ccirs(RiskClass.IR)
    assert not unframed.proves_position(RiskClass.IR)


def test_ccirs_pre133_combined_form_is_era_bound():
    specimen = generate(
        SpecimenRequest(
            seed=64,
            era=Era.PRE2001,
            positions={
                RiskClass.FX: PositionKind.HELD,
                RiskClass.IR: PositionKind.HELD,
            },
            ccirs=CrossCurrencySwap(CcirsForm.PRE133_COMBINED),
            fiscal_year=1998,
        )
    )
    assert specimen.state.proves_ccirs(RiskClass.FX)
    assert specimen.state.proves_ccirs(RiskClass.IR)
    assert "interest rate and currency swap agreements" in specimen.text
    with pytest.raises(ValueError):
        SpecimenRequest(
            seed=64,
            era=Era.FAS133,
            positions={RiskClass.FX: PositionKind.HELD},
            ccirs=CrossCurrencySwap(CcirsForm.PRE133_COMBINED),
        )


def test_ccirs_grounded_class_cannot_be_marked_absent():
    with pytest.raises(ValueError):
        SpecimenRequest(
            seed=65,
            era=Era.FAS161,
            positions={
                RiskClass.FX: PositionKind.HELD,
                RiskClass.IR: PositionKind.ABSENT,
            },
            ccirs=CrossCurrencySwap(CcirsForm.FLOATING_LEG),
        )


# -- Instrument side / classification (Intent 20, R-B2 / R-B7) --------


def test_issued_equity_classified_own_share_is_issuer_not_position():
    inst = _inst(
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
    )
    assert is_issuer_instrument(inst)
    assert not is_position_instrument(inst)
    record = _record([inst])
    assert record.proves_issuer(RiskClass.EQ)
    assert not record.proves_position(RiskClass.EQ)


def test_liability_classified_own_share_forward_is_a_position():
    # R-B10's exception: a freestanding own-share instrument the
    # filing liability-classifies as a derivative is an eq position.
    inst = _inst(
        composition="equity_forward",
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.DERIVATIVE,
        own_share=True,
    )
    assert not is_issuer_instrument(inst)
    assert is_position_instrument(inst)
    assert _record([inst]).proves_position(RiskClass.EQ)


def test_entered_own_share_contract_is_a_position():
    inst = _inst(
        composition="equity_forward",
        side=InstrumentSide.ENTERED,
        classification=InstrumentClassification.EQUITY,
        own_share=True,
    )
    assert not is_issuer_instrument(inst)
    assert is_position_instrument(inst)


def test_unbifurcated_embedded_feature_carries_no_position():
    with pytest.raises(ValueError):
        _inst(
            cls=RiskClass.IR,
            composition="embedded_feature",
            embedded=True,
            bifurcated=False,
        )
    bifurcated = _inst(
        cls=RiskClass.IR,
        composition="embedded_feature",
        embedded=True,
        bifurcated=True,
    )
    assert is_position_instrument(bifurcated)
    nonuse = _inst(
        cls=RiskClass.IR,
        composition="embedded_feature",
        embedded=True,
        bifurcated=False,
        position=PositionKind.NONUSE,
    )
    assert not is_position_instrument(nonuse)


# -- Anchor dating (M10, R-A1 / R-D1 / R-D2) ---------------------------


def test_position_at_anchor_rules():
    held_late_maturity = _inst(cls=RiskClass.IR, entry_year=2010, maturity_year=2016)
    assert position_at_anchor(held_late_maturity, 2011) is PositionKind.HELD
    # An entry date before the anchor decides nothing on its own.
    held_no_maturity = _inst(cls=RiskClass.IR, entry_year=2009)
    assert position_at_anchor(held_no_maturity, 2011) is PositionKind.HELD
    designated = _inst(
        cls=RiskClass.IR,
        position=PositionKind.DESIGNATED,
        designated=True,
        entry_year=2010,
        maturity_year=2016,
    )
    assert position_at_anchor(designated, 2011) is PositionKind.DESIGNATED
    exited = _inst(
        cls=RiskClass.IR,
        position=PositionKind.EXITED,
        entry_year=2010,
        maturity_year=2016,
    )
    assert position_at_anchor(exited, 2011) is PositionKind.EXITED
    mention = _inst(cls=RiskClass.IR, position=PositionKind.MENTION_ONLY)
    assert position_at_anchor(mention, 2011) is PositionKind.MENTION_ONLY


def test_instrument_dates_must_be_ordered():
    with pytest.raises(ValueError):
        _inst(cls=RiskClass.IR, entry_year=2015, maturity_year=2012)


# -- The gen dimension (M6) --------------------------------------------


def test_gen_specimen_carries_gen_truth_and_no_class_position():
    request = SpecimenRequest(
        seed=66,
        era=Era.FAS161,
        positions={},
        gen_use=True,
    )
    specimen = generate(request)
    assert specimen.state.proves_gen_use()
    assert specimen.state.gen_use is not None
    for cls in RiskClass:
        assert not specimen.state.proves_position(cls)
    assert specimen.state.scenario["gen_use"] is True


def test_gen_truth_is_distinct_from_a_class_position():
    request = SpecimenRequest(
        seed=67,
        era=Era.FAS161,
        positions={RiskClass.IR: PositionKind.HELD},
        gen_use=True,
    )
    state = generate(request).state
    # Both truths stand, as different state: the gen statement
    # resolves to no class, and the IR row is a class position.
    assert state.proves_gen_use()
    assert state.proves_position(RiskClass.IR)
    plain = generate(
        SpecimenRequest(
            seed=67,
            era=Era.FAS161,
            positions={RiskClass.IR: PositionKind.HELD},
        )
    ).state
    assert not plain.proves_gen_use()


# -- The batch panel form ----------------------------------------------


def _era_grid() -> list[SpecimenRequest]:
    years = {
        Era.PRE2001: 1998,
        Era.FAS133: 2005,
        Era.FAS161: 2011,
        Era.OFFSETTING_ASU: 2024,
    }
    return [
        SpecimenRequest(
            seed=700 + index,
            era=era,
            positions={RiskClass.IR: PositionKind.HELD},
            fiscal_year=year,
        )
        for index, (era, year) in enumerate(years.items())
    ]


def test_panel_spans_the_era_grid_and_is_deterministic():
    grid = _era_grid()
    panel = generate_panel(grid)
    assert len(panel) == 4
    assert [s.state.era for s in panel] == [r.era for r in grid]
    assert [s.state.era_register_version for s in panel] == [
        "pre2001-1",
        "fas133-1",
        "fas161-1",
        "offsetting_asu-1",
    ]
    again = generate_panel(grid)
    assert [s.text for s in again] == [s.text for s in panel]
    assert [s.state for s in again] == [s.state for s in panel]
    assert generate_panel([]) == []


# -- Era reconciliation (port map §5): four registers, no fifth --------


def test_era_axis_has_four_registers_and_no_2019_split():
    assert [era.value for era in Era] == [
        "pre2001",
        "fas133",
        "fas161",
        "offsetting_asu",
    ]
    registers = all_registers()
    assert len(registers) == 4
    offsetting = load_register(Era.OFFSETTING_ASU)
    # The offsetting register spans 2013 onward with no internal
    # boundary: the classifier's 2019 split is a leaf-model axis,
    # not a prose-register boundary (contracts Era ruling).
    assert offsetting.year_rule == "year >= 2013"
    with pytest.raises(UnknownEraError):
        load_register("asu")
