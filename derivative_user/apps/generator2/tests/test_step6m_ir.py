"""Step-6m IR specimens: the mined IR constructions.

Every claim is proved from the specimen's state record; prose
is read only in construction checks, which assert that a priced
construction's surface form occurs across a fixed seed range —
never that a proof follows from it. Era refusals pin the mined
specimens' era attestation.
"""

from __future__ import annotations

import random

import pytest

from derivative_user.apps.generator2 import aoci, constructions, irforms, tables
from derivative_user.apps.generator2.contracts import (
    Era,
    PositionKind,
    RiskClass,
)
from derivative_user.apps.generator2.inventory import load_compositions

SEEDS = range(12)


def _deterministic(builder, era):
    first = builder(41, era)
    second = builder(41, era)
    assert first.text == second.text
    assert first.state.instruments == second.state.instruments
    assert first.state.scenario == second.state.scenario


# ---------------------------------------------------------------
# T4 — two-way debt-mix management with a basis swap
# ---------------------------------------------------------------


def test_basis_swap_state_proves_the_construction():
    for seed in SEEDS:
        specimen = irforms.basis_swap_specimen(seed, Era.PRE2001)
        scenario = specimen.state.scenario
        assert scenario["family"] == "debt_mix_basis_swap"
        mix = scenario["target_mix"]
        assert mix["fixed_pct"] + mix["variable_pct"] == 100
        assert scenario["conversions"] == [
            "variable_to_fixed",
            "fixed_to_variable",
        ]
        compositions = [inst.composition for inst in specimen.state.instruments]
        assert compositions.count("interest_rate_basis_swap") == 1
        assert compositions.count("interest_rate_swap") == 2
        assert specimen.state.proves_position(RiskClass.IR)
        assert specimen.state.exposure_counts[RiskClass.IR] == 3


def test_basis_swap_prose_carries_both_directions():
    texts = [irforms.basis_swap_specimen(s, Era.FAS133).text for s in SEEDS]
    assert all("variable-to-variable" in text for text in texts)
    assert all("convert fixed-rate debt to variable-rate debt" in t for t in texts)


def test_basis_swap_era_refusals():
    for era in (Era.FAS161, Era.OFFSETTING_ASU):
        with pytest.raises(ValueError):
            irforms.basis_swap_specimen(1, era)
    _deterministic(irforms.basis_swap_specimen, Era.PRE2001)


# ---------------------------------------------------------------
# T7 — SFAS 133 adoption with no transition adjustment
# ---------------------------------------------------------------


def test_adoption_no_adjustment_state():
    specimen = aoci.adoption_no_adjustment_specimen(3, Era.FAS133)
    scenario = specimen.state.scenario
    assert scenario["family"] == "adoption_no_transition_adjustment"
    assert scenario["transition_adjustment"] == 0
    assert specimen.state.instruments == ()
    assert not specimen.state.proves_position(RiskClass.IR)
    assert "resulted in no transition adjustment" in specimen.text


def test_adoption_no_adjustment_differs_from_cumulative_effect():
    plain = aoci.adoption_no_adjustment_specimen(3, Era.FAS133)
    cumulative = aoci.adoption_specimen(3, Era.FAS133)
    assert plain.state.scenario["family"] != cumulative.state.scenario["family"]
    assert cumulative.state.scenario["cumulative_effect_amount"] > 0


def test_adoption_no_adjustment_era_refusals():
    for era in (Era.PRE2001, Era.FAS161, Era.OFFSETTING_ASU):
        with pytest.raises(ValueError):
            aoci.adoption_no_adjustment_specimen(1, era)


# ---------------------------------------------------------------
# T10 — treasury locks in the instrument menu
# ---------------------------------------------------------------


def test_treasury_lock_composition_carried():
    compositions = load_compositions()
    record = compositions["treasury_lock"]
    assert record.risk_class is RiskClass.IR
    assert record.phrase() == "treasury lock"


def test_menu_lists_and_places_treasury_lock():
    specimen = constructions.menu_specimen(5, Era.FAS133, RiskClass.IR)
    listed = specimen.state.scenario["listed"]
    assert "treasury_lock" in listed
    placed = [inst.composition for inst in specimen.state.instruments]
    assert sorted(placed) == sorted(listed)


# ---------------------------------------------------------------
# T12 — location and fair value table, split by designation
# ---------------------------------------------------------------


