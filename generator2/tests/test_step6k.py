"""Step-6k tests: the standards-update family.

Per-era generation, era gating by construction (no ASU before
the 2009 numbering, no SFAS under the offsetting register),
date-consistency refusals (no update issued after the specimen's
fiscal year, no stance the dates forbid), the stance forms, the
no-grounding proof, and determinism.
"""

from __future__ import annotations

import pytest

from generator2.contracts import Era, RiskClass
from generator2.standards import (
    ADOPTED_EFFECT,
    ADOPTED_NO_EFFECT,
    EARLY_ADOPTED,
    EVALUATING,
    NOT_YET_ADOPTED,
    load_pronouncements,
    pronouncements_for,
    standards_update_specimen,
    valid_stances,
)

_ERA_YEARS = {
    Era.PRE2001: (1996, 2000),
    Era.FAS133: (2001, 2008),
    Era.FAS161: (2009, 2012),
    Era.OFFSETTING_ASU: (2013, 2024),
}


def test_catalog_carries_at_least_three_forms_per_era():
    catalog = load_pronouncements()
    # Pronouncement types per era register: the pre-codification
    # registers span several issuance forms; the offsetting
    # register's update prose is ASU-only by construction.
    expected_forms = {
        Era.PRE2001: {"sfas", "eitf", "sab"},
        Era.FAS133: {"sfas", "fsp", "eitf", "sab", "dig"},
        Era.FAS161: {"sfas", "fsp", "asu"},
        Era.OFFSETTING_ASU: {"asu"},
    }
    for era in Era:
        low, high = _ERA_YEARS[era]
        forms = {
            entry.form
            for year in range(low, high + 1)
            for entry in pronouncements_for(era, year)
        }
        assert expected_forms[era] <= forms, (era, forms)
        ids = {
            entry.id
            for year in range(low, high + 1)
            for entry in pronouncements_for(era, year)
        }
        assert len(ids) >= 8, (era, ids)
    assert len(catalog) >= 40


def test_every_era_year_has_a_pool():
    for era in Era:
        low, high = _ERA_YEARS[era]
        for year in range(low, high + 1):
            assert pronouncements_for(era, year), (era, year)


def test_asu_records_never_serve_pre_codification_registers():
    for era in (Era.PRE2001, Era.FAS133):
        low, high = _ERA_YEARS[era]
        for year in range(low, high + 1):
            assert all(
                entry.form != "asu" for entry in pronouncements_for(era, year)
            )


def test_sfas_records_never_serve_the_offsetting_register():
    low, high = _ERA_YEARS[Era.OFFSETTING_ASU]
    for year in range(low, high + 1):
        assert all(
            entry.form != "sfas"
            for entry in pronouncements_for(Era.OFFSETTING_ASU, year)
        )


@pytest.mark.parametrize("era", list(Era))
def test_per_era_generation_proves_its_state(era):
    for seed in range(12):
        specimen = standards_update_specimen(seed, era)
        state = specimen.state
        scenario = state.scenario
        assert scenario["family"] == "standards_update"
        record = scenario["pronouncement"]
        year = scenario["fiscal_year"]
        low, high = _ERA_YEARS[era]
        assert low <= year <= high
        # Date consistency: issued no later than the fiscal year,
        # and the stance is one the dates permit.
        assert record["issued_year"] <= year
        entry = next(
            item for item in load_pronouncements() if item.id == record["id"]
        )
        assert era in entry.eras
        assert scenario["stance"] in valid_stances(entry, year)
        # The citation and title the state names are in the prose.
        assert record["citation"].split(" ", 1)[0] in specimen.text
        assert record["title"].split(":")[0].split(",")[0] in specimen.text


@pytest.mark.parametrize("era", list(Era))
def test_no_grounding_in_any_era(era):
    for seed in range(8):
        specimen = standards_update_specimen(seed, era)
        state = specimen.state
        assert state.instruments == ()
        assert state.scenario["grounds_no_class"] is True
        for cls in RiskClass:
            assert state.proves_position(cls) is False
            assert state.exposure_map[cls] is False
            assert state.exposure_counts[cls] == 0


def test_derivative_subject_still_grounds_nothing():
    # ASU 2010-11 is an embedded-credit-derivatives scope update:
    # its prose names derivatives and grounds no class.
    specimen = standards_update_specimen(
        7, Era.FAS161, fiscal_year=2010, pronouncement="asu2010-11"
    )
    record = specimen.state.scenario["pronouncement"]
    assert record["derivative_subject"] is True
    assert specimen.state.scenario["grounds_no_class"] is True
    assert all(
        not specimen.state.proves_position(cls) for cls in RiskClass
    )
    # FSP FAS 133-1 likewise, under the fas133 register.
    specimen = standards_update_specimen(
        7, Era.FAS133, fiscal_year=2008, pronouncement="fsp133-1"
    )
    assert specimen.state.scenario["pronouncement"]["derivative_subject"]
    assert all(
        not specimen.state.proves_position(cls) for cls in RiskClass
    )


def test_issued_after_fiscal_year_is_refused():
    # SFAS 138 was issued in June 2000; a fiscal 1999 specimen
    # cannot cite it.
    with pytest.raises(ValueError, match="cannot serve a fiscal 1999"):
        standards_update_specimen(
            3, Era.PRE2001, fiscal_year=1999, pronouncement="sfas138"
        )
    # ASU 2023-09 was issued in December 2023; fiscal 2020 refuses.
    with pytest.raises(ValueError, match="cannot serve a fiscal 2020"):
        standards_update_specimen(
            3,
            Era.OFFSETTING_ASU,
            fiscal_year=2020,
            pronouncement="asu2023-09",
        )


