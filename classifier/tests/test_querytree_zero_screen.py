"""Fixture controls for Step 5: the explicit-zero screen data file,
its inputs.json classification (unregistered in manifest.json), and
the standing zero representation and ClaimService.zero_claim path.
Fixtures are fictional and minimal."""

import json
import pathlib

from classifier.querytree import cells as cells_mod
from classifier.querytree import screen as screen_mod

LISTS_DIR = pathlib.Path(__file__).resolve().parent.parent / "querytree" / "lists"

POS_NODE = {
    "form_id": "fx-zero-pos",
    "risk_class": "fx",
    "state_claim": "ACTIVE_YE",
    "legs": [{"kind": "phrase", "phrase": "harbor swaps"}],
}
NONE_NODE = {
    "form_id": "fx-zero-none",
    "risk_class": "fx",
    "state_claim": "EXPLICIT_NONE",
    "legs": [{"kind": "phrase", "phrase": "harbor swaps"}],
}


class _Context:
    def __init__(self, bodies):
        self._bodies = bodies
        self.claim_cache = {}
        self.evaluations = 0

    def cell_view(self, cell):
        return {"bodies": self._bodies, "gold_docs": set()}


def test_zero_screen_data_classified_and_unregistered():
    data = json.loads((LISTS_DIR / "zero_screen.json").read_text())
    assert data["category"] == "zero_screen"
    assert data["manifest_registered"] is False
    assert set(data["standing_representation"]["amount_context_tokens"]) == set(
        screen_mod._AMOUNT_CONTEXT)

    inputs = json.loads((LISTS_DIR.parent / "inputs.json").read_text())
    assert "zero_screen.json" in inputs["list_data"]

    manifest = json.loads((LISTS_DIR / "manifest.json").read_text())
    assert "zero_screen.json" not in manifest["files"]


def test_zero_statement_and_amount_carrying():
    assert screen_mod.amount_carrying(
        "The notional amount of harbor swaps in 2020 was 0.") is True
    assert screen_mod.zero_statement(
        "The notional amount of harbor swaps in 2020 was 0.") is True
    assert screen_mod.zero_statement(
        "The fair value balance of harbor swaps in 2020 was 00.") is True
    assert screen_mod.zero_statement(
        "The notional amount of harbor swaps in 2020 was 500.") is False
    assert screen_mod.zero_statement(
        "Harbor swaps were discussed in 2020.") is False
    assert screen_mod.amount_carrying(
        "Harbor swaps were discussed in 2020.") is False


def test_zero_claim_suppresses_active_ye_position():
    zero_body = "The notional amount of harbor swaps in 2020 was 0."
    nonzero_body = "The notional amount of harbor swaps in 2020 was 250."
    mixed_body = zero_body + " " + nonzero_body
    bodies = {"z": zero_body, "p": nonzero_body, "m": mixed_body}
    svc = cells_mod.ClaimService(_Context(bodies), ("fx", "e1"))

    assert svc.zero_claim(POS_NODE, "z") is True
    assert svc.claim(POS_NODE, "z") is False

    assert svc.zero_claim(POS_NODE, "p") is False
    assert svc.claim(POS_NODE, "p") is True

    assert svc.zero_claim(POS_NODE, "m") is False
    assert svc.claim(POS_NODE, "m") is True

    assert svc.zero_claim(NONE_NODE, "z") is False
