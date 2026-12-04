"""The battery loader seam.

A battery is data: cases with a name, an input, and an expectation.
The loader reads the definition (JSON or YAML by suffix); the runner
applies a function per case and reports per-case outcomes — no
pooled verdict discharges a case.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class BatteryCase:
    name: str
    input: Any
    expected: Any


@dataclass(frozen=True, slots=True)
class CaseResult:
    name: str
    passed: bool
    actual: Any


def load_battery(path: Path | str) -> list[BatteryCase]:
    target = Path(path)
    text = target.read_text(encoding="utf-8")
    if target.suffix == ".json":
        data = json.loads(text)
    else:
        import yaml

        data = yaml.safe_load(text)
    cases = data["cases"] if isinstance(data, dict) else data
    return [
        BatteryCase(
            name=str(c["name"]), input=c.get("input"), expected=c.get("expected")
        )
        for c in cases
    ]


def run_battery(cases: list[BatteryCase], fn: Callable[[Any], Any]) -> list[CaseResult]:
    results = []
    for case in cases:
        actual = fn(case.input)
        results.append(
            CaseResult(name=case.name, passed=actual == case.expected, actual=actual)
        )
    return results
