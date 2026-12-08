"""The five gate validators (spec §7): clean on the real tree, and
each named refusal fires on its specimen."""

from __future__ import annotations

from generator2.surfaces import validate
from generator2.tests.conftest import write_tree

PROV = {"source": "S6", "evidence": "mined-templates-ir"}


def _template_record(**overrides) -> dict:
    record = {
        "id": "t1",
        "skeleton": "{subject} {verb} {instrument}.",
        "slots": {
            "subject": {"kind": "array", "source": "subjects"},
            "verb": {"kind": "paradigm", "source": "hold:usage"},
            "instrument": {"kind": "entity", "source": "instruments"},
        },
        "fixed_spans": [
            {
                "text": ".",
                "reason": "GRAMMAR_FRAME",
                "citation": "grammar:statement-terminator",
            }
        ],
        "classes": ["ir"],
        "eras": ["fas133"],
        "realizes": ["HOLD"],
        "grounds": "ACTIVE_YE",
        "category": "ir",
        "provenance": PROV,
    }
    record.update(overrides)
    return record


def test_real_tree_validates_clean() -> None:
    assert validate.validate_all() == ()


def test_no_bare_literal_fires_outside_atomic_homes(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "intents/actions.parquet": {
                "actions": [
                    {
                        "kind": "HOLD",
                        "semantics": "This is a long prose sentence that "
                        "lives in an intent record where no prose belongs.",
                    }
                ]
            }
        },
    )
    findings = validate.no_bare_literal(tmp_path)
    assert findings and findings[0].validator == "no-bare-literal"


def test_name_form_refuses_the_census_damage_specimen(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "arrays/counterparties.parquet": {
                "array": "counterparties",
                "role": "fill",
                "entries": ["Goldmans+Sach"],
            }
        },
    )
    findings = validate.name_form(tmp_path)
    assert any("+ join" in f.message for f in findings)


def test_slot_resolution_fires_on_a_missing_array(tmp_path) -> None:
    record = _template_record(
        skeleton="{subject} {verb}.",
        slots={
            "subject": {"kind": "array", "source": "no_such_array"},
            "verb": {"kind": "paradigm", "source": "hold:usage"},
        },
    )
    write_tree(
        tmp_path,
        {
            "templates/ir/positions.parquet": {
                "family": "positions",
                "scope": "ir",
                "records": [record],
            },
            "arrays/subjects.parquet": {
                "array": "subjects",
                "role": "fill",
                "entries": ["we"],
            },
        },
    )
    findings = validate.slot_resolution(tmp_path)
    assert any("no_such_array" in f.message for f in findings)


def test_slot_resolution_fires_on_a_missing_list_pattern(tmp_path) -> None:
    record = _template_record(
        skeleton="{subject} {verb} {instruments}.",
        slots={
            "subject": {"kind": "array", "source": "subjects"},
            "verb": {"kind": "paradigm", "source": "hold:usage"},
            "instruments": {"kind": "list", "source": "no_such_pattern"},
        },
    )
    write_tree(
        tmp_path,
        {
            "templates/ir/positions.parquet": {
                "family": "positions",
                "scope": "ir",
                "records": [record],
            },
            "arrays/subjects.parquet": {
                "array": "subjects",
                "role": "fill",
                "entries": ["we"],
            },
            "intents/patterns/patterns.parquet": {
                "patterns": [
                    {
                        "id": "multi-class-conjunction",
                        "kind": "conjunction",
                        "legs": [],
                        "near_pairs": [],
                        "expectation": "state-proof",
                    }
                ]
            },
        },
    )
    findings = validate.slot_resolution(tmp_path)
    assert any("no_such_pattern" in f.message for f in findings)


def test_standards_records_carry_a_phase(tmp_path) -> None:
    record = _template_record(
        id="s1", category="standards", grounds="none", realizes=[], classes=[]
    )
    write_tree(
        tmp_path,
        {
            "templates/standards/adoption.parquet": {
                "family": "adoption",
                "scope": "standards",
                "records": [record],
            }
        },
    )
    findings = validate.category_membership(tmp_path)
    assert any("phase" in f.message for f in findings)


def test_attestation_completeness_fires_on_a_gap(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "entities/instruments/ir.parquet": {
                "records": [
                    {
                        "id": "mystery_swap",
                        "class": "ir",
                        "head": "mystery swap",
                        "eras": ["fas133"],
                    }
                ]
            }
        },
    )
    findings = validate.attestation_completeness(tmp_path)
    assert any("attestation" in f.message for f in findings)


def test_category_membership_fires_on_lumped_records(tmp_path) -> None:
    fp_record = _template_record(
        id="fp1", category="falsepos", grounds="none", classes=[], realizes=[]
    )
    denial_record = _template_record(id="d1", grounds="INACTIVE", realizes=["HOLD"])
    write_tree(
        tmp_path,
        {
            "templates/falsepos/no-state/mentions.parquet": {
                "family": "mentions",
                "scope": "falsepos",
                "records": [fp_record],
            },
            "templates/ir/denials.parquet": {
                "family": "denials",
                "scope": "ir",
                "records": [denial_record],
            },
        },
    )
    findings = validate.category_membership(tmp_path)
    messages = " ".join(f.message for f in findings)
    assert "fp-only" in messages
    assert "must realize NONUSE" in messages
