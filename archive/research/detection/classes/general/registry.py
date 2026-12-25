"""Sub-registry for the general risk class.

This module is the general class module's registry: every general
artifact registers here by slot, so the class never grows a
monolith file, and it loads nothing outside its own package.
"""
import json
from collections import Counter
from pathlib import Path

CLASS_NAME = "general"
_SELF = Path(__file__).resolve()
_HERE = _SELF.parent
_CATALOG_FILE = _HERE / "catalog.json"

# Sub-registry: typed slots. Future work registers into a slot;
# a slot holds named entries, each entry its own record/file.
SUBREGISTRY = {
    "anchors": {},
    "anchor_families": {},
    "forms": {},
    "accepted_forms": {},
    "eras": {},
    "battery": {},
    "harnesses": {},
    "candidates_source": {"catalog_slice": str(_CATALOG_FILE)},
}


def register(slot, name, entry):
    """Register one entry under a sub-registry slot."""
    if slot not in SUBREGISTRY:
        raise KeyError(f"unknown sub-registry slot: {slot}")
    SUBREGISTRY[slot][name] = entry
    return entry


def candidates():
    """This class's catalog candidates, from its own slice only."""
    data = json.loads(_CATALOG_FILE.read_text())
    return data["candidates"]


def coverage():
    """Per-class coverage: totals by anchor_family, era, lifecycle."""
    cands = candidates()
    return {
        "class": CLASS_NAME,
        "total": len(cands),
        "by_anchor_family": dict(Counter(c["anchor_family"] for c in cands)),
        "by_era": dict(Counter(c["era"] for c in cands)),
        "by_lifecycle": dict(Counter(c["lifecycle"] for c in cands)),
        "by_form": dict(Counter(c["form"] for c in cands)),
    }
