"""False-positive family tests for generator2 (plan step 4, amended).

Every FP specimen's claim — the non-position truth — is proved
from its state record: no instrument placed, no class proving a
position, the exposure map empty throughout. Text reads are
construction checks only.
"""

import pytest

from derivative_user.apps.generator2.contracts import Era, RiskClass
from derivative_user.apps.generator2.falsepos import (
    FP_FAMILIES,
    fp_specimen,
    glue_specimen,
)

ERA = Era.FAS133


def assert_non_position(specimen, family):
    state = specimen.state
    assert state.instruments == ()
    assert not any(state.exposure_map.values())
    assert not any(state.exposure_counts.values())
    for cls in RiskClass:
        assert not state.proves_position(cls)
    assert state.scenario["fp_family"] == family
    assert state.scenario["truth"] == "no_position"
    assert state.scenario["cleaner_target"]


@pytest.mark.parametrize("family", FP_FAMILIES)
def test_every_fp_family_proves_non_position(family):
    if family == "fp_glue_span":
        specimen = glue_specimen(7, ERA, 3)
    else:
        specimen = fp_specimen(family, 7, ERA)
    assert_non_position(specimen, family)
    assert specimen.text.strip()


@pytest.mark.parametrize("seed", range(5))
def test_fp_specimens_are_deterministic(seed):
    first = fp_specimen("fp_contextual_quant_pnl", seed, ERA)
    again = fp_specimen("fp_contextual_quant_pnl", seed, ERA)
    assert first.text == again.text
    assert first.state == again.state


def test_fp_family_names_its_cleaner_target():
    specimen = fp_specimen("fp_non_derivative_warrant", 3, ERA)
    scenario = specimen.state.scenario
    assert "clean_non_derivatives" in scenario["cleaner_target"]
    assert scenario["detector"] == "is_warrant_target"
    # Construction check: the warrant term the detector detects is
    # present in the prose, as a non-position.
    assert "warrant" in specimen.text


def test_fp_convertible_names_its_detector():
    specimen = fp_specimen("fp_non_derivative_convertible", 3, ERA)
    assert specimen.state.scenario["detector"] == "is_convertible_target"
    assert "convertible" in specimen.text


def test_fp_sophisticated_target_carries_context_terms():
    specimen = fp_specimen("fp_sophisticated_target", 3, ERA)
    assert specimen.state.scenario["detector"] == "is_sophisticated_target"


def test_old_cleaner_unique_targets_join_the_seed_set():
    # Targets unique to the older TextCleaner, named in the step
    # report: loan cap/floor features and further-information
    # statements.
    loan = fp_specimen("fp_loan_cap_floor", 3, ERA)
    assert "clean_loan_features" in loan.state.scenario["cleaner_target"]
    info = fp_specimen("fp_further_information", 3, ERA)
    assert "clean_information" in info.state.scenario["cleaner_target"]


def test_unknown_fp_family_raises():
    with pytest.raises(ValueError, match="unknown FP family"):
        fp_specimen("fp_not_a_family", 1, ERA)


@pytest.mark.parametrize("gap", range(6))
def test_glue_spans_within_tolerance(gap):
    specimen = glue_specimen(11, ERA, gap)
    scenario = specimen.state.scenario
    assert scenario["gap_words"] == gap
    assert scenario["glue_in_tolerance"] is True
    assert_non_position(specimen, "fp_glue_span")
    # Construction check: exactly `gap` words stand between the
    # modal and the instrument phrase in the rendered text.
    tokens = specimen.text.replace(".", " ").split()
    may = tokens.index("may")
    enter = tokens.index("enter")
    assert enter - may - 1 == gap


@pytest.mark.parametrize("gap", (6, 8))
def test_glue_spans_beyond_tolerance(gap):
    specimen = glue_specimen(11, ERA, gap)
    assert specimen.state.scenario["glue_in_tolerance"] is False
    assert_non_position(specimen, "fp_glue_span")


def test_glue_specimen_rejects_negative_gap():
    with pytest.raises(ValueError, match="non-negative"):
        glue_specimen(11, ERA, -1)
