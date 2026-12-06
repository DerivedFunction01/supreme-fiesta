"""The query compiler: boolean expressions over cached postings.

Parses the register's boolean expression form and evaluates it as
two-pointer merges over the hit cache's sorted posting lists, so a
compiled expression's cost is O(postings touched), never O(corpus)
and never another fire.

Grammar (operator keywords are uppercase; leaf identifiers keep
their case):

    expr     := or_expr
    or_expr  := and_expr (OR and_expr)*
    and_expr := not_expr (AND not_expr)*
    not_expr := NOT near_expr                  (unary complement)
              | near_expr (NOT near_expr)*     (binary difference)
    near_expr:= atom (NEAR(n) atom)*
    atom     := leaf | '(' expr ')'
    leaf     := [A-Za-z0-9_.-]+ | "'" ... "'"

Precedence: NEAR > NOT > AND > OR; AND/OR/NOT are left-associative.
NEAR operands must be leaf references — NEAR is positional, and only
leaves carry spans. An optional leading MIX prefix states a source
mix (see below).

Provenance: an EFTS posting and a regex posting for the same leaf
are different instruments. Every leaf in one expression must resolve
to the same source unless the expression states MIX; an unstated
mix raises ProvenanceError. Under MIX each leaf's source is read
from the leaves table, and a leaf registered under both sources is
an AmbiguityError. A NEAR whose either operand is EFTS-sourced
raises NearRefusedError — EFTS postings carry no positions, and a
cached NEAR over them would silently degrade to AND.

Cache miss is a named result, never a silent live fire and never a
partial set: evaluation returns EvalResult with documents=None and
missing naming every missing leaf.

NEAR distance: two spans are within width when the gap between them
— max(0, max(start_a, start_b) - min(end_a, end_b)), in token
offsets — is <= width. Overlapping spans have gap 0.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from derivative_user.infra.stores.hitcache import HitCache


class ParseError(ValueError):
    """The expression does not follow the register grammar."""


class ProvenanceError(ValueError):
    """The expression mixes sources without stating MIX."""


class AmbiguityError(ValueError):
    """Under MIX, a leaf is registered under both sources."""


class NearRefusedError(ValueError):
    """A NEAR operand is EFTS-sourced; EFTS postings carry no
    positions, so the NEAR is refused rather than degraded to AND."""


# -- AST ----------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Leaf:
    leaf_id: str


@dataclass(frozen=True, slots=True)
class And:
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class Or:
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class NotDiff:
    """Binary NOT: left minus right."""

    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class NotUniv:
    """Unary NOT: the snapshot universe minus the operand."""

    operand: Node


@dataclass(frozen=True, slots=True)
class Near:
    left: Node
    right: Node
    width: int


@dataclass(frozen=True, slots=True)
class Mix:
    """The stated source mix: wraps the root of a MIX expression."""

    root: Node


Node = Leaf | And | Or | NotDiff | NotUniv | Near | Mix


@dataclass(frozen=True, slots=True)
class EvalResult:
    documents: frozenset[str] | None
    missing: tuple[str, ...]
    source: str


# -- Parser -------------------------------------------------------------

_TOKEN_RE = re.compile(
    r"\s*(?:"
    r"(?P<lparen>\()|(?P<rparen>\))"
    r"|NEAR\((?P<width>\d+)\)"
    r"|'(?P<quoted>[^']*)'"
    r"|(?P<word>[A-Za-z0-9_.\-]+)"
    r")"
)
_OPERATORS = ("AND", "OR", "NOT")


@dataclass(frozen=True, slots=True)
class _Token:
    kind: str  # leaf, and, or, not, near, lparen, rparen
    value: str = ""
    width: int = 0


def _tokenize(expression: str) -> list[_Token]:
    tokens: list[_Token] = []
    pos = 0
    while pos < len(expression):
        match = _TOKEN_RE.match(expression, pos)
        if match is None:
            if expression[pos:].strip() == "":
                break
            raise ParseError(f"cannot tokenize at {expression[pos:]!r}")
        pos = match.end()
        if match.group("lparen"):
            tokens.append(_Token("lparen"))
        elif match.group("rparen"):
            tokens.append(_Token("rparen"))
        elif match.group("width") is not None:
            tokens.append(_Token("near", width=int(match.group("width"))))
        elif match.group("quoted") is not None:
            tokens.append(_Token("leaf", match.group("quoted")))
        else:
            word = match.group("word")
            if word in _OPERATORS:
                tokens.append(_Token(word.lower()))
            else:
                tokens.append(_Token("leaf", word))
    return tokens


class _Parser:
    def __init__(self, tokens: list[_Token]) -> None:
        self._tokens = tokens
        self._pos = 0

    def _peek(self) -> _Token | None:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _next(self) -> _Token:
        token = self._peek()
        if token is None:
            raise ParseError("unexpected end of expression")
        self._pos += 1
        return token

    def parse(self) -> Node:
        node = self._parse_or()
        if self._peek() is not None:
            raise ParseError(f"trailing input: {self._peek()!r}")
        return node

    def _parse_or(self) -> Node:
        node = self._parse_and()
        while (token := self._peek()) is not None and token.kind == "or":
            self._next()
            node = Or(node, self._parse_and())
        return node

    def _parse_and(self) -> Node:
        node = self._parse_not()
        while (token := self._peek()) is not None and token.kind == "and":
            self._next()
            node = And(node, self._parse_not())
        return node

    def _parse_not(self) -> Node:
        token = self._peek()
        if token is not None and token.kind == "not":
            self._next()
            node: Node = NotUniv(self._parse_near())
        else:
            node = self._parse_near()
        while (token := self._peek()) is not None and token.kind == "not":
            self._next()
            node = NotDiff(node, self._parse_near())
        return node

    def _parse_near(self) -> Node:
        node = self._parse_atom()
        while (token := self._peek()) is not None and token.kind == "near":
            self._next()
            right = self._parse_atom()
            if not isinstance(node, Leaf) or not isinstance(right, Leaf):
                raise ParseError("NEAR operands must be leaf references")
            node = Near(node, right, token.width)
        return node

    def _parse_atom(self) -> Node:
        token = self._next()
        if token.kind == "leaf":
            return Leaf(token.value)
        if token.kind == "lparen":
            node = self._parse_or()
            closing = self._next()
            if closing.kind != "rparen":
                raise ParseError("expected closing parenthesis")
            return node
        raise ParseError(f"unexpected token: {token!r}")


def parse(expression: str) -> Node:
    """Parse an expression string to its AST. A leading MIX prefix
    (a bare MIX token) wraps the root in a Mix node."""
    tokens = _tokenize(expression)
    if not tokens:
        raise ParseError("empty expression")
    mix = False
    if (
        tokens[0].kind == "leaf"
        and tokens[0].value == "MIX"
        and len(tokens) > 1
        and tokens[1].kind in ("leaf", "lparen", "not")
    ):
        mix = True
        tokens = tokens[1:]
    root = _Parser(tokens).parse()
    return Mix(root) if mix else root


# -- Two-pointer merges over sorted doc lists ---------------------------


def _intersect(a: list[str], b: list[str]) -> list[str]:
    out: list[str] = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            out.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return out


def _union(a: list[str], b: list[str]) -> list[str]:
    out: list[str] = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            out.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out.extend(a[i:])
    out.extend(b[j:])
    return out


def _difference(a: list[str], b: list[str]) -> list[str]:
    out: list[str] = []
    i = j = 0
    while i < len(a):
        while j < len(b) and b[j] < a[i]:
            j += 1
        if j >= len(b) or b[j] != a[i]:
            out.append(a[i])
        i += 1
    return out


def _spans_by_doc(
    spans: list[tuple[str, int, int]],
) -> dict[str, list[tuple[int, int]]]:
    grouped: dict[str, list[tuple[int, int]]] = {}
    for doc_id, start, end in spans:
        grouped.setdefault(doc_id, []).append((start, end))
    return grouped


def _within_width(
    a: list[tuple[int, int]], b: list[tuple[int, int]], width: int
) -> bool:
    i = j = 0
    while i < len(a) and j < len(b):
        start_a, end_a = a[i]
        start_b, end_b = b[j]
        gap = max(0, max(start_a, start_b) - min(end_a, end_b))
        if gap <= width:
            return True
        if end_a <= end_b:
            i += 1
        else:
            j += 1
    return False


# -- Evaluation ----------------------------------------------------------


def _leaves_of(node: Node) -> list[str]:
    found: list[str] = []

    def walk(current: Node) -> None:
        if isinstance(current, Leaf):
            if current.leaf_id not in found:
                found.append(current.leaf_id)
        elif isinstance(current, Mix):
            walk(current.root)
        elif isinstance(current, NotUniv):
            walk(current.operand)
        elif isinstance(current, (And, Or, NotDiff, Near)):
            walk(current.left)
            walk(current.right)

    walk(node)
    return found


def _near_nodes(node: Node) -> list[Near]:
    found: list[Near] = []

    def walk(current: Node) -> None:
        if isinstance(current, Near):
            found.append(current)
            walk(current.left)
            walk(current.right)
        elif isinstance(current, Mix):
            walk(current.root)
        elif isinstance(current, NotUniv):
            walk(current.operand)
        elif isinstance(current, (And, Or, NotDiff)):
            walk(current.left)
            walk(current.right)

    walk(node)
    return found


def evaluate(
    cache: HitCache,
    expression_or_ast: str | Node,
    *,
    source: str,
    snapshot_id: str,
    filters: Mapping[str, Any] | None = None,
) -> EvalResult:
    """Evaluate an expression (string or parsed AST) over the cache.

    `source` names the source the expression runs against; under a
    stated MIX each leaf's source is read from the leaves table
    instead. `filters` predicates are pushed down to every leaf's
    posting fetch. A cache miss on any leaf returns documents=None
    with missing naming every missing leaf.
    """
    ast = (
        parse(expression_or_ast)
        if isinstance(expression_or_ast, str)
        else (expression_or_ast)
    )
    mix = isinstance(ast, Mix)
    root = ast.root if mix else ast
    leaf_ids = _leaves_of(root)

    # Provenance: resolve each leaf's source before any fetch.
    resolved: dict[str, str] = {}
    if mix:
        for leaf_id in leaf_ids:
            sources = cache.registered_sources(leaf_id, snapshot_id)
            if len(sources) > 1:
                raise AmbiguityError(
                    f"leaf {leaf_id!r} is registered under both sources "
                    f"{sources}; a MIX expression cannot resolve it"
                )
            if sources:
                resolved[leaf_id] = sources[0]
    else:
        registered: set[str] = set()
        for leaf_id in leaf_ids:
            registered.update(cache.registered_sources(leaf_id, snapshot_id))
        if len(registered) > 1:
            raise ProvenanceError(
                f"expression leaves span sources {sorted(registered)} "
                "but the expression does not state MIX"
            )
        for leaf_id in leaf_ids:
            resolved[leaf_id] = source

    # NEAR over an EFTS-sourced operand is refused, never degraded.
    for near in _near_nodes(root):
        for operand in (near.left, near.right):
            if isinstance(operand, Leaf) and resolved.get(operand.leaf_id) == "efts":
                raise NearRefusedError(
                    f"NEAR operand {operand.leaf_id!r} is EFTS-sourced; "
                    "EFTS postings carry no positions"
                )

    missing = tuple(
        leaf_id
        for leaf_id in leaf_ids
        if leaf_id not in resolved
        or cache.leaf_status(leaf_id, resolved[leaf_id], snapshot_id) is None
    )
    result_source = "mix" if mix else source
    if missing:
        return EvalResult(documents=None, missing=missing, source=result_source)

    doc_lists: dict[str, list[str]] = {}

    def leaf_docs(leaf_id: str) -> list[str]:
        if leaf_id not in doc_lists:
            rows = cache.fetch_postings(
                leaf_id, resolved[leaf_id], snapshot_id, filters
            )
            doc_lists[leaf_id] = [str(row["doc_id"]) for row in rows]
        return doc_lists[leaf_id]

    def run(node: Node) -> list[str]:
        if isinstance(node, Leaf):
            return leaf_docs(node.leaf_id)
        if isinstance(node, And):
            return _intersect(run(node.left), run(node.right))
        if isinstance(node, Or):
            return _union(run(node.left), run(node.right))
        if isinstance(node, NotDiff):
            return _difference(run(node.left), run(node.right))
        if isinstance(node, NotUniv):
            return _difference(cache.universe(snapshot_id), run(node.operand))
        if isinstance(node, Near):
            if not isinstance(node.left, Leaf) or not isinstance(node.right, Leaf):
                raise TypeError("NEAR operands must be leaf references")
            left = _spans_by_doc(
                cache.fetch_spans(
                    node.left.leaf_id, resolved[node.left.leaf_id], snapshot_id
                )
            )
            right = _spans_by_doc(
                cache.fetch_spans(
                    node.right.leaf_id, resolved[node.right.leaf_id], snapshot_id
                )
            )
            return sorted(
                doc_id
                for doc_id in left.keys() & right.keys()
                if _within_width(left[doc_id], right[doc_id], node.width)
            )
        raise TypeError(f"unknown AST node: {node!r}")

    documents = run(root)
    return EvalResult(documents=frozenset(documents), missing=(), source=result_source)


def project_keys(
    documents: frozenset[str] | set[str] | list[str],
    key_map: Mapping[str, tuple[Any, Any]],
) -> tuple[set[tuple[Any, Any]], int]:
    """Project a document set to (cik, fiscal_year) keys through a
    caller-supplied doc_id -> (cik, fiscal_year) map. Documents
    absent from the map are dropped; returns (keys, dropped_count).
    """
    keys: set[tuple[Any, Any]] = set()
    dropped = 0
    for doc_id in documents:
        if doc_id in key_map:
            keys.add(tuple(key_map[doc_id]))
        else:
            dropped += 1
    return keys, dropped
