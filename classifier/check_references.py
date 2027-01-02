"""Reference-resolution check: a schedules or payload surface's
path, module, and declared-anchor references resolve into the
repo, the docs' file links resolve, and a serial declaration
without an exception record convicts."""

from __future__ import annotations

import json
import re
from pathlib import Path

HOME = Path(__file__).resolve().parent
ROOT = HOME.parent

_ANCHOR = re.compile(r"\b[A-Z][A-Z0-9_]{3,}\b")
_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
_MODULE = re.compile(r"python3?\s+-m\s+([\w.]+)")


def _strings(value: object) -> list[str]:
    out: list[str] = []
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for item in value.values():
            out += _strings(item)
    elif isinstance(value, list):
        for item in value:
            out += _strings(item)
    return out


def _docs_corpus(root: Path) -> str:
    parts = []
    for base in (root / "docs", root / "classifier"):
        for path in sorted(base.glob("*.md")):
            parts.append(path.read_text(encoding="utf-8"))
    return "\n".join(parts)


def check_references(root: Path = ROOT) -> list[str]:
    problems: list[str] = []
    surfaces = sorted((root / "classifier").glob("*ladder*.json")) + \
        sorted((root / "classifier").glob("*payload*.json")) + \
        sorted(root.glob("*payload*.json"))
    corpus = None
    for surface_path in surfaces:
        try:
            surface = json.loads(surface_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            problems.append(f"{surface_path.name}: cannot be read: {exc}")
            continue
        label = surface_path.name
        for text in _strings(surface):
            for module in _MODULE.findall(text):
                module_path = root / (module.replace(".", "/") + ".py")
                if not module_path.is_file():
                    problems.append(
                        f"{label}: module reference {module} "
                        "resolves to no file"
                    )
            candidate = text.strip()
            if (
                "/" in candidate
                and " " not in candidate
                and candidate.endswith((".py", ".md", ".json", ".jsonl"))
                and not candidate.startswith(("http://", "https://"))
            ):
                if not (root / candidate).exists():
                    problems.append(
                        f"{label}: path reference {candidate} "
                        "resolves to nothing"
                    )
        def _anchors(value: object, key: str = "") -> None:
            nonlocal corpus
            if isinstance(value, dict):
                for k, v in value.items():
                    _anchors(v, k)
            elif isinstance(value, list):
                for v in value:
                    _anchors(v, key)
            elif isinstance(value, str) and "anchor" in key:
                if corpus is None:
                    corpus = _docs_corpus(root)
                for token in _ANCHOR.findall(value):
                    if token not in corpus:
                        problems.append(
                            f"{label}: declared anchor {token} "
                            "resolves to no repo text"
                        )

        _anchors(surface)
        serial_named = any(
            "serial" in text.lower() for text in _strings(surface)
        )
        exception_recorded = any(
            "exception" in key.lower()
            and bool(value)
            for key, value in (
                surface.items() if isinstance(surface, dict) else []
            )
        )
        if serial_named and not exception_recorded:
            problems.append(
                f"{label}: a serial mode is declared with no "
                "exception record; serial stands only as a named, "
                "recorded exception"
            )
    for base in (root / "docs", root / "classifier"):
        for md in sorted(base.glob("*.md")):
            for match in _LINK.finditer(md.read_text(encoding="utf-8")):
                target = match.group(1).split("#")[0].strip()
                if not target or target.startswith(
                    ("http://", "https://", "mailto:")
                ):
                    continue
                if not (md.parent / target).resolve().exists():
                    problems.append(
                        f"{md.name}: link target {target} "
                        "resolves to nothing"
                    )
    return problems
