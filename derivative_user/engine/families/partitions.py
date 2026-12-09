"""Stage B ingest: partition span sets over held bodies.

The chain algebra consumes partitions as ordinary span sets —
section, paragraph/table-row, and sentence sets in the same
token offsets the hit cache's leaf spans carry. This module is
where those sets are computed: once, when a body enters the
store, over the body the store holds. Evaluation never comes
here; nothing in the chain evaluator parses text.

The token axis is the store's own: the whitespace-split token
stream of the canonical conversion (`families.bodyread`'s
html_to_text, collapse form) — the same stream
`families.harvest.ingest_regex_leaf` records leaf spans
against. The structural parse below mirrors the canonical
extractor's data rules (script/style content dropped,
character references converted) and the builder verifies its
token stream against the canonical conversion token for
token; a body whose streams diverge is refused with the
divergence named, never partitioned on a misaligned axis.

Structure read from the parse:

- blocks: a span per block-level element (the canonical
  extractor's block tag set; `br` is a line break inside a
  block, never a frame), plus one implicit block for
  character data standing outside any block element (a
  tagless body is one implicit block). Nested blocks nest
  their spans; containment consumers read any container.
- table rows: a span per `tr` element, covering its cells —
  the set a table leg is scoped by, so a joined span that
  crosses a row boundary is contained in no row span.
- sections: a block whose text opens an Item (Item 1,
  Item 7A, ...), the notes-to-financial-statements heading,
  or a numbered Note heading starts a section; the section
  span runs to the next section heading or the body's end.
- furniture: page-number blocks and the table-of-contents
  run (its caption block and the listing blocks after it —
  an item listing in a contents run is furniture, never a
  section heading) land in the furniture set and in no
  section set.
- sentences: `families.spans.cut_sentences` over each
  block's text, mapped back to token offsets inside the
  block — the one sentence-cutting home, reused.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser

from derivative_user.engine.families.bodyread import html_to_text
from derivative_user.engine.families.chainspec import Span
from derivative_user.engine.families.spans import cut_sentences

SECTIONS = "partition:sections"
SECTION_PREFIX = "partition:section:"
PARAGRAPHS = "partition:paragraphs"
TABLE_ROWS = "partition:table_rows"
SENTENCES = "partition:sentences"
FURNITURE = "partition:furniture"

_BLOCK_TAGS = frozenset(
    {"p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th"}
)
_DROP_TAGS = frozenset({"script", "style"})

_PAGE_LINE = re.compile(r"^(page\s+)?\d+\s*(of\s+\d+)?$", re.IGNORECASE)
_TOC_LISTING = re.compile(
    r"^(item\s+\d+[a-z]?|note\s+\d+|part\s+[ivx]+)\b.*\s\d+$", re.IGNORECASE
)
_ITEM_HEAD = re.compile(r"^item\s+(\d+)([a-z]?)\b", re.IGNORECASE)
_NOTES_HEAD = re.compile(
    r"^notes?\s+to\s+(the\s+)?(consolidated\s+)?financial\s+statements\b",
    re.IGNORECASE,
)
_NOTE_HEAD = re.compile(r"^note\s+(\d+)\b", re.IGNORECASE)


class PartitionError(ValueError):
    """A body cannot be partitioned on the store's token axis."""


