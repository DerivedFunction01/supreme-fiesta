"""Generation-side validators, ported from gentemplate rev2 (Intent 22): the
modal-bare ban and banned bare phrases over generated narrative prose. Modal-bare
is a violation in an active surface, and anywhere unanchored; a banned bare phrase
is a violation in any surface. FP and non-user surfaces are not active."""

from __future__ import annotations

import re

from derivative_user.apps.generator2.contracts import Specimen

# Ported verbatim from gentemplate rev2 (itself adapted from
# the delta compiler, fiesta_delta_v28/production/build_leaves.py).
BANNED_BARE_PHRASES = (
    "from time to time",
    "may enter",
    "may hold",
    "may use",
    "immaterial",
    "fair value was zero",
    "for trading or speculative purposes",
    "for speculative or trading purposes",
    "not for trading purposes",
    "purchase obligations",
    "cost-plus",
    "escalator clause",
    "accommodate the needs of customers",
)

MODAL_BARE_RE = re.compile(
    r"\b(from time to time|may enter|may hold|may use|might enter|could enter)\b",
    re.I,
)

GEN_CONTEXT_RE = re.compile(
    r"\b(derivative|derivatives|hedg\w*|notional|swap|swaps|forward|forwards"
    r"|future|futures|option|options|collar|collars|swaption|swaptions"
    r"|asc 815|sfas 133|fas 133|sfas 161|fas 161)\b",
    re.I,
)

_SENTENCE_RE = re.compile(r"[^.!?]+[.!?]")


def validate_text(text: str, *, active: bool) -> list[str]:
    """The rev2 checks over one generated narrative: `active` is True where the
    specimen's state proves a position or mention for some class, False for the
    non-position surfaces (FP, non-user, non-use). Returns violations; empty clean."""
    errors: list[str] = []
    lowered = text.lower()
    candidates = [match.group(0) for match in _SENTENCE_RE.finditer(text)]
    candidates.append(text)
    for candidate in candidates:
        stripped = candidate.strip().strip('"').strip().rstrip(".!?").strip()
        if stripped.lower() in BANNED_BARE_PHRASES:
            errors.append(f"banned_bare_phrase:{stripped.lower()}")
            break
    anchored = GEN_CONTEXT_RE.search(lowered) is not None
    for match in MODAL_BARE_RE.finditer(text):
        if active:
            errors.append(f"modal_bare_in_active_surface:{match.group(0).lower()}")
        elif not anchored:
            errors.append(f"modal_bare_unanchored:{match.group(0).lower()}")
    return errors


def validate_specimen(specimen: Specimen) -> list[str]:
    """Validate one specimen under the role its state proves: a specimen is an active
    surface when its state record proves a position or a mention for any class; the
    gen-use truth is a mention-class truth and is active as well."""
    state = specimen.state
    active = (
        any(state.exposure_map.values())
        or state.gen_use is not None
        or any(
            inst.position.value in ("held", "designated", "exited", "mention_only")
            for inst in state.instruments
        )
    )
    return validate_text(specimen.text, active=active)
