"""Flags a rule sentence restated across tracked documents.

A sentence of MIN_WORDS or more in two tracked documents is a
finding; fenced blocks are not read. Deliberate duplication is
named with its reason in EXCEPTIONS or the carrier-local
restatement_exceptions.json beside this module.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from tools.scanners._common import rel_posix, tracked_or_walked

RULE = "restatement"
MIN_WORDS = 10
EXCEPTIONS: dict[str, str] = {}
LOCAL_EXCEPTIONS = Path("tools/scanners/content/restatement_exceptions.json")

_FENCE_RE = re.compile(r"^```", re.MULTILINE)
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
_WORD_RE = re.compile(r"[^a-z0-9 ]")


def _exceptions(root: Path) -> dict[str, str]:
    merged = dict(EXCEPTIONS)
    companion = root / LOCAL_EXCEPTIONS
    if companion.is_file():
        data = json.loads(companion.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in data.items()
        ):
            raise ValueError(
                f"{LOCAL_EXCEPTIONS}: expected a JSON object of sentence to reason"
            )
        merged.update(data)
    return merged


def _sentences(text: str) -> list[str]:
    kept: list[str] = []
    fenced = False
    for line in text.splitlines():
        if _FENCE_RE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            kept.append(line)
    flat = " ".join(kept)
    sentences: list[str] = []
    for raw in _SENTENCE_RE.split(flat):
        norm = _WORD_RE.sub("", raw.lower())
        norm = re.sub(r"\s+", " ", norm).strip()
        if len(norm.split()) >= MIN_WORDS:
            sentences.append(norm)
    return sentences


def scan(root: Path) -> list[tuple[str, int, str]]:
    exceptions = _exceptions(root)
    homes: dict[str, list[str]] = {}
    for path in tracked_or_walked(root, (".md",)):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for sentence in set(_sentences(text)):
            homes.setdefault(sentence, []).append(rel_posix(root, path))
    hits: list[tuple[str, int, str]] = []
    for sentence, files in sorted(homes.items()):
        if len(files) < 2 or sentence in exceptions:
            continue
        files.sort()
        for extra in files[1:]:
            hits.append((extra, 0, RULE))
    return hits
