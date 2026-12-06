"""Step-8 landing pins for the names draw.

The landed population form rides the edgar package's bundled
parquet (offline, seeded); the slots-composition fallback stands
for environments where the package is absent. The fallback's
determinism is pinned here environment-independently: the
population loader is stubbed to raise, and the draw must fall
back and repeat exactly under a fixed seed.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

from derivative_user.apps.generator2 import names

_SLOTS = json.loads(
    (Path(__file__).parent.parent / "data" / "slots.json").read_text(encoding="utf-8")
)


def _raise_unavailable() -> tuple:
    raise ImportError("edgar package unavailable (landing pin stub)")


def test_fallback_draw_is_deterministic(monkeypatch):
    monkeypatch.setattr(names, "load_population", _raise_unavailable)
    first = names.draw_company_name(random.Random(42))
    second = names.draw_company_name(random.Random(42))
    assert first == second


def test_fallback_draw_composes_slot_parts(monkeypatch):
    monkeypatch.setattr(names, "load_population", _raise_unavailable)
    parts = _SLOTS["company_names"]
    drawn = {names.draw_company_name(random.Random(seed)) for seed in range(40)}
    assert drawn
    for name in drawn:
        tokens = name.split(" ")
        assert tokens[0] in parts["first"]
        assert tokens[-1] in parts["suffix"]
