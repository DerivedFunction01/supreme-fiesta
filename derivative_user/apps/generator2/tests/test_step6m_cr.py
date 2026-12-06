"""Step 6m-CR: the mined credit constructions (census/
mined-templates-cr.md). Each family's truth is proved from
generator state — the enumeration set the prose lists is the
set the state carries, the payout is the state's arithmetic,
and the TRS classing is proved in both directions."""

import pytest

from derivative_user.apps.generator2 import credit
from derivative_user.apps.generator2.contracts import Era, RiskClass
from derivative_user.apps.generator2.inventory import (
    compositions_for,
    load_compositions,
)

CR = RiskClass.CR


def test_credit_events_by_era():
    assert credit.credit_events_for(Era.PRE2001) == (
        "bankruptcy",
        "failure to pay",
        "obligation acceleration",
    )
    full = credit.credit_events_for(Era.FAS161)
    assert "repudiation" in full and "moratorium" in full
    assert credit.credit_events_for(Era.OFFSETTING_ASU) == (
        "default on contractually obligated interest or principal payments",
        "bankruptcy",
    )


def test_definition_enumeration_is_state_and_prose():
    for era in Era:
        s = credit.definition_specimen(11, era, direction="bought")
        events = s.state.scenario["credit_events"]
        assert events == list(credit.credit_events_for(era))
        for event in events:
            assert event in s.text
        assert s.state.proves_position(CR)
        assert s.state.scenario["direction"] == "bought"


def test_definition_rejects_bad_direction():
    with pytest.raises(ValueError):
        credit.definition_specimen(1, Era.FAS161, direction="sideways")


def test_mechanics_payout_arithmetic():
    s = credit.mechanics_specimen(4, Era.OFFSETTING_ASU)
    sc = s.state.scenario
    assert sc["payout_millions"] == (
        sc["notional_millions"] - sc["reference_value_millions"]
    )
    assert f"${sc['payout_millions']} million" in s.text
    assert "less the value of the referenced" in s.text
    with pytest.raises(ValueError):
        credit.mechanics_specimen(4, Era.PRE2001)


def test_basket_three_subforms_in_state():
    s = credit.basket_specimen(6, Era.FAS161)
    keys = {i.composition for i in s.state.instruments}
    assert keys == {
        "credit_default_swap",
        "first_to_default_cds",
        "credit_index_cds",
    }
    assert s.state.exposure_counts[CR] == 3
    assert "first-to-default" in s.text and "index" in s.text
    # No branded index position is generated (not attested).
    assert "CDX" not in s.text and "iTraxx" not in s.text
    with pytest.raises(ValueError):
        credit.basket_specimen(6, Era.FAS133)


def test_protection_table_split_and_maximum():
    s = credit.protection_table_specimen(8, Era.FAS161)
    table = s.state.scenario["protection_table"]
    rows = {r["label"]: r for r in table["rows"]}
    assert (
        table["maximum_potential_payments_millions"]
        == (rows["sold protection"]["notional_millions"])
    )
    assert len(s.state.instruments) == 2
    assert {d["direction"] for d in s.state.scenario["directions"]} == {
        "bought",
        "sold",
    }


def test_protection_table_purchased_zero_asymmetry():
    s = credit.protection_table_specimen(8, Era.OFFSETTING_ASU, purchased_zero=True)
    rows = {r["label"]: r for r in s.state.scenario["protection_table"]["rows"]}
    assert rows["purchased protection"]["notional_millions"] == 0
    assert rows["sold protection"]["notional_millions"] > 0
    assert len(s.state.instruments) == 1  # only the sold leg is placed
    with pytest.raises(ValueError):
        credit.protection_table_specimen(8, Era.FAS133)


def test_insured_cds_maximum_is_notional_plus_debt_service():
    s = credit.insured_cds_specimen(2, Era.OFFSETTING_ASU)
    sc = s.state.scenario
    assert sc["maximum_potential_payments_millions"] == (
        sc["notional_millions"] + sc["debt_service_millions"]
    )
    assert s.state.instruments[0].composition == "insured_credit_default_swap"
    with pytest.raises(ValueError):
        credit.insured_cds_specimen(2, Era.FAS161)


def test_participation_grounds_ir_host_and_cr_legs():
    s = credit.participation_specimen(3, Era.FAS161)
    assert s.state.proves_position(RiskClass.IR)
    assert s.state.proves_position(CR)
    linked = s.state.linked_instruments("swap_participation")
    assert len(linked) == 3
    assert {i.risk_class for i in linked} == {RiskClass.IR, CR}
    assert "swap participations" in s.text


def test_contingent_positive_classes_by_underlying():
    s = credit.contingent_specimen(5, Era.FAS161, negated=False)
    assert s.state.proves_position(CR)
    assert s.state.scenario["underlying_risk"] == "credit"


