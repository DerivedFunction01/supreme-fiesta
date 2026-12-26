"""Fictional regression test pinning the ACTIVE_YE > EXITED_YE
decision precedence seam in classifier/core.py."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from classifier.core import _PRECEDENCE, _decide_cell, Match


class _DummyFiling:
    key = "0000000000_2022"
    accession = "0000000000-22-000001"


class _DummyFormSet:
    version = "0" * 64

    def lexicon_identity(self, cls: str) -> dict:
        return {"class": cls, "version": "0" * 64}


def _match(form_id: str, cls: str, claim: str, start: int = 0) -> Match:
    return Match(
        form_id=form_id,
        cls=cls,
        state_claim=claim,
        tags=(("state", claim),),
        document="primary",
        section_key="note-1",
        sentence_start=start,
        sentence_end=start + 5,
        sentence_text="fictional test sentence",
    )


def test_precedence_order_and_exited_shadowing():
    assert _PRECEDENCE == ("ACTIVE_YE", "EXITED_YE", "EXPLICIT_NONE", "UNSPLIT_MENTION")
    filing = _DummyFiling()
    fs = _DummyFormSet()

    # EXITED_YE alone decides EXITED_YE
    d_exit = _decide_cell(
        filing, fs, "fx", [_match("f-exit", "fx", "EXITED_YE", 10)], [], "r-test"
    )
    assert d_exit is not None and d_exit["state"] == "EXITED_YE"

    # Co-occurring ACTIVE_YE shadows EXITED_YE under current _PRECEDENCE
    d_both = _decide_cell(
        filing,
        fs,
        "fx",
        [_match("f-exit", "fx", "EXITED_YE", 10), _match("f-act", "fx", "ACTIVE_YE", 20)],
        [],
        "r-test",
    )
    assert d_both is not None and d_both["state"] == "ACTIVE_YE"


def test_exited_ye_beats_explicit_none():
    filing = _DummyFiling()
    fs = _DummyFormSet()
    d = _decide_cell(
        filing,
        fs,
        "ir",
        [_match("f-none", "ir", "EXPLICIT_NONE", 0), _match("f-exit", "ir", "EXITED_YE", 15)],
        [],
        "r-test",
    )
    assert d is not None and d["state"] == "EXITED_YE"


if __name__ == "__main__":
    test_precedence_order_and_exited_shadowing()
    test_exited_ye_beats_explicit_none()
    print("PASS test_exited_ye_precedence_seam")
