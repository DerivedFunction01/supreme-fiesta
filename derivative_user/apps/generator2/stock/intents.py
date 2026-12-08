"""Loader for intent records (spec §5) — data/intents/*.parquet only.

Intent records name templates and entities by reference; they contain
no prose and no fills. The four files are read by the collection key
they carry (archetypes / actions / patterns / panels), not by name.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from generator2 import paths
from generator2.contracts import ActionKind
from generator2.records import Refusal, load_dataset


@dataclass(frozen=True)
class Archetype:
    """A seed firm archetype (Intent 1). The persona factory expands
    an archetype into a Persona under the seed; noise archetypes are
    not firms — they are arm configurations recorded as panels."""

    id: str
    industry_family: str
    exposure_shapes: dict[str, tuple[str, ...]]
    stance_defaults: dict
    subject_forms: tuple[str, ...]

    @classmethod
    def from_dict(cls, raw: dict) -> Archetype:
        return cls(
            id=str(raw["id"]),
            industry_family=str(raw.get("industry_family", "")),
            exposure_shapes={
                str(k): tuple(v) for k, v in raw.get("exposure_shapes", {}).items()
            },
            stance_defaults=dict(raw.get("stance_defaults", {})),
            subject_forms=tuple(raw.get("subject_forms", ())),
        )


@dataclass(frozen=True)
class ActionVocabulary:
    """One record per ActionKind: the §3.3 semantics in data form, so
    leg handling and template `realizes` values check against one
    vocabulary. NONUSE's record carries its three sub-semantics."""

    kind: ActionKind
    semantics: str
    state_effect: str
    realization_scopes: tuple[str, ...]
    sub_semantics: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, raw: dict) -> ActionVocabulary:
        return cls(
            kind=ActionKind(raw["kind"]),
            semantics=str(raw.get("semantics", "")),
            state_effect=str(raw.get("state_effect", "")),
            realization_scopes=tuple(raw.get("realization_scopes", ())),
            sub_semantics=tuple(raw.get("sub_semantics", ())),
        )


@dataclass(frozen=True)
class AssemblyPattern:
    """A named co-occurrence / assembly intent (§5.3). A pattern not
    in the assemblies file is not realizable; a pattern in it must be
    realizable on demand (census §3 bar)."""

    id: str
    kind: str
    legs: tuple[dict, ...]
    near_pairs: tuple[dict, ...]
    expectation: str

    @classmethod
    def from_dict(cls, raw: dict) -> AssemblyPattern:
        return cls(
            id=str(raw["id"]),
            kind=str(raw.get("kind", "")),
            legs=tuple(raw.get("legs", ())),
            near_pairs=tuple(raw.get("near_pairs", ())),
            expectation=str(raw.get("expectation", "")),
        )


@dataclass(frozen=True)
class Panel:
    """An era-spanning draw definition for the batch office (§5.4):
    a measurement is a data-defined draw, not a code path."""

    id: str
    draws: tuple[dict, ...]
    seed_policy: str

    @classmethod
    def from_dict(cls, raw: dict) -> Panel:
        return cls(
            id=str(raw["id"]),
            draws=tuple(raw.get("draws", ())),
            seed_policy=str(raw.get("seed_policy", "")),
        )


@dataclass(frozen=True)
class Intents:
    archetypes: dict[str, Archetype]
    actions: dict[ActionKind, ActionVocabulary]
    patterns: dict[str, AssemblyPattern]
    panels: dict[str, Panel]


def load_intents(root: Path | None = None) -> Intents:
    base = root if root is not None else paths.INTENTS_DIR
    archetypes: dict[str, Archetype] = {}
    actions: dict[ActionKind, ActionVocabulary] = {}
    patterns: dict[str, AssemblyPattern] = {}
    panels: dict[str, Panel] = {}
    for path in paths.dataset_files(base):
        data = load_dataset(path)
        for raw in data.get("archetypes", []):
            record = Archetype.from_dict(raw)
            if record.id in archetypes:
                raise Refusal(f"duplicate archetype {record.id!r}")
            archetypes[record.id] = record
        for raw in data.get("actions", []):
            record = ActionVocabulary.from_dict(raw)
            if record.kind in actions:
                raise Refusal(f"duplicate action vocabulary {record.kind}")
            actions[record.kind] = record
        for raw in data.get("patterns", []):
            record = AssemblyPattern.from_dict(raw)
            if record.id in patterns:
                raise Refusal(f"duplicate assembly pattern {record.id!r}")
            patterns[record.id] = record
        for raw in data.get("panels", []):
            record = Panel.from_dict(raw)
            if record.id in panels:
                raise Refusal(f"duplicate panel {record.id!r}")
            panels[record.id] = record
    return Intents(
        archetypes=dict(sorted(archetypes.items())),
        actions=actions,
        patterns=dict(sorted(patterns.items())),
        panels=dict(sorted(panels.items())),
    )
