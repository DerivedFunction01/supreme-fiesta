"""Step-6m EQ construction tests: the mined EQ templates
(census/mined-templates-eq.md, T1–T20) built as constructions.

Every claim is proved from the state record; text reads are
construction checks only. T16 and T20 (the indexed-to-own-stock
failure forms) are non-user forms owned by lane 6j's falsepos
build and are not realized here.
"""

from __future__ import annotations

import pytest

from derivative_user.apps.generator2.contracts import (
    Era,
    FuturesStance,
    InstrumentClassification,
    PositionKind,
    RiskClass,
    is_issuer_instrument,
    is_position_instrument,
)
from derivative_user.apps.generator2.eqforms import (
    EQ_INDEX_TRS_KEY,
    held_warrant_fv_specimen,
    index_futures_specimen,
    index_trs_specimen,
    no_cost_collar_specimen,
    prepaid_forward_collar_specimen,
    zero_premium_collar_specimen,
)
from derivative_user.apps.generator2.eqprograms import (
    asr_specimen,
    bcf_specimen,
    codes_embedded_specimen,
    convertible_overlay_specimen,
    forward_sale_specimen,
    own_share_swap_roll_specimen,
    prepaid_repurchase_forward_specimen,
    prides_eps_specimen,
)
from derivative_user.apps.generator2.inventory import (
    load_compositions,
    load_exposure_compositions,
)
from derivative_user.apps.generator2.issuer import (
    held_warrant_specimen,
    preferred_unit_warrant_specimen,
    prides_settlement_specimen,
    sold_put_specimen,
)

EQ = RiskClass.EQ


def assert_no_position(specimen):
    state = specimen.state
    assert not any(state.exposure_map.values())
    for cls in RiskClass:
        assert not state.proves_position(cls)


def assert_eq_position(specimen):
    state = specimen.state
    assert state.proves_position(EQ)
    assert state.exposure_map[EQ]
    assert state.exposure_counts[EQ] >= 1
    for cls in RiskClass:
        if cls is not EQ:
            assert not state.proves_position(cls)


def assert_issuer_only(specimen):
    state = specimen.state
    assert state.proves_issuer(EQ)
    assert_no_position(specimen)
    assert all(is_issuer_instrument(i) for i in state.instruments)


# -- inventory carries -------------------------------------------------


def test_new_eq_compositions_load_under_eq():
    compositions = load_compositions()
    for key in (
        "equity_collar",
        "covered_call",
        "prepaid_forward",
        "equity_index_futures",
    ):
        assert compositions[key].risk_class is EQ


def test_new_eq_exposures_load():
    exposures = load_exposure_compositions()
    for key in (
        "eq_investee_shares",
        "eq_annuity_guarantees",
        "eq_variable_contract_liabilities",
    ):
        assert exposures[key].risk_class is EQ


# -- issuer-side families (issuer.py) ----------------------------------


def test_sold_puts_prove_issuer_truth():
    specimen = sold_put_specimen(11, Era.PRE2001)
    assert_issuer_only(specimen)
    (inst,) = specimen.state.instruments
    assert inst.position is PositionKind.EXITED
    assert inst.own_share
    assert specimen.state.scenario["outcome"] == "expired_unexercised"
    assert "expired without being exercised" in specimen.text


def test_sold_puts_refuse_later_eras():
    for era in (Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU):
        with pytest.raises(ValueError):
            sold_put_specimen(11, era)


def test_preferred_unit_warrants_prove_issuer_truth():
    specimen = preferred_unit_warrant_specimen(12, Era.PRE2001)
    assert_issuer_only(specimen)
    assert "Convertible Preferred Stock" in specimen.text
    with pytest.raises(ValueError):
        preferred_unit_warrant_specimen(12, Era.FAS133)


def test_prides_settlement_is_the_exited_issuer_leg():
    specimen = prides_settlement_specimen(13, Era.FAS133)
    assert_issuer_only(specimen)
    (inst,) = specimen.state.instruments
    assert inst.composition == "forward_purchase_contract"
    assert inst.position is PositionKind.EXITED
    assert "settlement of purchase contracts" in specimen.text
    with pytest.raises(ValueError):
        prides_settlement_specimen(13, Era.PRE2001)


# -- held-side constructions (eqforms.py) ------------------------------


