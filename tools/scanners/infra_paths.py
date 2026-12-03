"""Flags infrastructure path and home references in tracked text.

Covers absolute home paths, agent-infrastructure directories, harness
and workspace absolute roots, and infrastructure repository names.
Patterns are assembled from fragments so this module does not carry the
literals it hunts.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import scan_patterns

_FRAGMENTS = [
    "/" + "ho" + "me" + r"/[^/\s]+/",
    r"(?:~|\$HOME)/" + "work" + "space" + r"\b",
    "/" + "op" + "t" + "/" + "mu" + "se" + r"\b",
    r"\." + "cla" + "ude" + r"\b",
    "supreme" + "-" + "octo" + "-" + "robot",
    "spec" + "-driven-" + "starter",
    "edgar" + "-sec" + r"\b",
    "/" + "home" + "/" + "ha" + "tch" + r"\b",
]

PATTERNS = [re.compile(f) for f in _FRAGMENTS]
RULE = "infra-paths"


def scan(root: Path) -> list[tuple[str, int, str]]:
    return scan_patterns(root, PATTERNS, RULE)
