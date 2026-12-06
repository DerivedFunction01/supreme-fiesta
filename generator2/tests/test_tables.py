"""Table engine tests (plan step 6c, census matrix Intent 10).

The engine's claims, tested against state, never against a prose
read: every kind realizes with a state record naming its kind,
era, placement, and rows; era placement binds from the era
registers; a kind an era denies is refused by construction; and
the composer's table family rides the engine at the register's
placement, with the table's state in the specimen's state record.
"""

import random

import pytest

from generator2.contracts import (
    Era,
    InstrumentState,
    LengthBand,
    PositionKind,
    RiskClass,
    SpecimenRequest,
    StatementLocation,
)
from generator2.generate import generate
from generator2.tables import (
    TableKind,
    TableUnavailableError,
    available_kinds,
    realize_table,
)


def _inst(cls, composition, position=PositionKind.HELD, **kw):
    return InstrumentState(
        risk_class=cls,
        composition=composition,
        position=position,
        designated=position is PositionKind.DESIGNATED,
        **kw,
    )


def _panel():
    return (
        _inst(RiskClass.IR, "interest_rate_swap", PositionKind.DESIGNATED),
        _inst(RiskClass.IR, "interest_rate_cap"),
        _inst(RiskClass.FX, "fx_forward"),
        _inst(RiskClass.EQ, "equity_option"),
    )


def _realize(kind, era, instruments=None, **kw):
    return realize_table(
        kind,
        era=era,
        rng=random.Random(20261205),
        instruments=_panel() if instruments is None else instruments,
        date="December 31, 2011",
        year=2011,
        **kw,
    )


# -- every kind realizes, with state --------------------------------


@pytest.mark.parametrize(
    "kind",
    [
        TableKind.FAIR_VALUE_GRID,
        TableKind.NOTIONAL_VS_FV,
        TableKind.MATURITY,
        TableKind.COMPARATIVE,
        TableKind.FX_EXPOSURE,
        TableKind.ASSET_LIABILITY_FV,
    ],
)
def test_instrument_kinds_realize_with_state(kind):
    text, state = _realize(kind, Era.FAS161)
    assert state.kind is kind
    assert state.era is Era.FAS161
    assert state.placement is StatementLocation.NOTES
    assert state.rows
    assert state.instrument_rows()
    for row in state.instrument_rows():
        assert row.composition
        assert row.risk_class is not None
        assert set(dict(row.values)) == set(state.columns[1:])
    assert text.startswith(state.lead_in[0].upper() + state.lead_in[1:])
    # Proof reads state: the rendered rows are the state's rows.
    for row in state.rows:
        assert row.label in text


def test_fx_exposure_carries_only_fx_rows():
    _, state = _realize(TableKind.FX_EXPOSURE, Era.FAS133)
    assert state.rows
    assert all(row.risk_class is RiskClass.FX for row in state.rows)
    assert state.placement is StatementLocation.FINANCIAL_STATEMENTS


def test_aoci_kinds_carry_designated_classes():
    _, recon = _realize(TableKind.AOCI_RECONCILIATION, Era.FAS161)
    assert [row.risk_class for row in recon.rows] == [RiskClass.IR]
    # The ending balance is arithmetic on the row's own values.
    for row in recon.rows:
        values = dict(row.values)
        cols = recon.columns[1:]
        assert values[cols[3]] == values[cols[0]] + values[cols[1]] - values[cols[2]]
    _, reclass = _realize(TableKind.AOCI_RECLASSIFICATION, Era.FAS161)
    assert [row.risk_class for row in reclass.rows] == [RiskClass.IR]
    location = dict(reclass.rows[0].values)[reclass.columns[2]]
    assert isinstance(location, str) and location


def test_derivative_impact_carries_position_classes():
    _, state = _realize(TableKind.DERIVATIVE_IMPACT, Era.OFFSETTING_ASU)
    assert {row.risk_class for row in state.rows} == {
        RiskClass.IR,
        RiskClass.FX,
        RiskClass.EQ,
    }


def test_fv_hierarchy_rows_sum_to_their_totals():
    _, state = _realize(TableKind.FV_HIERARCHY, Era.FAS161)
    cols = state.columns[1:]
    for row in state.rows:
        values = dict(row.values)
        assert (
            values[cols[0]] + values[cols[1]] + values[cols[2]]
            == values[cols[3]]
        )


def test_offsetting_rows_carry_the_gross_net_arithmetic():
    _, state = _realize(TableKind.OFFSETTING, Era.OFFSETTING_ASU)
    cols = state.columns[1:]
    for row in state.rows:
        values = dict(row.values)
        assert values[cols[2]] == values[cols[0]] - values[cols[1]]
        assert values[cols[4]] == values[cols[2]] - values[cols[3]]


def test_maturity_places_notional_in_the_maturity_bucket():
    inst = _inst(
        RiskClass.IR, "interest_rate_swap", maturity_year=2014
    )
    _, state = _realize(TableKind.MATURITY, Era.FAS161, instruments=(inst,))
    (row,) = state.rows
    values = dict(row.values)
    nonzero = [col for col, value in values.items() if value]
    assert nonzero == ["2014"]


