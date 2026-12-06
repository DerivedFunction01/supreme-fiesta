"""The model registry as data.

A model is a configuration entry, never a code path. Candidacy is a
fact of the entry: a model that cannot return typed decisions with
non-degenerate per-type probabilities fails candidacy whatever its
agreement with any reference set.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ModelEntry:
    id: str
    provider_model: str
    tier: str
    cost_per_decision_usd: float
    typed_schema: bool
    per_type_probabilities: bool
    probabilities_degenerate: bool
    candidate: bool


def candidacy_failures(model: ModelEntry) -> list[str]:
    """Why a model may not serve decision calls; empty means it may."""
    failures: list[str] = []
    if not model.candidate:
        failures.append("not marked candidate in the registry")
    if not model.typed_schema:
        failures.append("no typed-schema decision output")
    if not model.per_type_probabilities:
        failures.append("no per-type probability output")
    if model.probabilities_degenerate:
        failures.append("per-type probabilities are degenerate")
    return failures


def is_candidate(model: ModelEntry) -> bool:
    return not candidacy_failures(model)