def test_contingent_negated_carries_no_position():
    s = credit.contingent_specimen(5, Era.FAS133, negated=True)
    assert not s.state.proves_position(CR)
    assert s.state.instruments == ()
    assert "without credit event triggers" in s.text
    with pytest.raises(ValueError):
        credit.contingent_specimen(5, Era.PRE2001, negated=True)


def test_related_party_conjunction_and_scope():
    s = credit.related_party_specimen(7, Era.PRE2001)
    for cls in (RiskClass.IR, RiskClass.FX, CR):
        assert s.state.proves_position(cls)
    assert s.state.scenario["related_party"] is True
    assert len(s.state.linked_instruments("related_party")) == 3
    assert "affiliated companies" in s.text


def test_trs_classed_by_underlying_both_directions():
    equity = credit.trs_specimen(9, Era.OFFSETTING_ASU, underlying="equity")
    assert equity.state.proves_position(RiskClass.EQ)
    assert not equity.state.proves_position(CR)
    assert equity.state.instruments[0].composition == "equity_total_return_swap"
    assert equity.state.scenario["classed_as"] == "EQ"

    credit_trs = credit.trs_specimen(9, Era.FAS133, underlying="credit")
    assert credit_trs.state.proves_position(CR)
    assert not credit_trs.state.proves_position(RiskClass.EQ)
    assert credit_trs.state.instruments[0].composition == "total_return_swap"

    abs_trs = credit.trs_specimen(9, Era.FAS133, underlying="abs")
    assert abs_trs.state.proves_position(CR)
    assert abs_trs.state.scenario["underlying"] == "abs"
    with pytest.raises(ValueError):
        credit.trs_specimen(9, Era.FAS133, underlying="rates")


def test_trs_inventory_keys_class_by_underlying():
    compositions = load_compositions()
    assert compositions["total_return_swap"].risk_class is CR
    assert compositions["equity_total_return_swap"].risk_class is RiskClass.EQ
    cr_pool = {c.key for c in compositions_for(compositions, CR, Era.FAS161)}
    eq_pool = {c.key for c in compositions_for(compositions, RiskClass.EQ, Era.FAS161)}
    assert "equity_total_return_swap" not in cr_pool
    assert "equity_total_return_swap" in eq_pool
    assert {"first_to_default_cds", "credit_index_cds"} <= cr_pool


def test_issued_cln_state():
    s = credit.cln_specimen(10, Era.PRE2001)
    inst = s.state.instruments[0]
    assert inst.side.value == "issued"
    assert s.state.scenario["issuer_side"] is True
    assert s.state.scenario["obligations_reduced"] is False
    assert "No obligations under these notes were reduced" in s.text


def test_name_specific_and_sensitivity():
    s = credit.name_specific_specimen(12, Era.PRE2001)
    assert "name-specific credit default swaps" in s.text
    assert s.state.proves_position(CR)
    pair = credit.sensitivity_specimen(12, Era.OFFSETTING_ASU)
    assert pair.state.scenario["widening_loses_on"] == "sold"
    assert pair.state.scenario["tightening_loses_on"] == "bought"
    assert pair.state.exposure_counts[CR] == 2


def test_standards_forms_are_era_bound_context():
    fsp = credit.standards_specimen(13, Era.FAS133, form="fsp133_1")
    assert fsp.state.instruments == ()
    assert not fsp.state.proves_position(CR)
    assert "FAS 133-1" in fsp.text
    with pytest.raises(ValueError):
        credit.standards_specimen(13, Era.FAS161, form="fsp133_1")
    asu = credit.standards_specimen(13, Era.FAS161, form="asu2010_11")
    assert "2010-11" in asu.text and not asu.state.proves_position(CR)
    with pytest.raises(ValueError):
        credit.standards_specimen(13, Era.FAS133, form="asu2010_11")


def test_credit_specimens_deterministic():
    builders = [
        lambda seed: credit.definition_specimen(seed, Era.FAS161, direction="sold"),
        lambda seed: credit.mechanics_specimen(seed, Era.OFFSETTING_ASU),
        lambda seed: credit.basket_specimen(seed, Era.FAS161),
        lambda seed: credit.protection_table_specimen(seed, Era.FAS161),
        lambda seed: credit.insured_cds_specimen(seed, Era.OFFSETTING_ASU),
        lambda seed: credit.participation_specimen(seed, Era.FAS161),
        lambda seed: credit.trs_specimen(seed, Era.FAS133, underlying="equity"),
        lambda seed: credit.cln_specimen(seed, Era.PRE2001),
    ]
    for build in builders:
        assert build(42).text == build(42).text
