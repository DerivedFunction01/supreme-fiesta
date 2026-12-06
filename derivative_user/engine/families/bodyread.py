"""The body-read family, on the store seam.

One intent: fetch a body by key from its store and hand it to span
construction. The read goes through the catalog — bounds-pruned,
never a whole-store read.

The family also homes the canonical html_to_text — the one
conversion the bodies relation holds and every consumer reads.
Semantics (settled by the variant census, 2026-12-04): decode UTF-8
with errors="replace"; parse with convert_charrefs on; drop
script/style content; a newline on block-level start tags; all
other character data verbatim; the canonical output is one
whitespace-collapsed line. The collapse=False form is the same
parse without the collapse — the one proven variant behaviour,
kept as a parameter of the one conversion, never a second parser.
A feed failure raises; it never returns an empty body silently.
"""

from __future__ import annotations

from html.parser import HTMLParser

from derivative_user.engine.families.spans import Span, build_spans
from derivative_user.infra.stores.catalog import Catalog

BODIES_RELATION = "bodies"

_BLOCK_TAGS = frozenset(
    {"p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th"}
)
_DROP_TAGS = frozenset({"script", "style"})


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._drop_depth = 0

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in _DROP_TAGS:
            self._drop_depth += 1
        elif tag in _BLOCK_TAGS and self._drop_depth == 0:
            self.parts.append("\n")

    def handle_startendtag(self, tag: str, attrs: list) -> None:
        if tag in _BLOCK_TAGS and self._drop_depth == 0:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in _DROP_TAGS and self._drop_depth > 0:
            self._drop_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._drop_depth == 0:
            self.parts.append(data)


def html_to_text(body: str | bytes, *, collapse: bool = True) -> str:
    """The canonical conversion. Bytes decode as UTF-8 with
    errors="replace". With collapse (the canonical form) the output
    is a single whitespace-collapsed line; without it, the parsed
    parts join verbatim, block-tag newlines preserved."""
    if isinstance(body, bytes):
        text = body.decode("utf-8", errors="replace")
    else:
        text = body
    parser = _TextExtractor()
    parser.feed(text)
    parser.close()
    joined = "".join(parser.parts)
    if collapse:
        return " ".join(joined.split())
    return joined


def read_body(catalog: Catalog, key: str, *, relation: str = BODIES_RELATION) -> str:
    row = catalog.fetch(relation, key)
    if row is None:
        raise KeyError(f"no body under key: {key}")
    return str(row["body"])


def spans_for(
    catalog: Catalog, key: str, *, anchor: str, relation: str = BODIES_RELATION
) -> list[Span]:
    return build_spans(read_body(catalog, key, relation=relation), anchor=anchor)