def test_location_tables_split_by_designation():
    for seed in SEEDS:
        specimen = irforms.location_tables_specimen(seed, Era.FAS161)
        realized = specimen.state.scenario["tables"]
        assert len(realized) == 2
        for table in realized:
            assert table["kind"] == "location_fair_value"
            assert "Balance sheet location" in table["columns"]
            assert table["placement"] == "notes"
            for row in table["rows"]:
                assert row["values"]["Balance sheet location"]
        designated_rows = realized[0]["rows"]
        plain_rows = realized[1]["rows"]
        assert {row["class"] for row in designated_rows} == {"IR", "FX", "CP"}
        assert {row["class"] for row in plain_rows} == {"IR", "FX"}
        # The split is the instruments' own flags, read back
        # from the placed set the tables were realized over.
        flags = {
            (inst.risk_class, inst.designated) for inst in specimen.state.instruments
        }
        assert (RiskClass.IR, True) in flags
        assert (RiskClass.IR, False) in flags
        assert specimen.state.proves_position(RiskClass.IR)


def test_location_tables_era_refusals():
    for era in (Era.PRE2001, Era.FAS133):
        with pytest.raises(ValueError):
            irforms.location_tables_specimen(1, era)
        with pytest.raises(tables.TableUnavailableError):
            tables.realize_table(
                tables.TableKind.LOCATION_FV,
                era=era,
                rng=random.Random(1),
                instruments=irforms.location_tables_specimen(
                    1, Era.FAS161
                ).state.instruments,
            )
    _deterministic(irforms.location_tables_specimen, Era.OFFSETTING_ASU)


# ---------------------------------------------------------------
# T14 — bank customer-accommodation swaps
# ---------------------------------------------------------------


def test_accommodation_state_proves_the_pair():
    for seed in SEEDS:
        specimen = irforms.accommodation_specimen(seed, Era.FAS161)
        scenario = specimen.state.scenario
        assert scenario["persona"]["role"] == "bank_intermediary"
        assert scenario["persona"]["industry"] == "commercial banking"
        assert scenario["legs"] == ["customer_facing", "offsetting_dealer"]
        pair = specimen.state.linked_instruments("accommodation")
        assert len(pair) == 2
        assert all(not inst.designated for inst in pair)
        assert specimen.state.proves_position(RiskClass.IR)
        assert specimen.state.exposure_counts[RiskClass.IR] == 2


def test_accommodation_era_refusal():
    with pytest.raises(ValueError):
        irforms.accommodation_specimen(1, Era.PRE2001)
    _deterministic(irforms.accommodation_specimen, Era.FAS133)


# ---------------------------------------------------------------
# T15 — non-designated IR swap + CCIRS pair on one loan
# ---------------------------------------------------------------


def test_redenomination_state_proves_both_rows():
    for seed in SEEDS:
        specimen = irforms.redenomination_specimen(seed, Era.FAS161)
        scenario = specimen.state.scenario
        assert scenario["designated"] is False
        assert scenario["earnings_lines"] == {
            "IR": "interest expense",
            "FX": "other income (expense)",
        }
        loan = scenario["loan"]
        assert loan["currency_from"] == "U.S. dollar"
        assert loan["index_from"] == "LIBOR"
        assert loan["currency_to"] != loan["currency_from"]
        pair = specimen.state.linked_instruments("redenomination")
        assert len(pair) == 2
        assert all(not inst.designated for inst in pair)
        assert specimen.state.proves_position(RiskClass.IR)
        assert specimen.state.proves_ccirs(RiskClass.FX)


def test_redenomination_era_refusal():
    with pytest.raises(ValueError):
        irforms.redenomination_specimen(1, Era.PRE2001)
    _deterministic(irforms.redenomination_specimen, Era.OFFSETTING_ASU)


# ---------------------------------------------------------------
# T16 — per-swap detail table
# ---------------------------------------------------------------


def test_swap_detail_rows_carry_the_mined_columns():
    for seed in SEEDS:
        specimen = irforms.swap_detail_specimen(seed, Era.FAS161)
        table = specimen.state.scenario["table"]
        assert table["kind"] == "swap_detail"
        for column in (
            "Floating index",
            "Fixed rate",
            "Balance sheet location",
            "Maturity",
        ):
            assert column in table["columns"]
        assert len(table["rows"]) == 3
        for row in table["rows"]:
            assert row["class"] == "IR"
            assert row["composition"] == "interest_rate_swap"
            assert row["values"]["Floating index"]
            assert row["values"]["Fixed rate"].endswith("%")
            assert row["values"]["Balance sheet location"]
        assert specimen.state.proves_position(RiskClass.IR)


