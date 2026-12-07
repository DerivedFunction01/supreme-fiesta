"""Shared record forms: provenance, the refusal types, and the one
JSON-loading helper every loader uses (one home per helper).

Refusal is a named result, never a degraded output (spec §6.3).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


class Refusal(Exception):
    """Base for the package's named refusals."""


class UnresolvedReference(Refusal):
    """A slot, family id, array name, entity id, or pattern reference
    that does not resolve."""


class UnattestedCrossing(Refusal):
    """A paradigm form, composition, or compound cell without
    attestation for the requested class x era."""


class UnanchoredComposition(Refusal):
    """A usage realization with no persona exposure anchor (Intent
    14), or a generic term asked to ground a class without class
    context (R-B12)."""


class CategoryMismatch(Refusal):
    """A record whose folder, declared category, and grounds disagree
    (spec §7.5)."""


# Named non-sources (spec §4.5): automated transforms are never an
# intake bridge. clean_terms and plural() are the census §2 specimens.
NON_SOURCES = ("clean_terms", "plural(", "regex-strip", "regex_strip")


@dataclass(frozen=True)
class Provenance:
    """Every record carries {source, evidence}: the source population
    (census S1–S11 id, or the mined-record / register home) and the
    attestation (fixture specimen, mined record id, register rule id,
    or tagger list name)."""

    source: str
    evidence: str

    @classmethod
    def from_dict(cls, raw: dict) -> Provenance:
        source = str(raw.get("source", ""))
        evidence = str(raw.get("evidence", ""))
        if not source or not evidence:
            raise UnattestedCrossing("record provenance must name source and evidence")
        if any(marker in source for marker in NON_SOURCES):
            raise Refusal(
                f"provenance names an automated transform as its "
                f"source ({source!r}): intake is reviewed extraction only"
            )
        return cls(source=source, evidence=evidence)


def load_json(path: Path) -> dict:
    """The one JSON loader. Every data loader reads through here."""
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise Refusal(f"{path}: top-level JSON value must be an object")
    return data