def test_prepaid_forward_collar_links_two_positions():
    specimen = prepaid_forward_collar_specimen(21, Era.PRE2001)
    assert_eq_position(specimen)
    state = specimen.state
    assert state.exposure_counts[EQ] == 2
    linked = state.linked_instruments("prepaid_forward_collar")
    assert {i.composition for i in linked} == {"prepaid_forward", "equity_collar"}
    assert "equity collar component of the prepaid" in specimen.text
    with pytest.raises(ValueError):
        prepaid_forward_collar_specimen(21, Era.FAS133)


def test_no_cost_collar_menu_names_ir_without_placing_it():
    specimen = no_cost_collar_specimen(22, Era.FAS133)
    state = specimen.state
    assert state.proves_position(EQ)
    (inst,) = state.instruments
    assert inst.position is PositionKind.DESIGNATED and inst.designated
    assert not state.proves_position(RiskClass.IR)
    assert state.scenario["menu_mentions"] == ["IR"]
    assert "no-cost equity collar" in specimen.text
    with pytest.raises(ValueError):
        no_cost_collar_specimen(22, Era.FAS161)


def test_index_futures_carry_the_party_stance():
    specimen = index_futures_specimen(23, Era.FAS133)
    assert_eq_position(specimen)
    (inst,) = specimen.state.instruments
    assert inst.composition == "equity_index_futures"
    assert inst.stance is FuturesStance.LONG
    assert "Separate Accounts carry positions" in specimen.text
    with pytest.raises(ValueError):
        index_futures_specimen(23, Era.PRE2001)


def test_zero_premium_collar_program_links_its_legs():
    for era in (Era.FAS133, Era.FAS161):
        specimen = zero_premium_collar_specimen(24, era)
        assert_eq_position(specimen)
        linked = specimen.state.linked_instruments("investee_collar_program")
        assert {i.composition for i in linked} == {"equity_collar", "covered_call"}
        assert "Zero-Premium Equity Collar" in specimen.text
        assert "covered call options" in specimen.text
    with pytest.raises(ValueError):
        zero_premium_collar_specimen(24, Era.PRE2001)


def test_held_warrant_fv_is_the_model_named_form():
    specimen = held_warrant_fv_specimen(25, Era.FAS133)
    assert_eq_position(specimen)
    assert "Black-Scholes" in specimen.text
    # Distinct construction from the issuer module's trap pair,
    # same position truth.
    pair = held_warrant_specimen(25, Era.FAS133, recorded=True)
    assert pair.state.proves_position(EQ)
    assert specimen.text != pair.text
    with pytest.raises(ValueError):
        held_warrant_fv_specimen(25, Era.FAS161)


def test_index_trs_is_keyed_eq_by_its_underlying():
    specimen = index_trs_specimen(26, Era.FAS161)
    assert_eq_position(specimen)
    state = specimen.state
    assert state.exposure_counts[EQ] == 2
    trs = next(i for i in state.instruments if i.composition == EQ_INDEX_TRS_KEY)
    assert trs.risk_class is EQ
    assert state.scenario["trs_underlying"] == "equity_index"
    futures = next(
        i for i in state.instruments if i.composition == "equity_index_futures"
    )
    assert futures.stance is FuturesStance.LONG
    assert "total return swaps on various public market" in specimen.text
    with pytest.raises(ValueError):
        index_trs_specimen(26, Era.FAS133)


# -- own-share programs and structured units (eqprograms.py) -----------


def test_prides_eps_table_proves_issuer_truth():
    specimen = prides_eps_specimen(31, Era.PRE2001)
    assert_issuer_only(specimen)
    equivalents = specimen.state.scenario["equivalents"]
    assert set(equivalents) == {
        "Options",
        "Warrants",
        "Convertible debt",
        "FELINE PRIDES",
        "Upper DECS",
    }
    assert "FELINE PRIDES" in specimen.text
    with pytest.raises(ValueError):
        prides_eps_specimen(31, Era.FAS133)


def test_asr_plain_and_collared_split_by_era():
    plain = asr_specimen(32, Era.FAS133)
    assert_eq_position(plain)
    (inst,) = plain.state.instruments
    assert inst.own_share
    assert inst.classification is InstrumentClassification.EQUITY
    assert is_position_instrument(inst) and not is_issuer_instrument(inst)
    collared = asr_specimen(33, Era.FAS161, collared=True)
    assert_eq_position(collared)
    assert "collared" in collared.text
    with pytest.raises(ValueError):
        asr_specimen(32, Era.PRE2001)
    with pytest.raises(ValueError):
        asr_specimen(33, Era.FAS133, collared=True)
    with pytest.raises(ValueError):
        asr_specimen(33, Era.FAS161)


