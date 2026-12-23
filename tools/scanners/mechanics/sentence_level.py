"""Flags sentence-level machinery and override registries
(11.R10): sentence-unit types, and admission or exemption by
presence under any name. A pricing record whose consumers
validate its entries' pricing content is not an override (11.R11)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

RULE = "sentence-level"

_PATTERNS = [
    (
        re.compile(r"\bsent_fy2\b|\bsent_fy5\b|\bsent_pos\b"),
        "sentence-level/sentence-scope",
    ),
    (
        re.compile(r"\.scope\b"),
        "sentence-level/scope-dispatch",
    ),
    (
        re.compile(r"\bsent_ends\b|SENT_ENDS"),
        "sentence-level/sentence-ends-consumer",
    ),
    (
        re.compile(r"\bsent_neg\b"),
        "sentence-level/sentence-guard",
    ),
    (
        re.compile(
            r"\beval_query_sents\b|\b_tok_sents\b|\b_phrase_sents\b|\b_near_sents\b"
        ),
        "sentence-level/sentence-dispatch",
    ),
    (
        re.compile(r"DERIVATIVE_USER_[A-Z_]*SENT[A-Z_]*"),
        "sentence-level/sentence-toggle",
    ),
]

# The compiler population: the sentence-unit forms of the
# chainspec/compiler surface (CHECKLIST 11.R10, second part).
_COMPILER_PATTERNS = [
    (
        re.compile(
            r"SlotRef\(\s*\"(?:sentences|pm2_yr|prior_year_only|sent_modal_fence)\"\s*\)"
        ),
        "sentence-level/sentence-scope",
    ),
    (
        re.compile(r"\bLevel\.SENTENCE\b"),
        "sentence-level/sentence-slot",
    ),
    (
        re.compile(r"\bsent_slot\s*\("),
        "sentence-level/sentence-slot",
    ),
    (
        re.compile(r"(?:word|phrase|para)_slot\(\s*\"sentences\"\s*\)"),
        "sentence-level/sentence-slot",
    ),
    (
        re.compile(r"\bboundary\b[^=\n]*=\s*\"sentence\""),
        "sentence-level/sentence-boundary",
    ),
    (
        re.compile(r"\bsplit_sentences\b|\bsent_starts\b"),
        "sentence-level/sentence-machinery",
    ),
    (
        re.compile(
            r"\bbuild_fenced_sentence_root\b|\b_same_sent_near\b|\bmatch_sent_tokens\b"
        ),
        "sentence-level/sentence-machinery",
    ),
    (
        re.compile(r"\"sentence-path\""),
        "sentence-level/sentence-kind",
    ),
]

# The registry-override form of the same defect class.
_REGISTRY_PATTERNS = [
    (
        re.compile(
            r"^\s*[A-Z][A-Z0-9_]*?(?:_EXCEPTIONS|_ALLOWLIST|_EXEMPTIONS|_OVERRIDES)\s*="
        ),
        "registry-override/override-registry",
    ),
    (
        re.compile(
            r"getattr\([^)]*\"[A-Z0-9_]*(?:EXCEPTIONS|ALLOWLIST|EXEMPTIONS|OVERRIDES)[A-Z0-9_]*\""
        ),
        "registry-override/tolerance-read",
    ),
    (
        re.compile(r"\blong_exc\b"),
        "registry-override/tolerance-read",
    ),
    (
        re.compile(
            r"^\s*[A-Z][A-Z0-9_]*\s*=\s*(?:frozenset\(\s*)?[\{\(]\s*\"[a-z]+_v\d"
        ),
        "registry-override/presence-table",
    ),
]

_PRODUCTION_PATTERNS = _PATTERNS + _COMPILER_PATTERNS + _REGISTRY_PATTERNS
_BATTERY_PATTERNS = [
    (pattern, rule)
    for pattern, rule in _COMPILER_PATTERNS + _REGISTRY_PATTERNS
    if rule
    in (
        "sentence-level/sentence-kind",
        "registry-override/override-registry",
        "registry-override/tolerance-read",
    )
]


def _scan_path(root: Path, path: Path, patterns, hits: list) -> None:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return
    rel = path.relative_to(root).as_posix()
    for lineno, line in enumerate(text.splitlines(), start=1):
        for pattern, rule in patterns:
            if pattern.search(line):
                hits.append((rel, lineno, rule))


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    base = root / "production"
    if base.is_dir():
        for path in sorted(base.rglob("*.py")):
            _scan_path(root, path, _PRODUCTION_PATTERNS, hits)
    audits = root / "tools" / "scanners" / "audits"
    if audits.is_dir():
        for path in sorted(audits.rglob("*.py")):
            _scan_path(root, path, _REGISTRY_PATTERNS, hits)
    battery = root / "tools" / "battery_gate.py"
    if battery.is_file():
        _scan_path(root, battery, _BATTERY_PATTERNS, hits)
    return hits


_SENTENCE_SCOPES = frozenset({"sent_fy2", "sent_fy5", "sent_pos"})
_SCOPE_LITERAL = _PATTERNS[0][0]


def rule_violations(rule) -> list[tuple[str, str]]:
    """Sentence-level convictions for one rule object presented to
    the core (CHECKLIST 11.R10), under this scanner's class names:
    a sentence scope, guard, or leg-text literal is invalid here."""
    out: list[tuple[str, str]] = []
    scope = getattr(rule, "scope", None)
    if scope in _SENTENCE_SCOPES:
        out.append(
            (
                "sentence-level/sentence-scope",
                f"rule presents sentence scope {scope!r} to the core",
            )
        )
    if getattr(rule, "sent_neg", ()):
        out.append(
            (
                "sentence-level/sentence-guard",
                "rule carries a sentence guard (sent_neg)",
            )
        )
    texts: list[str] = []
    for query in (rule.pos, *rule.neg, *getattr(rule, "local_neg", ())):
        for leg in query.legs:
            for value in (
                getattr(leg, "token", None),
                getattr(leg, "text", None),
                getattr(leg, "left", None),
                getattr(leg, "right", None),
            ):
                if value:
                    texts.append(value)
        texts.extend(query.or_series)
    for text in texts:
        if _SCOPE_LITERAL.search(text):
            out.append(
                (
                    "sentence-level/sentence-scope",
                    f"leg text {text!r} carries a sentence-scope literal",
                )
            )
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="repo root (default: the foundation paths spine root)",
    )
    args = parser.parse_args(argv)
    if args.root is not None:
        root = args.root
    else:
        from derivative_user.foundation.paths import RootPaths

        root = RootPaths.discover().root
    hits = scan(root)
    for rel, lineno, rule in hits:
        print(f"{rule}: {rel}:{lineno}")
    print(f"==> {RULE}: {len(hits)} finding(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
