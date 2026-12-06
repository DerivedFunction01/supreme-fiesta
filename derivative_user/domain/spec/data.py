"""Loaders for the spec data files, and era resolution."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True, slots=True)
class State:
    id: str
    label: str
    terminal: bool
    meaning: str


@dataclass(frozen=True, slots=True)
class Flag:
    id: str
    label: str
    meaning: str


@dataclass(frozen=True, slots=True)
class Era:
    id: str
    label: str
    rule: str
    parameter: str


def _load(name: str) -> dict:
    data = yaml.safe_load((DATA_DIR / name).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"spec data file is not a mapping: {name}")
    return data


def load_states() -> list[State]:
    return [
        State(
            id=str(s["id"]),
            label=str(s["label"]),
            terminal=bool(s["terminal"]),
            meaning=str(s["meaning"]),
        )
        for s in _load("states.yaml")["states"]
    ]


def load_flags() -> list[Flag]:
    return [
        Flag(id=str(f["id"]), label=str(f["label"]), meaning=str(f["meaning"]))
        for f in _load("states.yaml").get("flags") or []
    ]


def load_eras() -> list[Era]:
    return [
        Era(
            id=str(e["id"]),
            label=str(e["label"]),
            rule=str(e["rule"]),
            parameter=str(e["parameter"]),
        )
        for e in _load("eras.yaml")["eras"]
    ]


def load_rules() -> str:
    """The rules register text, the llm prompt assembly's source."""
    return (DATA_DIR / "rules" / "RULES.md").read_text(encoding="utf-8")


def era_for_year(year: int, parameters: dict[str, int]) -> Era:
    """Resolve a year to its era under programme-supplied parameters.

    Rule shapes are the two comparisons the data file uses:
    'year < param' and 'year >= param'.
    """
    for era in load_eras():
        bound = parameters[era.parameter]
        parts = era.rule.split(" ")
        if len(parts) != 3 or parts[0] != "year":
            raise ValueError(f"unsupported era rule: {era.rule}")
        op = parts[1]
        if op == "<" and year < bound:
            return era
        if op == ">=" and year >= bound:
            return era
    raise ValueError(f"no era covers year {year}")
