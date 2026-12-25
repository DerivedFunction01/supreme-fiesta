"""Fictional-fixture tests for classifier/formset.py: the form-set
version identifies the compiled binding entire — two sets differing
in any part of a binding (a query leg, a sentence window, a
negation, a section scope) compile to different versions, and
identical sets compile to the same version."""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.formset import load_form_set

BASE_LEAF = {"legs": [{"phrase": "currency swap"}], "or_series": []}
SENT_LEAF = {
    "legs": [{"phrase": "currency swap"}],
    "or_series": [],
    "sentence": {"fy_window": 2},
}


def _record(leaf):
    return {
        "id": "fx-probe-base",
        "class": "fx",
        "era_branches": ["fas133"],
        "state_claim": "ACTIVE_YE",
        "tags": [{"kind": "instrument", "value": "currency swap"}],
        "price": {},
        "status": "loose",
        "pattern": {"leaf": leaf},
    }


def _version(leaf):
    with tempfile.TemporaryDirectory() as tmp:
        forms = Path(tmp)
        (forms / "fx-probe-base.json").write_text(json.dumps(_record(leaf)))
        return load_form_set(forms).version


def test_identical_sets_share_a_version():
    assert _version(BASE_LEAF) == _version(json.loads(json.dumps(BASE_LEAF)))


def test_binding_differences_change_the_version():
    base = _version(BASE_LEAF)
    variants = {
        "negation added": {
            **BASE_LEAF,
            "negations": [{"legs": [{"token": "hedging"}], "scope": "sentence"}],
        },
        "negation scope": {
            **BASE_LEAF,
            "negations": [{"legs": [{"token": "hedging"}], "scope": "section"}],
        },
        "section scope": {**BASE_LEAF, "sections": ["risk_factors"]},
        "query leg": {"legs": [{"phrase": "currency swaps"}], "or_series": []},
    }
    for name, leaf in variants.items():
        assert _version(leaf) != base, f"{name} left the version unchanged"
    assert _version({**SENT_LEAF, "sentence": {"fy_window": 5}}) != _version(
        SENT_LEAF
    ), "a sentence fy_window change left the version unchanged"


if __name__ == "__main__":
    test_identical_sets_share_a_version()
    test_binding_differences_change_the_version()
    print("test_formset_version: all passed")
