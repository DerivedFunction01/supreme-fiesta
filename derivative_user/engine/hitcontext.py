"""Hit-context return: per hit, its prose unit and matched span.
A leaf fired over local bodies returns, per hit: the document,
the prose unit that received it, and every leg's bound tokens;
sentences follow spans.cut_sentences' rule over canonical text."""

from __future__ import annotations

import argparse
import json
import re
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from derivative_user.engine.families import hitcache as compiler
from derivative_user.engine.families.bodyread import html_to_text
from derivative_user.engine.families.spans import cut_sentences
from derivative_user.foundation.atomic import write_text_atomic

_TOKEN_RE = re.compile(r"\S+")


@dataclass(frozen=True)
class Chunk:
    """One carried chunk of a chunk-form body; kind names its form."""

    text: str
    kind: str = "text"


@dataclass(frozen=True)
class LegSpan:
    """One leaf's bound tokens inside a hit, offsets per its space."""

    leaf_id: str
    start_tok: int
    end_tok: int
    text: str


@dataclass(frozen=True)
class HitContext:
    """One hit: its document, its prose unit, its legs' spans."""

    doc_id: str
    unit_kind: str
    unit_text: str
    unit_start_tok: int
    unit_end_tok: int
    legs: tuple[LegSpan, ...]
    chunk_kind: str | None = None
    chunk_index: int | None = None
    sentence_index: int | None = None
    sentence_count: int = 1


@dataclass(frozen=True)
class _Segment:
    """A tokenized text space: one body, or one chunk of a body."""

    text: str
    starts: tuple[int, ...]
    ends: tuple[int, ...]

    def token_text(self, start_tok: int, end_tok: int) -> str:
        """The character text a token span covers."""
        return self.text[self.starts[start_tok] : self.ends[end_tok - 1]]


def _segment(text: str) -> _Segment:
    spans = [(m.start(), m.end()) for m in _TOKEN_RE.finditer(text)]
    return _Segment(
        text=text,
        starts=tuple(s for s, _ in spans),
        ends=tuple(e for _, e in spans),
    )


def _leaf_ids(node: Any) -> set[str]:
    """The leaf ids an expression names, over the compiler's AST."""
    if isinstance(node, compiler.Leaf):
        return {node.leaf_id}
    if isinstance(node, compiler.Mix):
        return _leaf_ids(node.root)
    if isinstance(node, compiler.NotUniv):
        return _leaf_ids(node.operand)
    return _leaf_ids(node.left) | _leaf_ids(node.right)


def _leaf_spans(segment: _Segment, pattern: re.Pattern[str]) -> list[tuple[int, int]]:
    """A regex leaf's token spans over one segment, harvest's form."""
    out: list[tuple[int, int]] = []
    for match in pattern.finditer(segment.text):
        if match.start() == match.end():
            continue
        start_tok = bisect_right(segment.ends, match.start())
        end_tok = bisect_left(segment.starts, match.end())
        if start_tok < end_tok:
            out.append((start_tok, end_tok))
    return out


def _evaluate(
    node: Any,
    spans: dict[str, list[tuple[int, int]]],
) -> tuple[bool, list[tuple[tuple[str, int, int], ...]]]:
    """Evaluate one AST over one segment's leaf spans.
    Returns (matched, bound groups) of (leaf_id, start, end)
    spans; mirrors the compiler's NEAR gap rule."""
    if isinstance(node, compiler.Leaf):
        groups = [((node.leaf_id, s, e),) for s, e in spans[node.leaf_id]]
        return bool(groups), groups
    if isinstance(node, compiler.Near):
        left = spans[node.left.leaf_id]
        right = spans[node.right.leaf_id]
        groups = []
        for start_a, end_a in left:
            for start_b, end_b in right:
                gap = max(0, max(start_a, start_b) - min(end_a, end_b))
                if gap <= node.width:
                    groups.append(
                        (
                            (node.left.leaf_id, start_a, end_a),
                            (node.right.leaf_id, start_b, end_b),
                        )
                    )
        return bool(groups), groups
    if isinstance(node, compiler.And):
        hit_l, groups_l = _evaluate(node.left, spans)
        hit_r, groups_r = _evaluate(node.right, spans)
        return hit_l and hit_r, (groups_l + groups_r) if hit_l and hit_r else []
    if isinstance(node, compiler.Or):
        hit_l, groups_l = _evaluate(node.left, spans)
        hit_r, groups_r = _evaluate(node.right, spans)
        return hit_l or hit_r, groups_l + groups_r
    if isinstance(node, compiler.NotDiff):
        hit_l, groups_l = _evaluate(node.left, spans)
        hit_r, _ = _evaluate(node.right, spans)
        return hit_l and not hit_r, groups_l if hit_l and not hit_r else []
    if isinstance(node, compiler.NotUniv):
        hit, _ = _evaluate(node.operand, spans)
        return not hit, []
    if isinstance(node, compiler.Mix):
        return _evaluate(node.root, spans)
    raise TypeError(f"unknown AST node: {node!r}")


def _sentence_ranges(segment: _Segment) -> list[tuple[int, int]]:
    """Sentence token ranges over a segment, cut_sentences' rule."""
    ranges: list[tuple[int, int]] = []
    pos = 0
    for sentence in cut_sentences(segment.text):
        at = segment.text.find(sentence, pos)
        if at < 0:
            break
        start_tok = bisect_left(segment.starts, at)
        end_tok = bisect_left(segment.starts, at + len(sentence))
        ranges.append((start_tok, end_tok))
        pos = at + len(sentence)
    return ranges


