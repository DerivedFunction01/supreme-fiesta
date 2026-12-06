"""Non-user false-positive control tests for generator2 (step 6j).

The office under test: a loose EFTS phrase query — a bare class
phrase with no conjunction discipline — hits these specimens'
prose, and every such hit is provably a false positive from the
specimen's state record. The phrase-presence check below IS the
loose query, by design; it is the one prose read in the module.
Every other assertion reads state only.
"""

import pytest

from derivative_user.apps.generator2.contracts import Era, RiskClass
from derivative_user.apps.generator2.falsepos import BOIL_FAMILIES, FP_FAMILIES
from derivative_user.apps.generator2.nonuser import (
    NONUSER_FAMILIES,
    family_record,
    nonuser_specimen,
)

ALL_ERAS = tuple(Era)


def _attested(record):
    return tuple(Era(value) for value in record["eras"])


def assert_non_position(specimen, record):
    state = specimen.state
    assert state.instruments == ()
    assert not any(state.exposure_map.values())
    assert not any(state.exposure_counts.values())
    for cls in RiskClass:
        assert not state.proves_position(cls)
    scenario = state.scenario
    assert scenario["fp_family"] == record["family"]
    assert scenario["truth"] == "no_position"
    assert scenario["nonuser_form"] is True
    assert scenario["target_class"] == record["target_class"]
    assert scenario["naive_query_terms"] == record["naive_query_terms"]
    assert scenario["mined_source"] == record["source"]


def test_registry_is_complete_and_disjoint():
    assert len(NONUSER_FAMILIES) == len(set(NONUSER_FAMILIES))
    assert not set(NONUSER_FAMILIES) & set(FP_FAMILIES)
    assert not set(NONUSER_FAMILIES) & set(BOIL_FAMILIES)
    era_values = {era.value for era in Era}
    for family in NONUSER_FAMILIES:
        record = family_record(family)
        assert record["naive_query_terms"]
        assert record["templates"]
        assert record["source"]
        assert set(record["eras"]) <= era_values
        assert record["eras"]
        # A class value, or "ALL" for the cross-class guard
        # shapes of the tagger's exclusion batteries.
        if record["target_class"] != "ALL":
            RiskClass(record["target_class"])


def test_class_depth_meets_the_brief():
    counts = {cls.value: 0 for cls in RiskClass}
    for family in NONUSER_FAMILIES:
        target = family_record(family)["target_class"]
        if target in counts:
            counts[target] += 1
    # CP and EQ are the named classes: at least eight new
    # non-user families each, beyond the falsepos inventory.
    assert counts["CP"] >= 8
    assert counts["EQ"] >= 8


@pytest.mark.parametrize("family", NONUSER_FAMILIES)
def test_loose_query_hits_and_state_proves_false_positive(family):
    record = family_record(family)
    for era in _attested(record):
        for seed in range(12):
            specimen = nonuser_specimen(family, seed, era)
            assert specimen.text.strip()
            lowered = specimen.text.lower()
            assert any(
                term.lower() in lowered for term in record["naive_query_terms"]
            ), (family, era, seed, specimen.text)
            assert_non_position(specimen, record)


@pytest.mark.parametrize("family", NONUSER_FAMILIES)
def test_every_naive_term_is_reachable(family):
    record = family_record(family)
    seen = {term: False for term in record["naive_query_terms"]}
    for era in _attested(record):
        for seed in range(60):
            lowered = nonuser_specimen(family, seed, era).text.lower()
            for term in seen:
                if term.lower() in lowered:
                    seen[term] = True
    assert all(seen.values()), (family, seen)


@pytest.mark.parametrize("family", NONUSER_FAMILIES)
def test_era_availability_is_enforced(family):
    record = family_record(family)
    attested = set(_attested(record))
    for era in ALL_ERAS:
        if era not in attested:
            with pytest.raises(ValueError, match="not attested"):
                nonuser_specimen(family, 1, era)


def test_post_2009_form_does_not_generate_in_pre2001():
    # The brief's named case: the CECL-sense "credit event" is an
    # offsetting-era form and refuses the pre-2001 register.
    with pytest.raises(ValueError, match="not attested"):
        nonuser_specimen("nu_cr_credit_event_cecl", 1, Era.PRE2001)
    specimen = nonuser_specimen("nu_cr_credit_event_cecl", 1, Era.OFFSETTING_ASU)
    assert "credit event" in specimen.text.lower()


@pytest.mark.parametrize("family", NONUSER_FAMILIES)
def test_nonuser_specimens_are_deterministic(family):
    record = family_record(family)
    era = _attested(record)[0]
    first = nonuser_specimen(family, 7, era)
    again = nonuser_specimen(family, 7, era)
    assert first.text == again.text
    assert first.state == again.state


def test_unknown_nonuser_family_raises():
    with pytest.raises(ValueError, match="unknown non-user family"):
        nonuser_specimen("nu_not_a_family", 1, Era.FAS133)
