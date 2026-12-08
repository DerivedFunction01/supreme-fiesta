"""Test bootstrap: repo root on sys.path so `generator2` imports
resolve however pytest is invoked; shared builders live here.
Fixtures are seeded/synthetic; no captured fixture is data (S7).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pytest
from generator2.contracts import EraId, Persona
from generator2.records import dump_dataset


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
    """Materialize a synthetic data tree: {relative path: dataset dict}."""
    for rel, payload in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        dump_dataset(path, payload)
    return root
