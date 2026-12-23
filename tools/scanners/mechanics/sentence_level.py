"""Flags sentence-level evaluation machinery in production/.

Doc-level only (CHECKLIST 11.R10): the convictions target the
enabling code, not rule data alone.
"""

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


def scan(root: Path) -> list[tuple[str, int, str]]:
    base = root / "production"
    hits: list[tuple[str, int, str]] = []
    if not base.is_dir():
        return hits
    for path in sorted(base.rglob("*.py")):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(text.splitlines(), start=1):
            for pattern, rule in _PATTERNS:
                if pattern.search(line):
                    hits.append((rel, lineno, rule))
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
