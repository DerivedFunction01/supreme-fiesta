"""Prompt assembly from the versioned rules register.

A prompt is assembled from the rules register text (the spec
package's rules register is the source), the named year-end anchor,
and the spans at natural length — spans are never truncated. The
assembly version is recorded on every call, so a decision is
reproducible to (model, assembly version, span set).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

TEMPLATE_VERSION = "1"


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def span_set_sha256(spans: tuple[str, ...]) -> str:
    return _sha256_text(json.dumps(list(spans), ensure_ascii=False))


def assembly_version(rules_text: str) -> str:
    return f"rules-{_sha256_text(rules_text)[:12]}-tmpl-{TEMPLATE_VERSION}"


@dataclass(frozen=True, slots=True)
class AssembledPrompt:
    text: str
    assembly_version: str
    span_set_sha256: str
    anchor: str


def assemble(
    rules_text: str, spans: tuple[str, ...], *, anchor: str
) -> AssembledPrompt:
    """Assemble one decision prompt. Anchor is a named field value
    (for example a fiscal year-end date) injected verbatim."""
    parts = [
        rules_text.strip(),
        "",
        f"Anchor: {anchor}",
        "",
        "Spans:",
    ]
    parts.extend(f"- {span}" for span in spans)
    return AssembledPrompt(
        text="\n".join(parts),
        assembly_version=assembly_version(rules_text),
        span_set_sha256=span_set_sha256(spans),
        anchor=anchor,
    )
