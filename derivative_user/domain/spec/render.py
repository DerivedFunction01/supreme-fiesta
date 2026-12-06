"""Render the prose spec from the data, and check the agreement.

SPEC.md in this package is a rendering: render_spec() output,
committed. agreement_errors() is the gate check — a SPEC.md that
differs from a fresh render is a defect, and the data wins.
"""

from __future__ import annotations

from pathlib import Path

from derivative_user.domain.spec.data import load_eras, load_flags, load_states

_PKG = Path(__file__).resolve().parent


def render_spec() -> str:
    lines = [
        "# Spec — rendered from data",
        "",
        "This prose is rendered from states.yaml and eras.yaml by",
        "derivative_user/domain/spec/render.py. Do not edit by hand; change the data.",
        "",
        "## States",
        "",
    ]
    for state in load_states():
        terminal = " (terminal)" if state.terminal else ""
        lines.append(f"- {state.id} — {state.label}{terminal}: {state.meaning}")
    lines += ["", "## Flags", ""]
    for flag in load_flags():
        lines.append(f"- {flag.id} — {flag.label}: {flag.meaning}")
    lines += ["", "## Eras", ""]
    for era in load_eras():
        lines.append(
            f"- {era.id} — {era.label}: {era.rule} (parameter: {era.parameter})"
        )
    lines.append("")
    return "\n".join(lines)


def agreement_errors(path: Path | None = None) -> list[str]:
    target = Path(path) if path is not None else _PKG / "SPEC.md"
    if not target.is_file():
        return [f"rendered spec missing: {target.name}"]
    if target.read_text(encoding="utf-8") != render_spec():
        return ["SPEC.md differs from the render of the spec data"]
    return []
