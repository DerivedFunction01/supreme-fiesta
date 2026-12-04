"""The provider seam: one protocol, an adapter per provider.

A provider adapter takes a typed request and returns a typed result.
No provider name, endpoint, or key appears outside its adapter; a key
arrives only by resolving the instance's key reference at call time
and is never stored by the client.
"""

from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True, slots=True)
class DecisionRequest:
    provider_model: str
    prompt: str
    span_set_sha256: str


@dataclass(frozen=True, slots=True)
class ProviderResult:
    label: str
    probabilities: dict[str, float]


class Provider(Protocol):
    name: str

    def decide(
        self, instance: object, request: DecisionRequest
    ) -> ProviderResult: ...


def resolve_key_ref(key_ref: str) -> str:
    """Resolve a key reference to its value, at call time only."""
    if key_ref.startswith("env:"):
        name = key_ref[4:]
        value = os.environ.get(name)
        if not value:
            raise RuntimeError(f"key reference names an unset variable: {name}")
        return value
    raise RuntimeError(
        f"key reference scheme needs an injected resolver: {key_ref.split(':')[0]}"
    )


@dataclass
class FakeProvider:
    """Deterministic offline provider for tests and replay checks.

    The label and probabilities derive from the prompt hash, so the
    same (model, assembly, span set) always yields the same decision
    with no network and no state.
    """

    name: str = "fake"
    labels: tuple[str, ...] = ("yes", "no")
    calls: int = field(default=0)

    def decide(self, instance: object, request: DecisionRequest) -> ProviderResult:
        self.calls += 1
        digest = hashlib.sha256(
            f"{request.provider_model}|{request.prompt}".encode()
        ).digest()
        winner = self.labels[digest[0] % len(self.labels)]
        top = 0.55 + (digest[1] % 45) / 100.0
        probabilities = {label: (1.0 - top) for label in self.labels}
        probabilities[winner] = top
        return ProviderResult(label=winner, probabilities=probabilities)


@dataclass
class HttpJsonProvider:
    """Generic JSON-over-HTTP adapter.

    The endpoint is adapter configuration (untracked config supplies
    it per provider name); the request carries the provider model id
    and the assembled prompt, the response is the typed decision
    shape {label, probabilities}.
    """

    name: str
    endpoint: str

    def decide(self, instance: object, request: DecisionRequest) -> ProviderResult:
        key_ref = getattr(instance, "key_ref", "")
        token = resolve_key_ref(key_ref) if key_ref else ""
        body = json.dumps(
            {"model": request.provider_model, "prompt": request.prompt}
        ).encode()
        req = urllib.request.Request(
            self.endpoint,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode())
        return ProviderResult(
            label=str(payload["label"]),
            probabilities={
                str(k): float(v) for k, v in payload["probabilities"].items()
            },
        )
