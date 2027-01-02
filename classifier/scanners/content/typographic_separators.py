"""Typographic-separators scanner: separation is structural.

Authored documents separate with structure, never with a dash,
middot, or bullet glyph; the same glyphs smuggled as entities
or escapes are the same finding (code in a document is data).
"""

from __future__ import annotations

import re
from pathlib import Path

from classifier.scanners.base import Finding, Scanner
from classifier.scanners.files import EXCLUDED_PREFIXES, MIRROR_TEST_PREFIX, rel
from classifier.scanners.files import walk_tracked
from classifier.scanners.content.living_dates import _mask_doc_lines

# The banned glyphs are built by code point so this module's
# own source never carries one as a literal.
BANNED_GLYPHS = (
    ("em-dash", chr(0x2014)),
    ("en-dash", chr(0x2013)),
    ("middot", chr(0x00B7)),
    ("bullet", chr(0x2022)),
)

_HACK_CODES = "2014|2013|00?b7|2022"
GLYPH_HACKS = (
    ("html-entity", re.compile(r"&(mdash|ndash|middot|bull);", re.I)),
    ("html-entity", re.compile(r"&#(8212|8211|183|8226);", re.I)),
    ("html-entity", re.compile(r"&#x(" + _HACK_CODES + r");", re.I)),
    ("unicode-escape", re.compile(r"\\u(" + _HACK_CODES + r")\b", re.I)),
    ("unicode-escape", re.compile(r"\\u\{(" + _HACK_CODES + r")\}", re.I)),
)


def _population(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in walk_tracked(root, (".md",)):
        relpath = rel(root, path)
        if relpath.startswith(EXCLUDED_PREFIXES):
            continue
        if relpath.startswith(MIRROR_TEST_PREFIX):
            continue
        files.append(path)
    return files


def scan(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in _population(root):
        relpath = rel(root, path)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for lineno, line in enumerate(_mask_doc_lines(text), start=1):
            for name, glyph in BANNED_GLYPHS:
                if glyph in line:
                    findings.append(
                        Finding(
                            scanner="typographic_separators",
                            rule=f"typographic-separators/{name}",
                            path=relpath,
                            line=lineno,
                            message=(
                                f"{name} used as a separator in an "
                                "authored document"
                            ),
                        )
                    )
            for name, pattern in GLYPH_HACKS:
                if pattern.search(line):
                    findings.append(
                        Finding(
                            scanner="typographic_separators",
                            rule=f"typographic-separators/{name}",
                            path=relpath,
                            line=lineno,
                            message=(
                                "separator glyph carried as an entity "
                                "or escape in an authored document"
                            ),
                        )
                    )
    return findings


SCANNER = Scanner(
    name="typographic_separators",
    description="authored documents separate structurally, not by glyph",
    run=scan,
)