def test_own_share_swap_roll_carries_both_rows():
    specimen = own_share_swap_roll_specimen(34, Era.FAS133)
    assert_eq_position(specimen)
    state = specimen.state
    rows = state.linked_instruments("own_share_swap_roll")
    assert len(rows) == 2
    assert {r.position for r in rows} == {PositionKind.EXITED, PositionKind.HELD}
    assert all(r.own_share for r in rows)
    assert state.exposure_counts[EQ] == 2
    with pytest.raises(ValueError):
        own_share_swap_roll_specimen(34, Era.FAS161)


def test_codes_bifurcation_decides_the_truth():
    bifurcated = codes_embedded_specimen(35, Era.FAS133, bifurcated=True)
    assert_eq_position(bifurcated)
    (inst,) = bifurcated.state.instruments
    assert inst.embedded and inst.bifurcated
    unbifurcated = codes_embedded_specimen(35, Era.FAS133, bifurcated=False)
    assert_no_position(unbifurcated)
    (inst,) = unbifurcated.state.instruments
    assert inst.position is PositionKind.MENTION_ONLY
    with pytest.raises(ValueError):
        codes_embedded_specimen(35, Era.FAS161, bifurcated=True)


def test_convertible_overlay_proves_both_leg_truths():
    specimen = convertible_overlay_specimen(36, Era.FAS161)
    state = specimen.state
    assert state.proves_position(EQ)
    assert state.proves_issuer(EQ)
    legs = state.linked_instruments("convertible_overlay")
    assert len(legs) == 2
    call = next(i for i in legs if i.composition == "equity_option")
    warrant = next(i for i in legs if i.composition == "warrant")
    assert is_position_instrument(call) and not is_issuer_instrument(call)
    assert is_issuer_instrument(warrant)
    assert state.exposure_counts[EQ] == 1
    with pytest.raises(ValueError):
        convertible_overlay_specimen(36, Era.FAS133)


def test_bcf_is_a_bifurcated_position():
    specimen = bcf_specimen(37, Era.FAS161)
    assert_eq_position(specimen)
    (inst,) = specimen.state.instruments
    assert inst.embedded and inst.bifurcated
    assert inst.classification is InstrumentClassification.DERIVATIVE
    assert "beneficial conversion feature" in specimen.text
    with pytest.raises(ValueError):
        bcf_specimen(37, Era.FAS133)


def test_forward_sale_agreement_is_an_entered_position():
    specimen = forward_sale_specimen(38, Era.OFFSETTING_ASU)
    assert_eq_position(specimen)
    (inst,) = specimen.state.instruments
    assert inst.own_share
    assert inst.classification is InstrumentClassification.EQUITY
    assert "will issue and deliver shares only upon" in specimen.text
    with pytest.raises(ValueError):
        forward_sale_specimen(38, Era.FAS161)


def test_prepaid_repurchase_forward_classification_form():
    specimen = prepaid_repurchase_forward_specimen(39, Era.OFFSETTING_ASU)
    assert_eq_position(specimen)
    (inst,) = specimen.state.instruments
    assert inst.composition == "prepaid_forward"
    assert "component of stockholders' equity" in specimen.text
    with pytest.raises(ValueError):
        prepaid_repurchase_forward_specimen(39, Era.FAS161)


# -- determinism --------------------------------------------------------


@pytest.mark.parametrize(
    "build",
    [
        lambda: sold_put_specimen(41, Era.PRE2001),
        lambda: prepaid_forward_collar_specimen(42, Era.PRE2001),
        lambda: zero_premium_collar_specimen(43, Era.FAS161),
        lambda: index_trs_specimen(44, Era.FAS161),
        lambda: asr_specimen(45, Era.FAS161, collared=True),
        lambda: convertible_overlay_specimen(46, Era.FAS161),
        lambda: forward_sale_specimen(47, Era.OFFSETTING_ASU),
    ],
)
def test_constructions_are_deterministic(build):
    first = build()
    second = build()
    assert first.text == second.text
    assert first.state.instruments == second.state.instruments
