"""Step-6f specimens: composer remainder, AOCI, document sets.

Every claim is proved from the specimen's state record; prose is
read only in construction checks, which assert that a priced
construction's surface form occurs across a fixed seed range —
never that a proof follows from it.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from derivative_user.apps.generator2 import (
    aoci,
    constructions,
    designation,
    docsets,
    embedded,
)
from derivative_user.apps.generator2.contracts import (
    ActionKind,
    Era,
    PlannedAction,
    PositionKind,
    RiskClass,
    SpecimenRequest,
)
from derivative_user.apps.generator2.cooccurrence import (
    EVIDENCE_TAGS,
    compose,
    evidence_specimen,
    glue_specimen,
)
from derivative_user.apps.generator2.generate import generate
from derivative_user.apps.generator2.inventory import load_frame_families

_SLOTS = json.loads(
    (Path(__file__).parent.parent / "data" / "slots.json").read_text(encoding="utf-8")
)


# ---------------------------------------------------------------
# E2(a): compose() renders through the generation core
# ---------------------------------------------------------------


def test_compose_state_counts_unchanged_by_integration():
    specimen = compose(
        SpecimenRequest(
            seed=11,
            era=Era.FAS133,
            positions={
                RiskClass.IR: PositionKind.HELD,
                RiskClass.FX: PositionKind.NONUSE,
            },
        )
    )
    assert specimen.state.exposure_counts[RiskClass.IR] == 1
    assert specimen.state.exposure_counts[RiskClass.FX] == 0
    # The rendered prose is the sentence home's non-use family
    # (construction check on the family's express forms). The
    # marker set spans every variant `nonuse_sentence` can draw,
    # so the check does not depend on which variant the seeded
    # stream selects.
    assert any(
        marker in specimen.text
        for marker in (
            "does not use",
            "held no",
            "no positions were open at",
            "held any positions in",
            "nor any derivative instrument for speculative",
            "No derivative instruments were",
        )
    )


def test_compose_dedesignate_leg_state_and_family():
    specimen = compose(
        SpecimenRequest(
            seed=4,
            era=Era.FAS133,
            positions={RiskClass.IR: PositionKind.HELD},
            actions=(PlannedAction(RiskClass.IR, ActionKind.DEDESIGNATE),),
        )
    )
    instrument = specimen.state.instruments[0]
    assert instrument.dedesignated is True
    assert specimen.state.proves_position(RiskClass.IR)


# ---------------------------------------------------------------
# E2(b): the not-designated family and the M31 pair
# ---------------------------------------------------------------


def test_not_designated_pattern_in_designation_eras_only():
    held = {RiskClass.IR: PositionKind.HELD}
    modern = compose(SpecimenRequest(seed=11, era=Era.FAS133, positions=held))
    assert modern.state.scenario["pattern"]["not_designated"] == ["IR"]
    early = compose(SpecimenRequest(seed=11, era=Era.PRE2001, positions=held))
    assert early.state.scenario["pattern"]["not_designated"] == []


def test_not_designated_is_not_dedesignation():
    specimen = compose(
        SpecimenRequest(
            seed=11, era=Era.FAS161, positions={RiskClass.IR: PositionKind.HELD}
        )
    )
    instrument = specimen.state.instruments[0]
    assert instrument.designated is False
    assert instrument.dedesignated is False


def test_documentation_failure_pair_flag_follows_framing():
    nonqual = designation.documentation_failure_specimen(
        3, Era.FAS133, RiskClass.IR, "nonqualification"
    )
    discont = designation.documentation_failure_specimen(
        3, Era.FAS133, RiskClass.IR, "discontinuation"
    )
    assert nonqual.state.instruments[0].dedesignated is False
    assert discont.state.instruments[0].dedesignated is True
    assert nonqual.state.scenario["framing"] == "nonqualification"
    assert discont.state.scenario["framing"] == "discontinuation"
    # Same failure, same class, same seed: the pair differs in
    # the framing and its flag, not in the position carried.
    assert nonqual.state.proves_position(RiskClass.IR)
    assert discont.state.proves_position(RiskClass.IR)


def test_documentation_failure_refused_before_designation_regime():
    with pytest.raises(ValueError):
        designation.documentation_failure_specimen(
            3, Era.PRE2001, RiskClass.IR, "discontinuation"
        )


def test_classification_trap_is_not_a_no_trading_statement():
    specimen = designation.classification_trap_specimen(5, Era.FAS161)
    assert specimen.state.scenario["family"] == "classification_trap"
    assert specimen.state.scenario["no_trading_statement"] is False
    assert specimen.state.scenario["trading_stance"] == "silent"
    assert specimen.state.instruments == ()
    assert "trading" in specimen.text  # construction check


# ---------------------------------------------------------------
# E2(c): classed embedded narrative on the bifurcation facts
# ---------------------------------------------------------------


def test_embedded_bifurcated_proves_position_under_class_key():
    specimen = embedded.embedded_specimen(2, Era.FAS161, RiskClass.FX, bifurcated=True)
    assert specimen.state.proves_position(RiskClass.FX)
    record = specimen.state.scenario["embedded"]
    assert record == {
        "class": "FX",
        "feature": "fx.embedded",
        "bifurcated": True,
    }
    instrument = specimen.state.instruments[0]
    assert instrument.embedded is True and instrument.bifurcated is True


def test_embedded_unbifurcated_is_non_usage():
    specimen = embedded.embedded_specimen(2, Era.FAS161, RiskClass.FX, bifurcated=False)
    assert not specimen.state.proves_position(RiskClass.FX)
    instrument = specimen.state.instruments[0]
    assert instrument.position is PositionKind.MENTION_ONLY
    assert instrument.bifurcated is False


# ---------------------------------------------------------------
# E2(d): the credit-DQ placement seam is data, not a duplicate
# ---------------------------------------------------------------


def test_creditdq_context_family_is_a_placement_seam():
    family = load_frame_families()["creditdq_context"]
    assert family.roles == ("document",)
    assert {loc.value for loc in family.locations} == {"notes", "mdna"}


# ---------------------------------------------------------------
# E2(e) + E6: adoption and the AOCI family
# ---------------------------------------------------------------


def test_adoption_specimen_uses_the_register_frame():
    specimen = aoci.adoption_specimen(6, Era.FAS133)
    assert specimen.text.startswith("Upon adoption of SFAS 133")
    assert specimen.state.scenario["family"] == "adoption_transition"
    assert specimen.state.scenario["cumulative_effect_amount"] > 0


def test_adoption_refused_outside_fas133():
    for era in (Era.PRE2001, Era.FAS161, Era.OFFSETTING_ASU):
        with pytest.raises(ValueError):
            aoci.adoption_specimen(6, era)


def test_aoci_residue_signature_from_state():
    specimen = aoci.aoci_residue_specimen(7, Era.FAS161, RiskClass.IR)
    record = specimen.state.scenario["aoci"]
    assert record["reclassified_amount"] > 0
    assert record["current_oci_recognition"] == 0
    assert record["fv_table_position"] is False
    assert all(count == 0 for count in specimen.state.exposure_counts.values())
    assert not specimen.state.proves_position(RiskClass.IR)


def test_aoci_residue_refused_before_fas133():
    with pytest.raises(ValueError):
        aoci.aoci_residue_specimen(7, Era.PRE2001, RiskClass.IR)


def test_aoci_nonderivative_is_never_evidence():
    specimen = aoci.aoci_nonderivative_specimen(8, Era.FAS133)
    assert specimen.state.scenario["truth"] == "never_evidence"
    assert specimen.state.instruments == ()


# ---------------------------------------------------------------
# E2(f): the completed subject inventory
# ---------------------------------------------------------------


def test_subject_inventory_carries_the_tracked_forms():
    subjects = {s["text"] for s in _SLOTS["subjects"]}
    assert {
        "The Company",
        "The Registrant",
        "The Partnership",
        "The Bank",
        "The Fund",
        "The Trust",
        "The Corporation",
        "We",
    } <= subjects


# ---------------------------------------------------------------
# E2(g): M17 / M18 constructions, M19 menu, M22 tags, M23 glue
# ---------------------------------------------------------------


def test_entry_verb_construction_occurs():
    texts = [
        generate(
            SpecimenRequest(
                seed=seed,
                era=Era.FAS133,
                positions={RiskClass.IR: PositionKind.HELD},
                actions=(PlannedAction(RiskClass.IR, ActionKind.INITIATE),),
            )
        ).text
        for seed in range(40)
    ]
    assert any("agreement with" in text for text in texts)


def test_designation_event_forms_occur():
    texts = [
        generate(
            SpecimenRequest(
                seed=seed,
                era=Era.FAS133,
                positions={RiskClass.IR: PositionKind.HELD},
                actions=(PlannedAction(RiskClass.IR, ActionKind.DEDESIGNATE),),
            )
        ).text
        for seed in range(60)
    ]
    assert any("removed the designation" in text for text in texts)
    assert any("de-designated" in text for text in texts)


def test_menu_state_proves_the_listed_set():
    specimen = constructions.menu_specimen(
        4, Era.FAS133, RiskClass.CP, PositionKind.HELD
    )
    listed = specimen.state.scenario["listed"]
    carried = [inst.composition for inst in specimen.state.instruments]
    assert sorted(listed) == sorted(carried)
    expected = {record.key for record in constructions.class_compositions(RiskClass.CP)}
    assert set(listed) == expected
    assert specimen.state.exposure_counts[RiskClass.CP] == len(expected)


def test_evidence_tags_realize_their_anchor_shapes():
    for tag in EVIDENCE_TAGS:
        specimen = evidence_specimen(9, Era.FAS133, RiskClass.IR, tag)
        assert specimen.state.scenario["evidence_tag"] == tag
        instrument = specimen.state.instruments[0]
        assert instrument.risk_class is RiskClass.IR
        if tag == "ACT_YEAR":
            assert instrument.entry_year is not None
        if tag == "MAT_FUT":
            assert instrument.maturity_year is not None
            shape = specimen.state.scenario["anchor_shape"]
            assert shape["future_year"] == instrument.maturity_year


def test_glue_configurations_prove_assignment_truth():
    true = glue_specimen(10, Era.FAS133, RiskClass.IR, "true_class")
    assert true.state.scenario["glue"]["glue_class"] == "IR"
    elsewhere = glue_specimen(10, Era.FAS133, RiskClass.IR, "elsewhere")
    glue = elsewhere.state.scenario["glue"]
    assert glue["glue_class"] not in (None, "IR")
    absent = glue_specimen(10, Era.FAS133, RiskClass.IR, "absent")
    assert absent.state.scenario["glue"]["glue_class"] is None
    for specimen in (true, elsewhere, absent):
        instrument = specimen.state.instruments[0]
        assert instrument.risk_class is RiskClass.IR
        assert instrument.composition == "generic_derivative"


# ---------------------------------------------------------------
# E8: document sets
# ---------------------------------------------------------------


def test_ex13_set_attributes_positions_to_the_exhibit():
    docset = docsets.ex13_set(11, Era.FAS161, {RiskClass.IR: PositionKind.HELD})
    primary, exhibit = docset.documents
    assert not primary.state.proves_position(RiskClass.IR)
    assert exhibit.state.proves_position(RiskClass.IR)
    assert docset.state.proves_position(RiskClass.IR)
    entries = docset.state.scenario["documents"]
    assert entries[0] == {"role": "primary", "carries": []}
    assert entries[1] == {"role": "ex13", "carries": ["IR"]}
    assert primary.state.scenario["delegates_to"] == "ex13"


def test_combined_filing_attributes_each_position_once():
    docset = docsets.combined_filing_set(
        12,
        Era.FAS133,
        [
            ("Parent Co", {RiskClass.IR: PositionKind.HELD}),
            ("Sub Co", {RiskClass.FX: PositionKind.NONUSE}),
        ],
    )
    entries = docset.state.scenario["registrants"]
    assert docset.state.scenario["docform"] == "B1"
    assert entries[0]["parent"] is True
    assert entries[0]["carries"] == ["IR"]
    assert entries[1]["carries"] == []
    # First-person voice is a document variable, read from state.
    assert all(entry["voice"] == "We" for entry in entries)
    # Attribution: the set's instruments are exactly the union of
    # the documents' instruments, each in exactly one document.
    union = [
        inst for document in docset.documents for inst in document.state.instruments
    ]
    assert list(docset.state.instruments) == union
    per_document = [set(e["instruments"]) for e in entries]
    assert per_document[0].isdisjoint(per_document[1])


def test_combined_filing_rejects_unknown_docform():
    with pytest.raises(ValueError):
        docsets.combined_filing_set(
            12,
            Era.FAS133,
            [("Parent Co", {RiskClass.IR: PositionKind.HELD})],
            docform="B9",
        )
