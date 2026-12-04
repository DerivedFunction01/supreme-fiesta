"""Routing and verification policies.

Client-level policies, mechanized once: the routing bar (a decision
at or above the accept probability is accepted; below it, the spans
route to readers) and the two verification triggers (band sampling
of accepted spans, full verification on disagreement with an
independent detector). Per-programme prices for verification live in
the programme's own register, not here.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

ACCEPT = "accept"
READERS = "readers"


@dataclass(frozen=True, slots=True)
class RoutingPolicy:
    accept_probability: float = 0.80
    band_min_spans: int = 20
    band_fraction: float = 0.25
    full_on_detector_disagreement: bool = True

    def route(self, probability: float) -> str:
        return ACCEPT if probability >= self.accept_probability else READERS

    def band_sample(self, keys: list[str], *, seed: int) -> list[str]:
        """Deterministic band sample of accepted keys to verify."""
        if not keys:
            return []
        count = max(self.band_min_spans, int(len(keys) * self.band_fraction))
        count = min(count, len(keys))
        return sorted(random.Random(seed).sample(sorted(keys), count))

    def needs_full_verification(self, detector_agrees: bool) -> bool:
        return self.full_on_detector_disagreement and not detector_agrees
