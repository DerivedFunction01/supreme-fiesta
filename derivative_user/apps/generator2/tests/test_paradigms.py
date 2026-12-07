"""Paradigm machinery: attested inflections only (spec §4.4)."""

from __future__ import annotations

import pytest

from generator2 import paradigms
from generator2.records import UnattestedCrossing
from generator2.tests.conftest import write_tree


def test_attested_forms_cross() -> None:
    index = paradigms.load_paradigms()
    assert index["enter"].form("past").text == "entered into"
    assert index["dedesignate"].form("past").text == "dedesignated"
    assert index["negate_do"].form("past").text == "did not"
    assert index["enter"].family == "intent"


def test_unattested_form_is_refused() -> None:
    index = paradigms.load_paradigms()
    with pytest.raises(UnattestedCrossing, match="no attested form"):
        index["enter"].form("plural")


def test_main_verb_lexemes_carry_the_agreement_pair() -> None:
    # The agreement mechanism selects between exactly base and
    # third_singular in the plain frame, and an unattested
    # selection is a refusal — so a main-verb lexeme missing
    # either form is a render-time defect by construction. The
    # negation paradigms are the exception class: their pair
    # stands under its own names.
    index = paradigms.load_paradigms()
    for lexeme, record in sorted(index.items()):
        if lexeme.startswith("negate_"):
            continue
        assert "base" in record.forms, lexeme
        assert "third_singular" in record.forms, lexeme
    assert set(index["negate_be"].forms) == {"present", "plural"}
    assert "present" in index["negate_do"].forms
    assert "third_singular" in index["negate_do"].forms


def test_unattested_form_does_not_load(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "usage.json": {
                "paradigms": [
                    {
                        "lexeme": "hold",
                        "roles": ["usage"],
                        "forms": {"base": {"text": "hold"}},
                    }
                ]
            }
        },
    )
    with pytest.raises(UnattestedCrossing, match="carries no attestation"):
        paradigms.load_paradigms(tmp_path)
