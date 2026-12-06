"""Step-6e family-extension tests: E5 (non-use and termination
form differentiation), E7 (issuer/warrant completion), E9 (the
gen specimen family), and E10's FP additions (the boil form set,
the refer family, creditdq, overlay assets, the per-base senses,
and the crypto non-use forms).

Every claim is proved from the state record; text reads are
construction checks only.
"""

from __future__ import annotations

import pytest

from derivative_user.apps.generator2.contracts import (
    Era,
    InstrumentClassification,
    RiskClass,
)
from derivative_user.apps.generator2.falsepos import (
    BOIL_FAMILIES,
    creditdq_specimen,
    fp_specimen,
)
from derivative_user.apps.generator2.genuse import (
    CLASS_ANCHOR_TERMS,
    GEN_FORMS,
    gen_specimen,
)
from derivative_user.apps.generator2.issuer import (
    convertible_specimen,
    held_warrant_specimen,
    issued_warrant_specimen,
    prides_specimen,
)
from derivative_user.apps.generator2.nonuse import (
    NONUSE_FORMS,
    TERMINATION_FORMS,
    comparative_disappearance_pair,
    nonuse_specimen,
    termination_specimen,
)

ERA = Era.FAS161
CLASSES = tuple(RiskClass)


def assert_no_position(specimen):
    state = specimen.state
    assert not any(state.exposure_map.values())
    for cls in RiskClass:
        assert not state.proves_position(cls)


# -- E5: non-use forms -------------------------------------------------


@pytest.mark.parametrize("form", NONUSE_FORMS)
@pytest.mark.parametrize("cls", CLASSES)
def test_nonuse_forms_prove_their_truth(form, cls):
    if form == "NU-3" and cls is not RiskClass.CP:
        pytest.skip("NU-3 is the CP election form")
    specimen = nonuse_specimen(form, 7, ERA, cls)
    state = specimen.state
    assert state.instruments == ()
    assert_no_position(specimen)
    assert state.scenario["nonuse_form"] == form
    assert state.scenario["truth"]
    assert specimen.text.strip()


def test_nu1_is_the_express_form():
    specimen = nonuse_specimen("NU-1", 3, ERA, RiskClass.IR)
    assert specimen.state.scenario["truth"] == "express_nonuse"
    assert specimen.state.scenario["positions"] == {"IR": "nonuse"}


def test_nu2_carries_the_anchor_bound():
    # Pass 1's ambiguity A1/A2, carried in state: the form prices
    # at the anchor only, in-year use unstated — never an
    # INACTIVE proof on its own.
    specimen = nonuse_specimen("NU-2", 3, ERA, RiskClass.FX)
    scenario = specimen.state.scenario
    assert scenario["truth"] == "no_position_at_anchor"
    assert scenario["in_year_use"] == "unstated"
    assert scenario["positions"] == {}


def test_nu3_requires_cp_and_carries_the_election():
    with pytest.raises(ValueError, match="NPNS"):
        nonuse_specimen("NU-3", 3, ERA, RiskClass.IR)
    specimen = nonuse_specimen("NU-3", 3, ERA, RiskClass.CP)
    assert specimen.state.scenario["npns_election"] is True
    assert specimen.state.scenario["truth"] == "npns_non_usage"


def test_nu4_is_potential_only_with_specificity():
    specimen = nonuse_specimen("NU-4", 3, ERA, RiskClass.IR)
    scenario = specimen.state.scenario
    assert scenario["truth"] == "potential_only_no_position"
    assert scenario["programme_specificity"] is True


def test_nonuse_unknown_form_raises():
    with pytest.raises(ValueError, match="unknown non-use form"):
        nonuse_specimen("NU-9", 3, ERA, RiskClass.IR)


# -- E5: termination forms ----------------------------------------------


