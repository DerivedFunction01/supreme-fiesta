"""Test bootstrap: the repo root goes on sys.path so `generator2`
imports resolve however pytest is invoked, and shared builders live
here (one home). Fixtures are seeded and synthetic; no captured
fixture is committed as generator data (census S7).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pytest

from generator2.contracts import EraId, Persona


@pytest.fixture
def persona() -> Persona:
    return Persona(
        name="Example Manufacturing Co",
        ticker="EXM",
        archetype_id="manufacturer",
        industry_family="manufacturing",
        fiscal_year=2010,
        era=EraId.FAS161,
    )


def write_tree(root: Path, files: dict[str, dict]) -> Path:
    """Materialize a synthetic data tree: {relative path: JSON dict}."""
    for rel, payload in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding="utf-8")
    return root
