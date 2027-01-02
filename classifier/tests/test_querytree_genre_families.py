"""Fixture controls for Step 6: widened risk-factor recital and
litigation families exist as classified list data only, unregistered
in manifest.json and absent from BOILERPLATE_CLASSES until Step 3
drop-risk measurement lands."""

import json
import pathlib

from classifier.boilerplate import BOILERPLATE_CLASSES

LISTS_DIR = pathlib.Path(__file__).resolve().parent.parent / "querytree" / "lists"


def test_genre_families_data_classified_and_unregistered():
    data = json.loads((LISTS_DIR / "genre_families.json").read_text())
    assert data["category"] == "genre_families"
    assert data["manifest_registered"] is False
    assert data["boilerplate_classes_registered"] is False

    inputs = json.loads((LISTS_DIR.parent / "inputs.json").read_text())
    assert "genre_families.json" in inputs["list_data"]

    manifest = json.loads((LISTS_DIR / "manifest.json").read_text())
    assert "genre_families.json" not in manifest["files"]


def test_genre_families_not_in_boilerplate_classes_and_inactive():
    data = json.loads((LISTS_DIR / "genre_families.json").read_text())
    families = data["families"]
    assert len(families) >= 4
    genres = set()
    for name, entry in families.items():
        assert name not in BOILERPLATE_CLASSES
        assert entry["active_exclusion"] is False
        assert entry["placement"] == "unmeasured-pending-step-3"
        assert entry["band"] in ("discard-entire", "similar")
        assert entry["cues"]
        assert entry["boundary_basis"]
        genres.add(entry["genre"])
    assert genres == {"risk_factor_recital", "litigation"}