@pytest.mark.parametrize(
    "kind",
    [TableKind.BALANCE_SHEET, TableKind.INCOME_STATEMENT, TableKind.CASH_FLOW],
)
def test_statement_kinds_realize_without_instruments(kind):
    text, state = _realize(kind, Era.PRE2001, instruments=())
    assert state.placement is StatementLocation.FINANCIAL_STATEMENTS
    assert len(state.rows) >= 8
    assert not state.instrument_rows()
    assert all(row.composition == "" for row in state.rows)
    assert state.rows[0].label in text


# -- era discipline ---------------------------------------------------


def test_placement_binds_from_the_register():
    _, early = _realize(TableKind.FAIR_VALUE_GRID, Era.PRE2001)
    _, late = _realize(TableKind.FAIR_VALUE_GRID, Era.FAS161)
    assert early.placement is StatementLocation.FINANCIAL_STATEMENTS
    assert late.placement is StatementLocation.NOTES


def test_explicit_placement_against_the_register_is_refused():
    with pytest.raises(TableUnavailableError):
        _realize(
            TableKind.FAIR_VALUE_GRID,
            Era.FAS161,
            placement=StatementLocation.FINANCIAL_STATEMENTS,
        )


@pytest.mark.parametrize(
    "kind,era",
    [
        (TableKind.OFFSETTING, Era.FAS161),  # offsetting era only
        (TableKind.OFFSETTING, Era.PRE2001),
        (TableKind.FV_HIERARCHY, Era.FAS133),  # tabular era only
        (TableKind.DERIVATIVE_IMPACT, Era.FAS133),
        (TableKind.AOCI_RECONCILIATION, Era.PRE2001),  # designation regime
        (TableKind.AOCI_RECLASSIFICATION, Era.PRE2001),
    ],
)
def test_denied_kinds_are_refused_by_construction(kind, era):
    with pytest.raises(TableUnavailableError):
        _realize(kind, era)


def test_available_kinds_follow_the_registers():
    pre = available_kinds(Era.PRE2001)
    assert TableKind.OFFSETTING not in pre
    assert TableKind.AOCI_RECONCILIATION not in pre
    assert TableKind.FAIR_VALUE_GRID in pre
    asu = available_kinds(Era.OFFSETTING_ASU)
    assert set(asu) == set(TableKind)


def test_empty_kinds_are_refused():
    with pytest.raises(TableUnavailableError):
        _realize(TableKind.FX_EXPOSURE, Era.FAS161, instruments=_panel()[0:2])
    with pytest.raises(TableUnavailableError):
        _realize(TableKind.AOCI_RECONCILIATION, Era.FAS161, instruments=_panel()[2:])


def test_realization_is_deterministic():
    first = _realize(TableKind.FAIR_VALUE_GRID, Era.FAS161)
    second = _realize(TableKind.FAIR_VALUE_GRID, Era.FAS161)
    assert first[0] == second[0]
    assert first[1] == second[1]


# -- composer integration ----------------------------------------------


def _request(era, locations):
    return SpecimenRequest(
        seed=42,
        era=era,
        positions={RiskClass.IR: PositionKind.HELD, RiskClass.FX: PositionKind.HELD},
        locations=locations,
        length_band=LengthBand.MEDIUM,
        fiscal_year=1998 if era is Era.PRE2001 else 2011,
    )


def test_composer_table_rides_at_the_register_placement():
    early = generate(
        _request(Era.PRE2001, (StatementLocation.FINANCIAL_STATEMENTS,))
    )
    (table,) = early.state.scenario["tables"]
    assert table["kind"] == "fair_value_grid"
    assert table["placement"] == "financial_statements"
    late = generate(_request(Era.FAS161, (StatementLocation.NOTES,)))
    (table,) = late.state.scenario["tables"]
    assert table["kind"] == "fair_value_grid"
    assert table["placement"] == "notes"
    # The grid is in the notes text, after the class sections.
    assert "Notional amount" in late.text


def test_composer_table_state_proves_the_placed_instruments():
    specimen = generate(
        _request(Era.FAS161, (StatementLocation.NOTES,))
    )
    (table,) = specimen.state.scenario["tables"]
    carried = {row["composition"] for row in table["rows"]}
    placed = {
        inst.composition
        for inst in specimen.state.instruments
        if inst.position in (PositionKind.HELD, PositionKind.DESIGNATED)
    }
    assert carried == placed
    assert specimen.state.json_summary["tables"] == ["fair_value_grid"]


def test_no_table_where_the_register_places_none_of_the_locations():
    # A fas161 specimen whose locations name no notes section
    # carries no grid: the register places tables in the notes,
    # and the financial-statements location no longer borrows it.
    specimen = generate(
        _request(Era.FAS161, (StatementLocation.FINANCIAL_STATEMENTS,))
    )
    assert specimen.state.scenario["tables"] == []