def _contexts_for_segment(
    doc_id: str,
    segment: _Segment,
    node: Any,
    patterns: dict[str, re.Pattern[str]],
    *,
    chunk: Chunk | None,
    chunk_index: int | None,
) -> list[HitContext]:
    """Hit contexts for one segment (a whole body or one chunk)."""
    spans = {
        leaf_id: _leaf_spans(segment, pattern) for leaf_id, pattern in patterns.items()
    }
    matched, groups = _evaluate(node, spans)
    if not matched:
        return []
    sentences = None if chunk is not None else _sentence_ranges(segment)
    out: list[HitContext] = []
    for group in groups:
        start = min(s for _, s, _ in group)
        end = max(e for _, _, e in group)
        legs = tuple(
            LegSpan(leaf_id, s, e, segment.token_text(s, e)) for leaf_id, s, e in group
        )
        if chunk is not None:
            out.append(
                HitContext(
                    doc_id=doc_id,
                    unit_kind="chunk",
                    unit_text=segment.text,
                    unit_start_tok=0,
                    unit_end_tok=len(segment.starts),
                    legs=legs,
                    chunk_kind=chunk.kind,
                    chunk_index=chunk_index,
                )
            )
            continue
        assert sentences is not None
        covering = [
            (i, r) for i, r in enumerate(sentences) if r[0] < end and start < r[1]
        ]
        first, last = covering[0], covering[-1]
        unit_start, unit_end = first[1][0], last[1][1]
        out.append(
            HitContext(
                doc_id=doc_id,
                unit_kind="sentence",
                unit_text=segment.token_text(unit_start, unit_end),
                unit_start_tok=unit_start,
                unit_end_tok=unit_end,
                legs=legs,
                sentence_index=first[0],
                sentence_count=last[0] - first[0] + 1,
            )
        )
    return out


def hit_contexts(
    expression: str,
    leaf_patterns: dict[str, str],
    bodies: Any,
) -> list[HitContext]:
    """Fire `expression` over local bodies; return hit contexts.
    Bodies are (doc_id, raw body) or (doc_id, list of Chunk);
    chunk boundaries are hard and a chunk hit's unit is the chunk."""
    node = compiler.parse(expression)
    patterns = {leaf_id: re.compile(regex) for leaf_id, regex in leaf_patterns.items()}
    missing = sorted(_leaf_ids(node) - patterns.keys())
    if missing:
        raise ValueError(f"no pattern for leaf(s): {missing}")
    out: list[HitContext] = []
    for doc_id, body in bodies:
        if isinstance(body, (list, tuple)):
            for index, chunk in enumerate(body):
                segment = _segment(html_to_text(chunk.text))
                out.extend(
                    _contexts_for_segment(
                        doc_id,
                        segment,
                        node,
                        patterns,
                        chunk=chunk,
                        chunk_index=index,
                    )
                )
        else:
            segment = _segment(html_to_text(body))
            out.extend(
                _contexts_for_segment(
                    doc_id,
                    segment,
                    node,
                    patterns,
                    chunk=None,
                    chunk_index=None,
                )
            )
    return out


def _row(context: HitContext) -> dict[str, Any]:
    return {
        "doc_id": context.doc_id,
        "unit_kind": context.unit_kind,
        "chunk_kind": context.chunk_kind,
        "chunk_index": context.chunk_index,
        "sentence_index": context.sentence_index,
        "sentence_count": context.sentence_count,
        "unit_text": context.unit_text,
        "unit_start_tok": context.unit_start_tok,
        "unit_end_tok": context.unit_end_tok,
        "legs": [
            {
                "leaf_id": leg.leaf_id,
                "start_tok": leg.start_tok,
                "end_tok": leg.end_tok,
                "text": leg.text,
            }
            for leg in context.legs
        ],
    }


def main(argv: list[str] | None = None) -> None:
    """CLI: leaf patterns + expression + bodies JSONL in, hits out."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--leaf", action="append", required=True, help="leaf_id=regex, repeatable"
    )
    parser.add_argument("--expression", required=True)
    parser.add_argument(
        "--bodies", required=True, help="JSONL: {doc_id, body} or {doc_id, chunks}"
    )
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    patterns: dict[str, str] = {}
    for item in args.leaf:
        leaf_id, _, regex = item.partition("=")
        patterns[leaf_id] = regex
    bodies: list[tuple[str, Any]] = []
    with Path(args.bodies).open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if "chunks" in row:
                bodies.append(
                    (
                        str(row["doc_id"]),
                        [
                            Chunk(
                                text=str(c["text"]),
                                kind=str(c.get("kind", "text")),
                            )
                            for c in row["chunks"]
                        ],
                    )
                )
            else:
                bodies.append((str(row["doc_id"]), str(row["body"])))
    contexts = hit_contexts(args.expression, patterns, bodies)
    write_text_atomic(
        Path(args.out),
        "".join(json.dumps(_row(c)) + "\n" for c in contexts),
    )
    print(f"{len(contexts)} hit context(s)")


if __name__ == "__main__":
    main()
