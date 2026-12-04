"""The battery loader seam.

A battery is data in two kinds. The case battery: cases with a name,
an input, and an expectation — the loader reads the definition (JSON
or YAML by suffix) and the runner applies a function per case and
reports per-case outcomes; no pooled verdict discharges a case. The
phrase battery: a leaves module (an L list of leaf tuples plus its
LEAVES list) or a phrase-extract JSON — the loaders below execute
the module once, here, and materialize the phrase forms, so no
consumer carries a private module loader.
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


# --- The phrase battery -------------------------------------------------
# Master's battery also exists in a second kind: a leaves module, a
# Python file whose L list carries one tuple per leaf (id, class,
# kind, query, source, role) and whose LEAVES list is built from it,
# plus phrase-extract JSON files read directly by passes. The seam
# homes both kinds: the module is executed once, here, and consumers
# take the materialized forms — no private module loaders remain.


@dataclass(frozen=True, slots=True)
class LeafEntry:
    id: str
    cls: str
    kind: str
    query: str
    source: str
    role: str


@dataclass(frozen=True, slots=True)
class LeavesBattery:
    entries: tuple[LeafEntry, ...]
    leaves: tuple[Any, ...]
    module: Any = None


def load_leaves(path: Path | str) -> LeavesBattery:
    """Execute a leaves module once and materialize its battery.

    The returned object carries the parsed L entries, the module's
    LEAVES list, and the module itself for the rare consumer that
    needs another module-level name — the loading mechanism has one
    home either way.
    """
    import importlib.util

    target = Path(path)
    spec = importlib.util.spec_from_file_location("leaves_battery", target)
    if spec is None or spec.loader is None:
        raise ValueError(f"cannot load leaves module: {target}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    entries = tuple(
        LeafEntry(
            id=str(row[0]),
            cls=str(row[1]),
            kind=str(row[2]),
            query=str(row[3]),
            source=str(row[4]),
            role=str(row[5]),
        )
        for row in getattr(mod, "L", [])
    )
    return LeavesBattery(
        entries=entries,
        leaves=tuple(getattr(mod, "LEAVES", [])),
        module=mod,
    )


def battery_phrases(leaves: LeavesBattery) -> set[str]:
    """The phrase set of a leaves battery: each leaf's query,
    normalized (lowercased, whitespace-collapsed, unquoted), plus
    the parts of OR / NEAR(n) compound queries as phrases of their
    own."""
    import re

    phrases: set[str] = set()
    for entry in leaves.entries:
        q = " ".join(entry.query.lower().split())
        phrases.add(q.strip('"'))
        # Split on the RAW query, case-insensitively, before
        # normalization (adopted cure, mining/battery-split-
        # pricing.md — the defect was carried into this home
        # verbatim by the phase-b vendoring; a part with no
        # letter (the zero-value leaves' "0" operand) is
        # dropped by name in the pricing).
        for part in re.split(r"\s+OR\s+|\s+NEAR\(\d+\)\s+",
                             entry.query, flags=re.IGNORECASE):
            part = " ".join(part.lower().split()).strip().strip('"')
            if part and any(c.isalpha() for c in part):
                phrases.add(part)
    phrases.discard("")
    return phrases


@dataclass(frozen=True, slots=True)
class PhraseExtract:
    data: Any
    source: str

    def string_lists(self) -> dict[str, list[str]]:
        """Every list-of-strings in the extract, keyed by its dotted
        path — the shape passes actually consume."""
        found: dict[str, list[str]] = {}

        def walk(node: Any, prefix: str) -> None:
            if isinstance(node, dict):
                for key, value in node.items():
                    walk(value, f"{prefix}.{key}" if prefix else str(key))
            elif isinstance(node, list) and all(isinstance(item, str) for item in node):
                found[prefix] = list(node)

        walk(self.data, "")
        return found


def load_phrase_extract(path: Path | str) -> PhraseExtract:
    target = Path(path)
    return PhraseExtract(
        data=json.loads(target.read_text(encoding="utf-8")), source=str(target)
    )