def test_era_gate_refusals():
    # An ASU named into a fas133 specimen is refused by the gate.
    with pytest.raises(ValueError, match="serves no fas133"):
        standards_update_specimen(
            3, Era.FAS133, fiscal_year=2011, pronouncement="asu2011-11"
        )
    # An SFAS named into an offsetting specimen is refused.
    with pytest.raises(ValueError, match="serves no offsetting_asu"):
        standards_update_specimen(
            3,
            Era.OFFSETTING_ASU,
            fiscal_year=2013,
            pronouncement="sfas161",
        )
    with pytest.raises(ValueError, match="unknown pronouncement"):
        standards_update_specimen(3, Era.FAS133, pronouncement="asu1999-99")


def test_stance_refusals_follow_the_dates():
    # Before the required year, an adopted stance is refused.
    with pytest.raises(ValueError, match="not open"):
        standards_update_specimen(
            3,
            Era.FAS161,
            fiscal_year=2010,
            pronouncement="asu2010-11",
            stance=ADOPTED_NO_EFFECT,
        )
    # From the required year on, an open stance is refused.
    with pytest.raises(ValueError, match="not open"):
        standards_update_specimen(
            3,
            Era.FAS161,
            fiscal_year=2011,
            pronouncement="asu2010-11",
            stance=EVALUATING,
        )
    # Early adoption where the pronouncement forbids it (SFAS 137
    # is a deferral; no early adoption) is refused.
    with pytest.raises(ValueError, match="not open"):
        standards_update_specimen(
            3,
            Era.PRE2001,
            fiscal_year=1999,
            pronouncement="sfas137",
            stance=EARLY_ADOPTED,
        )


def test_adopted_effect_requires_a_cumulative_effect_transition():
    # ASU 2011-12 is a deferral: its adoption states no
    # cumulative-effect adjustment, in any year.
    with pytest.raises(ValueError, match="not open"):
        standards_update_specimen(
            3,
            Era.FAS161,
            fiscal_year=2012,
            pronouncement="asu2011-12",
            stance=ADOPTED_EFFECT,
        )
    # ASU 2014-09's modified-retrospective transition is one.
    specimen = standards_update_specimen(
        3,
        Era.OFFSETTING_ASU,
        fiscal_year=2018,
        pronouncement="asu2014-09",
        stance=ADOPTED_EFFECT,
    )
    assert specimen.state.scenario["stance"] == ADOPTED_EFFECT
    assert "cumulative-effect adjustment" in specimen.text


def test_each_stance_form_renders():
    cases = [
        (Era.FAS161, 2011, "asu2010-11", ADOPTED_NO_EFFECT),
        (Era.FAS133, 2008, "sfas157", ADOPTED_EFFECT),
        (Era.FAS161, 2011, "asu2011-08", EARLY_ADOPTED),
        (Era.PRE2001, 1999, "sfas133", NOT_YET_ADOPTED),
        (Era.PRE2001, 1998, "sfas133", EVALUATING),
        (Era.OFFSETTING_ASU, 2016, "asu2014-09", EVALUATING),
        (Era.OFFSETTING_ASU, 2015, "asu2014-09", NOT_YET_ADOPTED),
    ]
    for era, year, pid, stance in cases:
        specimen = standards_update_specimen(
            11, era, fiscal_year=year, pronouncement=pid, stance=stance
        )
        assert specimen.state.scenario["stance"] == stance
        assert specimen.state.scenario["fiscal_year"] == year


def test_pre2001_forms_span_sfas_eitf_sab_and_dig():
    forms = set()
    for year in range(1996, 2001):
        forms |= {
            entry.form for entry in pronouncements_for(Era.PRE2001, year)
        }
    assert {"sfas", "eitf", "sab", "dig"} <= forms
    # And the attested DIG form draws: B36, in a fiscal 2000
    # specimen, stands in an open stance (adoption rides the
    # SFAS 133 transition year).
    specimen = standards_update_specimen(
        4, Era.PRE2001, fiscal_year=2000, pronouncement="digb36"
    )
    assert specimen.state.scenario["pronouncement"]["form"] == "dig"
    assert specimen.state.scenario["stance"] in (
        EVALUATING,
        NOT_YET_ADOPTED,
    )


def test_fas133_forms_span_sfas_fsp_eitf_sab_and_dig():
    forms = set()
    for year in range(2001, 2009):
        forms |= {
            entry.form for entry in pronouncements_for(Era.FAS133, year)
        }
    assert {"sfas", "fsp", "eitf", "sab", "dig"} <= forms


def test_offsetting_forms_are_asu_and_sab():
    forms = set()
    for year in range(2013, 2025):
        forms |= {
            entry.form
            for entry in pronouncements_for(Era.OFFSETTING_ASU, year)
        }
    assert forms == {"asu", "sab"}


def test_headed_form_names_the_section():
    specimen = standards_update_specimen(5, Era.FAS161, headed=True)
    assert specimen.text.startswith("Recently Issued Accounting Pronouncements")
    specimen = standards_update_specimen(5, Era.PRE2001, headed=True)
    assert specimen.text.startswith("Recent Accounting Pronouncements")


def test_determinism():
    for era in Era:
        first = standards_update_specimen(42, era)
        second = standards_update_specimen(42, era)
        assert first.text == second.text
        assert first.state == second.state
        named = standards_update_specimen(
            42, era, pronouncement=None, stance=None
        )
        assert named.text == first.text


def test_state_stamps_the_register_version():
    from generator2.eras import register_version

    for era in Era:
        specimen = standards_update_specimen(9, era)
        assert specimen.state.era_register_version == register_version(era)
        assert specimen.state.era is era