def test_swap_detail_era_refusals():
    for era in (Era.PRE2001, Era.FAS133):
        with pytest.raises(ValueError):
            irforms.swap_detail_specimen(1, era)
    _deterministic(irforms.swap_detail_specimen, Era.FAS161)


# ---------------------------------------------------------------
# T17 — gross fair values not offset, by master-netting status
# ---------------------------------------------------------------


def test_gross_netting_rows_carry_status_and_designation():
    specimen = irforms.gross_netting_specimen(9, Era.OFFSETTING_ASU)
    table = specimen.state.scenario["table"]
    assert table["kind"] == "gross_netting"
    assert table["era"] == "offsetting_asu"
    designations = set()
    for row in table["rows"]:
        assert row["values"]["Master netting"] in (
            "Subject to master netting arrangements",
            "Not subject to master netting arrangements",
        )
        designations.add(row["values"]["Designation"])
    assert designations == {"Designated as hedging instruments", "Not designated"}
    compositions = [row["composition"] for row in table["rows"]]
    assert "treasury_lock" in compositions
    lock_row = next(
        row for row in table["rows"] if row["composition"] == "treasury_lock"
    )
    assert lock_row["values"]["Designation"] == "Not designated"


def test_gross_netting_status_split_attested_across_seeds():
    statuses = set()
    for seed in range(40):
        specimen = irforms.gross_netting_specimen(seed, Era.OFFSETTING_ASU)
        for row in specimen.state.scenario["table"]["rows"]:
            statuses.add(row["values"]["Master netting"])
    assert statuses == {
        "Subject to master netting arrangements",
        "Not subject to master netting arrangements",
    }


def test_gross_netting_era_refusals():
    for era in (Era.PRE2001, Era.FAS133, Era.FAS161):
        with pytest.raises(ValueError):
            irforms.gross_netting_specimen(1, era)
    _deterministic(irforms.gross_netting_specimen, Era.OFFSETTING_ASU)


# ---------------------------------------------------------------
# T18 — forward-starting swaps
# ---------------------------------------------------------------


def test_forward_starting_state():
    for seed in SEEDS:
        specimen = irforms.forward_starting_specimen(seed, Era.OFFSETTING_ASU)
        scenario = specimen.state.scenario
        assert scenario["family"] == "forward_starting"
        assert scenario["settled_at"] == "issuance"
        assert scenario["hedged_item"].startswith("the forecasted issuance")
        (inst,) = specimen.state.instruments
        assert inst.composition == "forward_starting_swap"
        assert inst.position is PositionKind.EXITED
        assert inst.designated
        assert inst.entry_year is not None and inst.maturity_year is not None
        assert inst.entry_year < inst.maturity_year
        assert specimen.state.proves_position(RiskClass.IR)


def test_forward_starting_era_refusal():
    with pytest.raises(ValueError):
        irforms.forward_starting_specimen(1, Era.PRE2001)
    _deterministic(irforms.forward_starting_specimen, Era.FAS161)


# ---------------------------------------------------------------
# T19 — layered percentage-of-notional coverage
# ---------------------------------------------------------------


def test_layered_coverage_steps_step_up():
    for seed in SEEDS:
        specimen = irforms.layered_coverage_specimen(seed, Era.OFFSETTING_ASU)
        steps = specimen.state.scenario["coverage_steps"]
        assert len(steps) == 2
        assert steps[0]["pct"] < steps[1]["pct"]
        assert steps[0]["until_year"] < steps[1]["until_year"]
        assert all(step["blended_rate"] for step in steps)
        assert specimen.state.proves_position(RiskClass.IR)
        assert all(inst.designated for inst in specimen.state.instruments)


def test_layered_coverage_era_refusals():
    for era in (Era.PRE2001, Era.FAS133, Era.FAS161):
        with pytest.raises(ValueError):
            irforms.layered_coverage_specimen(1, era)
    _deterministic(irforms.layered_coverage_specimen, Era.OFFSETTING_ASU)
