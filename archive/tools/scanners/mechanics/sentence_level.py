"""Flags sentence-level machinery and override registries
(11.R10): sentence-unit types, and admission or exemption by
presence under any name. A pricing record whose consumers
validate its entries' pricing content is not an override (11.R11)."""

from __future__ import annotations

import argparse
import ast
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


# The presentation surface (11.R10): a module defining the
# translator class entire admits its shared input handling's
# scope and guard reads as parsing (see the function below).
_TRANSLATOR_CLASS = "PseudoSentenceTranslator"
_EMISSION_PATHS = frozenset({"translate", "translate_to_rule"})
_BACKEND_PATHS = frozenset({"compile_index_backend", "evaluate_index"})
_INPUT_READ_RULES = frozenset(
    {"sentence-level/sentence-scope", "sentence-level/sentence-guard"}
)


def _self_calls(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    return {
        node.func.attr
        for node in ast.walk(fn)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "self"
    }


def _presentation_input_lines(text: str) -> frozenset[int]:
    """The presentation surface's admitted input-read lines: its
    shared input handling's spans and its consulted vocabulary's.
    Empty for any module not defining the contract entire."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return frozenset()
    cls = next(
        (
            node
            for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == _TRANSLATOR_CLASS
        ),
        None,
    )
    if cls is None:
        return frozenset()
    methods = {
        node.name: node
        for node in cls.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    if not (_EMISSION_PATHS | _BACKEND_PATHS) <= methods.keys():
        return frozenset()
    emission_calls = set().union(
        *(_self_calls(methods[name]) for name in _EMISSION_PATHS)
    )
    backend_calls = set().union(
        *(_self_calls(methods[name]) for name in _BACKEND_PATHS)
    )
    handlers = (emission_calls & backend_calls) - _EMISSION_PATHS - _BACKEND_PATHS
    lines: set[int] = set()
    consulted: set[str] = set()
    for name in handlers:
        fn = methods.get(name)
        if fn is None:
            continue
        lines.update(range(fn.lineno, (fn.end_lineno or fn.lineno) + 1))
        consulted.update(node.id for node in ast.walk(fn) if isinstance(node, ast.Name))
    for node in tree.body:
        targets: list[str] = []
        if isinstance(node, ast.Assign):
            targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            targets = [node.target.id]
        if any(target in consulted for target in targets):
            lines.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
    return frozenset(lines)


def _scan_path(
    root: Path,
    path: Path,
    patterns,
    hits: list,
    *,
    presentation: bool = False,
) -> None:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return
    admitted = _presentation_input_lines(text) if presentation else frozenset()
    rel = path.relative_to(root).as_posix()
    for lineno, line in enumerate(text.splitlines(), start=1):
        for pattern, rule in patterns:
            if not pattern.search(line):
                continue
            if rule in _INPUT_READ_RULES and lineno in admitted:
                continue
            hits.append((rel, lineno, rule))


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    base = root / "production"
    if base.is_dir():
        for path in sorted(base.rglob("*.py")):
            _scan_path(root, path, _PRODUCTION_PATTERNS, hits, presentation=True)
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