class _StructureParser(HTMLParser):
    """The canonical extractor's data rules, with block frames.

    Character data accumulates in a buffer flushed at every
    tag event, so a token never spans a tag — exactly the
    canonical stream's property, whose block newlines are
    whitespace on the token axis.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tokens: list[str] = []
        self.blocks: list[tuple[int, int, str]] = []
        self._buffer: list[str] = []
        self._stack: list[list] = []
        self._implicit_start: int | None = None
        self._drop_depth = 0

    def _flush(self) -> None:
        if not self._buffer:
            return
        text = "".join(self._buffer)
        self._buffer = []
        words = text.split()
        if not words:
            return
        if not self._stack and self._implicit_start is None:
            self._implicit_start = len(self.tokens)
        self.tokens.extend(words)

    def _close_implicit(self) -> None:
        if self._implicit_start is not None:
            self.blocks.append((self._implicit_start, len(self.tokens), "body"))
            self._implicit_start = None

    def _close_frame(self, tag: str) -> None:
        for index in range(len(self._stack) - 1, -1, -1):
            if self._stack[index][0] == tag:
                closing = self._stack[index:]
                del self._stack[index:]
                for frame_tag, start in reversed(closing):
                    if len(self.tokens) > start:
                        self.blocks.append((start, len(self.tokens), frame_tag))
                return

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in _DROP_TAGS:
            self._drop_depth += 1
            return
        if self._drop_depth:
            return
        self._flush()
        if tag == "br":
            return
        if tag in _BLOCK_TAGS:
            self._close_implicit()
            self._stack.append([tag, len(self.tokens)])

    def handle_startendtag(self, tag: str, attrs: list) -> None:
        if self._drop_depth or tag in _DROP_TAGS:
            return
        self._flush()

    def handle_endtag(self, tag: str) -> None:
        if tag in _DROP_TAGS:
            if self._drop_depth > 0:
                self._drop_depth -= 1
            return
        if self._drop_depth:
            return
        self._flush()
        if tag in _BLOCK_TAGS:
            self._close_frame(tag)

    def handle_data(self, data: str) -> None:
        if self._drop_depth == 0:
            self._buffer.append(data)

    def finish(self) -> None:
        self._flush()
        while self._stack:
            tag, start = self._stack.pop()
            if len(self.tokens) > start:
                self.blocks.append((start, len(self.tokens), tag))
        self._close_implicit()
        self.blocks.sort()


def _section_label(text: str) -> str | None:
    if _NOTES_HEAD.match(text):
        return "notes"
    item = _ITEM_HEAD.match(text)
    if item:
        return f"item-{item.group(1)}{item.group(2).lower()}"
    note = _NOTE_HEAD.match(text)
    if note:
        return f"note-{note.group(1)}"
    return None


def _toc_region(blocks: list[tuple[int, int, str]], texts: list[str]) -> set[int]:
    """The furniture indexes of the table-of-contents run: its
    caption block and the listing blocks following it, or a
    leading run of two or more listing blocks."""
    furniture: set[int] = set()
    start: int | None = None
    for index, text in enumerate(texts):
        if text.casefold().startswith("table of contents"):
            start = index
            break
    if start is None:
        if (
            len(texts) >= 2
            and _TOC_LISTING.match(texts[0])
            and _TOC_LISTING.match(texts[1])
        ):
            start = 0
        else:
            return furniture
    furniture.add(start)
    for index in range(start + 1, len(blocks)):
        if _TOC_LISTING.match(texts[index]):
            furniture.add(index)
        else:
            break
    return furniture


def build_partitions(doc_id: str, raw_body: str) -> dict[str, frozenset[Span]]:
    """One body's partition sets, keyed by set name. The token
    stream is verified against the canonical conversion before
    any set is built; a divergence refuses the body."""
    parser = _StructureParser()
    parser.feed(raw_body)
    parser.close()
    parser.finish()
    canonical = html_to_text(raw_body).split()
    if parser.tokens != canonical:
        raise PartitionError(
            f"body {doc_id!r}: the structural token stream diverges "
            "from the canonical conversion's stream; partition sets "
            "are not built on a misaligned axis"
        )
    tokens = parser.tokens
    blocks = parser.blocks
    texts = [" ".join(tokens[start:end]) for start, end, _ in blocks]
    total = len(tokens)

    sets: dict[str, set[Span]] = {}

    def add(name: str, start: int, end: int) -> None:
        if end > start:
            sets.setdefault(name, set()).add((doc_id, start, end))

    toc = _toc_region(blocks, texts)
    furniture = set(toc)
    for index, text in enumerate(texts):
        if _PAGE_LINE.match(text):
            furniture.add(index)
    for index in furniture:
        start, end, _ = blocks[index]
        add(FURNITURE, start, end)

    headings: list[tuple[int, str]] = []
    for index, text in enumerate(texts):
        if index in furniture:
            continue
        label = _section_label(text)
        if label is not None:
            headings.append((index, label))
    for position, (index, label) in enumerate(headings):
        start = blocks[index][0]
        end = (
            blocks[headings[position + 1][0]][0]
            if position + 1 < len(headings)
            else total
        )
        add(SECTIONS, start, end)
        add(f"{SECTION_PREFIX}{label}", start, end)

    for (start, end, tag), text in zip(blocks, texts, strict=True):
        add(PARAGRAPHS, start, end)
        if tag == "tr":
            add(TABLE_ROWS, start, end)
        offset = start
        for sentence in cut_sentences(text):
            width = len(sentence.split())
            if width:
                add(SENTENCES, offset, offset + width)
                offset += width
        if offset != end:
            raise PartitionError(
                f"body {doc_id!r}: sentence cutting over block "
                f"{(start, end)!r} accounts for {offset - start} of "
                f"{end - start} tokens; the partition is refused "
                "rather than emitted misaligned"
            )
    return {name: frozenset(spans) for name, spans in sets.items()}


class PartitionIndex:
    """The store's partition sets, accumulated at ingest: one
    body's sets land under its doc id, and a chain's declared
    partition set is the union over the indexed bodies."""

    def __init__(self) -> None:
        self._by_doc: dict[str, dict[str, frozenset[Span]]] = {}

    def add(self, doc_id: str, raw_body: str) -> None:
        self._by_doc[doc_id] = build_partitions(doc_id, raw_body)

    def __contains__(self, doc_id: str) -> bool:
        return doc_id in self._by_doc

    def names(self) -> tuple[str, ...]:
        found: set[str] = set()
        for sets in self._by_doc.values():
            found.update(sets)
        return tuple(sorted(found))

    def sets(
        self, name: str, doc_ids: frozenset[str] | None = None
    ) -> frozenset[Span] | None:
        """The named set over the indexed bodies (or the given
        documents), or None when no indexed body carries it —
        a miss the caller names, never a silent empty."""
        found: set[Span] = set()
        carried = False
        for doc_id, sets in self._by_doc.items():
            if doc_ids is not None and doc_id not in doc_ids:
                continue
            if name in sets:
                carried = True
                found.update(sets[name])
        return frozenset(found) if carried else None