@pytest.mark.parametrize("form", TERMINATION_FORMS)
def test_termination_forms_carry_exited_state_and_anchor_component(form):
    cls = {"completion": RiskClass.EQ, "causation": RiskClass.IR}.get(
        form, RiskClass.FX
    )
    specimen = termination_specimen(form, 5, ERA, cls)
    state = specimen.state
    assert state.proves_position(cls)
    assert state.exposure_counts[cls] == 1
    assert state.instruments[0].position.value == "exited"
    scenario = state.scenario
    assert scenario["term_form"] == form
    # The verdict leg stands as its own component, apart from
    # the form leg (term-pass1's priced combination).
    assert scenario["none_at_anchor_attested"] is True
    assert scenario["event_leg"] == form


def test_completion_is_the_eq_form():
    with pytest.raises(ValueError, match="completion"):
        termination_specimen("completion", 5, ERA, RiskClass.IR)
    specimen = termination_specimen("completion", 5, ERA, RiskClass.EQ)
    assert "accelerated share repurchase" in specimen.text


def test_causation_is_the_ir_form():
    with pytest.raises(ValueError, match="causation"):
        termination_specimen("causation", 5, ERA, RiskClass.FX)
    specimen = termination_specimen("causation", 5, ERA, RiskClass.IR)
    assert "paid down" in specimen.text and "cancelled" in specimen.text


def test_comparative_disappearance_pair_links_its_states():
    prior, current = comparative_disappearance_pair(9, ERA, RiskClass.IR)
    assert prior.state.proves_position(RiskClass.IR)
    assert prior.state.instruments[0].position.value == "held"
    assert not current.state.proves_position(RiskClass.IR)
    assert current.state.instruments == ()
    pair_id = prior.state.scenario["pair_id"]
    assert pair_id == current.state.scenario["pair_id"]
    assert prior.state.scenario["pair_role"] == "prior"
    assert current.state.scenario["pair_role"] == "current"
    assert current.state.scenario["truth"] == "exited_by_disappearance"
    assert current.state.scenario["none_at_anchor_attested"] is True


# -- E7: issuer / warrant forms ------------------------------------------


def test_issued_warrant_equity_classified_is_issuer_truth():
    specimen = issued_warrant_specimen(3, ERA, InstrumentClassification.EQUITY)
    state = specimen.state
    assert state.proves_issuer(RiskClass.EQ)
    assert not state.proves_position(RiskClass.EQ)
    assert_no_position(specimen)
    assert state.scenario["truth"] == "issuer_instrument"


def test_issued_warrant_liability_classified_is_eq_position():
    # R-B2's priced exception: a freestanding own-share
    # instrument liability-classified as a derivative is a
    # position, not an issuer instrument.
    specimen = issued_warrant_specimen(3, ERA, InstrumentClassification.DERIVATIVE)
    state = specimen.state
    assert state.proves_position(RiskClass.EQ)
    assert not state.proves_issuer(RiskClass.EQ)
    assert state.scenario["truth"] == "eq_position_liability_classified"


def test_issued_warrant_rejects_unpriced_classification():
    with pytest.raises(ValueError, match="R-B2"):
        issued_warrant_specimen(3, ERA, InstrumentClassification.LIABILITY)


def test_convertible_with_equity_component_is_issuer_truth():
    specimen = convertible_specimen(4, ERA)
    state = specimen.state
    assert state.proves_issuer(RiskClass.EQ)
    assert not state.proves_position(RiskClass.EQ)
    assert "convertible" in specimen.text


def test_prides_is_the_issuer_hard_form():
    specimen = prides_specimen(4, ERA)
    state = specimen.state
    assert state.proves_issuer(RiskClass.EQ)
    assert not state.proves_position(RiskClass.EQ)
    assert state.scenario["form"] == "prides_unit"
    assert state.scenario["express_not_a_derivative_statement"] is True
    assert "forward purchase contract" in specimen.text
    assert "not derivative" in specimen.text


def test_held_warrant_pair_identical_state_differing_prose():
    recorded = held_warrant_specimen(6, ERA, recorded=True)
    unrecorded = held_warrant_specimen(6, ERA, recorded=False)
    # The trap's proof (M30): one instrument state, two proses.
    assert recorded.state.instruments == unrecorded.state.instruments
    assert recorded.state.exposure_counts == unrecorded.state.exposure_counts
    assert recorded.text != unrecorded.text
    for specimen in (recorded, unrecorded):
        assert specimen.state.proves_position(RiskClass.EQ)
        assert not specimen.state.proves_issuer(RiskClass.EQ)
        assert specimen.state.scenario["truth"] == "eq_position_held"


