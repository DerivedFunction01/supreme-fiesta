"""Fixity discipline: a skeleton span is a SLOT or a reasoned, cited
FIXED span; and the substitution probe — render a record with
alternate fills and assert slots vary while fixed spans hold."""

from __future__ import annotations

import re

import pytest
from generator2.records import Refusal
from generator2.stock import templates
from generator2.stock.templates import TemplateRecord
from generator2.surfaces import validate
from generator2.tests.conftest import write_tree

_SLOT_RE = re.compile(r"\{(\w+)\}")

PROV = {"source": "S6", "evidence": "mined-templates-ir"}


def _record(**overrides) -> dict:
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


def _render(record: TemplateRecord, fills: dict[str, str]) -> str:
    return _SLOT_RE.sub(lambda m: fills[m.group(1)], record.skeleton)


def test_substitution_probe() -> None:
    record = TemplateRecord.from_dict(_record(), scope="ir", family="positions")
    fills_a = {"subject": "we", "verb": "hold", "instrument": "interest rate swaps"}
    fills_b = {
        "subject": "the Company",
        "verb": "employ",
        "instrument": "basis swaps",
    }
    render_a, render_b = _render(record, fills_a), _render(record, fills_b)
    assert render_a != render_b
    # Every slot varies with its fill; every fixed span is identical.
    for name, fill in fills_a.items():
        assert fill in render_a and fill not in render_b, name
    _, segments = templates.skeleton_segments(record.skeleton)
    assert segments == (".",)
    for segment in segments:
        assert segment in render_a and segment in render_b


def test_unreasoned_fixed_span_is_refused_at_load(tmp_path) -> None:
    record = _record(skeleton="{subject} {verb} the swaps.")
    write_tree(
        tmp_path,
        {
            "ir/positions.parquet": {
                "family": "positions",
                "scope": "ir",
                "records": [record],
            }
        },
    )
    with pytest.raises(Refusal, match="no fixity declaration"):
        templates.load_templates(tmp_path)


def _fixity_tree(tmp_path, record: dict):
    write_tree(
        tmp_path,
        {
            "templates/ir/positions.parquet": {
                "family": "positions",
                "scope": "ir",
                "records": [record],
            },
            "paradigms/intent.parquet": {
                "paradigms": [
                    {
                        "lexeme": "enter",
                        "roles": ["intent"],
                        "forms": {
                            "past": {
                                "text": "entered into",
                                "attestation": "S4 verb_core",
                            }
                        },
                    }
                ]
            },
            "entities/instruments/ir.parquet": {
                "records": [
                    {
                        "id": "interest_rate_swap",
                        "class": "ir",
                        "head": "interest rate swap",
                        "eras": ["fas133"],
                        "surface_forms": ["interest rate swap"],
                        "attestation": {"source": "S4", "evidence": "pools"},
                    }
                ]
            },
            "entities/pronouncements.parquet": {"records": []},
        },
    )
    return validate.no_bare_literal(tmp_path)


def test_fixed_span_with_a_conjugated_verb_is_refused(tmp_path) -> None:
    record = _record(
        skeleton="{subject} entered into {instrument}.",
        slots={
            "subject": {"kind": "array", "source": "subjects"},
            "instrument": {"kind": "entity", "source": "instruments"},
        },
        fixed_spans=[
            {
                "text": "entered into",
                "reason": "ATTESTED_ONLY",
                "citation": "tagger:verb_core",
            },
            {
                "text": ".",
                "reason": "GRAMMAR_FRAME",
                "citation": "grammar:statement-terminator",
            },
        ],
    )
    findings = _fixity_tree(tmp_path, record)
    assert any("conjugated verb" in f.message for f in findings)


def test_grammar_frame_licenses_no_content_tokens(tmp_path) -> None:
    record = _record(
        skeleton="{subject} {verb} of the swaps.",
        fixed_spans=[
            {
                "text": "of the swaps",
                "reason": "GRAMMAR_FRAME",
                "citation": "grammar:statement-terminator",
            },
            {
                "text": ".",
                "reason": "GRAMMAR_FRAME",
                "citation": "grammar:statement-terminator",
            },
        ],
    )
    findings = _fixity_tree(tmp_path, record)
    assert any("no content tokens" in f.message for f in findings)


def test_unresolvable_citation_is_refused(tmp_path) -> None:
    record = _record(
        fixed_spans=[
            {
                "text": ".",
                "reason": "GRAMMAR_FRAME",
                "citation": "pronouncement:nope-999",
            }
        ]
    )
    findings = _fixity_tree(tmp_path, record)
    assert any("does not resolve" in f.message for f in findings)


def test_amount_in_a_fixed_span_is_refused(tmp_path) -> None:
    record = _record(
        skeleton="{subject} {verb} $5,000,000 of {instrument}.",
        fixed_spans=[
            {
                "text": "$5,000,000 of",
                "reason": "ATTESTED_ONLY",
                "citation": "tagger:verb_core",
            },
            {
                "text": ".",
                "reason": "GRAMMAR_FRAME",
                "citation": "grammar:statement-terminator",
            },
        ],
    )
    findings = _fixity_tree(tmp_path, record)
    assert any("amount or date" in f.message for f in findings)


def test_term_of_art_licenses_an_instrument_name(tmp_path) -> None:
    record = _record(
        skeleton="{subject} {verb} interest rate swap agreements.",
        fixed_spans=[
            {
                "text": "interest rate swap agreements",
                "reason": "TERM_OF_ART",
                "citation": "rule:R-B12",
            },
            {
                "text": ".",
                "reason": "GRAMMAR_FRAME",
                "citation": "grammar:statement-terminator",
            },
        ],
    )
    findings = _fixity_tree(tmp_path, record)
    assert not any(f.record.endswith(":t1") for f in findings)


def test_declared_fixed_span_text_is_not_a_bare_literal(tmp_path) -> None:
    # A declared span's text is part of the skeleton (spec §4.1), even
    # prose-shaped; the FX head + short-tail tiling is not required.
    record = _record(
        skeleton="{subject} {verb} interest rate swap agreements.",
        fixed_spans=[
            {
                "text": "interest rate swap agreements.",
                "reason": "TERM_OF_ART",
                "citation": "rule:R-B12",
            }
        ],
    )
    findings = _fixity_tree(tmp_path, record)
    assert not any(f.record.endswith(":t1") for f in findings)


def test_undeclared_prose_in_a_template_record_still_refuses(tmp_path) -> None:
    record = _record(
        note="This undeclared prose sentence explains the record at length.",
    )
    findings = _fixity_tree(tmp_path, record)
    assert any("outside a named atomic home" in f.message for f in findings)