# -- E9: the gen family ---------------------------------------------------


@pytest.mark.parametrize("form", GEN_FORMS)
def test_gen_forms_prove_gen_truth_and_no_class_position(form):
    specimen = gen_specimen(form, 7, Era.PRE2001)
    state = specimen.state
    assert state.instruments == ()
    assert_no_position(specimen)
    assert state.gen_use is not None
    assert state.scenario["gen_form"] == form
    assert state.scenario["generic_term"] in specimen.text
    if form in ("gen_held", "gen_dedesignated"):
        assert state.proves_gen_use()
    else:
        assert not state.proves_gen_use()
    if form == "gen_dedesignated":
        assert state.scenario["dedesignated"] is True


@pytest.mark.parametrize("form", GEN_FORMS)
@pytest.mark.parametrize("seed", range(6))
def test_gen_prose_carries_no_class_anchor(form, seed):
    # Max-munch / R-B12 construction check: the generic statement
    # resolves to no class because no class anchor stands in it.
    specimen = gen_specimen(form, seed, Era.FAS133)
    lowered = specimen.text.lower()
    for anchor in CLASS_ANCHOR_TERMS:
        assert anchor not in lowered


def test_gen_unknown_form_raises():
    with pytest.raises(ValueError, match="unknown gen form"):
        gen_specimen("gen_nope", 1, ERA)


# -- E10: boil set + FP additions ------------------------------------------


@pytest.mark.parametrize("family", BOIL_FAMILIES)
def test_every_boil_form_proves_non_position(family):
    specimen = fp_specimen(family, 7, ERA)
    state = specimen.state
    assert state.instruments == ()
    assert_no_position(specimen)
    assert state.scenario["fp_family"] == family
    assert "boil" in state.scenario["cleaner_target"]
    assert specimen.text.strip()


@pytest.mark.parametrize(
    "family",
    [
        "fp_refer_definition",
        "fp_refer_exhibit",
        "fp_overlay_assets",
        "fp_sense_cap",
        "fp_sense_floor",
        "fp_sense_option",
        "fp_sense_call_put",
        "fp_sense_forward",
        "fp_sense_futures",
        "fp_sense_hedge",
        "fp_sense_lock",
        "fp_sense_swap",
        "fp_crypto_spot",
        "fp_crypto_mention",
    ],
)
def test_step6e_fp_additions_prove_non_position(family):
    specimen = fp_specimen(family, 7, ERA)
    assert specimen.state.instruments == ()
    assert_no_position(specimen)
    assert specimen.state.scenario["fp_family"] == family
    assert specimen.text.strip()


def test_refer_definition_is_shall_mean_boilerplate():
    specimen = fp_specimen("fp_refer_definition", 3, ERA)
    assert "shall mean" in specimen.text or "means a" in specimen.text


def test_creditdq_context_proves_no_cr_position_over_host_book():
    specimen = creditdq_specimen(5, ERA, RiskClass.IR)
    state = specimen.state
    assert not state.proves_position(RiskClass.CR)
    assert state.scenario["host_class"] == "IR"
    assert state.scenario["grounds_no_cr_position"] is True
    assert state.scenario["creditdq_form"] == "context"


def test_creditdq_trap_proves_the_same_truth():
    specimen = creditdq_specimen(5, ERA, RiskClass.IR, trap=True)
    state = specimen.state
    assert not state.proves_position(RiskClass.CR)
    assert state.instruments == ()
    assert state.scenario["creditdq_form"] == "trap"
    assert state.scenario["grounds_no_cr_position"] is True


def test_crypto_spot_holding_grounds_nothing():
    specimen = fp_specimen("fp_crypto_spot", 3, Era.OFFSETTING_ASU)
    assert_no_position(specimen)
    assert "not a derivative" in specimen.text or "no contracts" in specimen.text
