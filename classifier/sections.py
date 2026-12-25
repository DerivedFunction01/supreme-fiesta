"""Section splitting for one filing's document text.

Restored from archive/production/two_stage_compiler.py —
split_sections_and_blocks and its dependency closure — under
archive/MANIFEST.md's restoration rule, and re-aimed per filing:
the archived splitter parsed a document into its ordered blocks
(paragraphs and table rows); here those blocks are the filing's
section partition, and section_spans locates them in the filing's
token stream as the section spans classifier/SCHEMA.md §2 names
(section_key, start and end token positions, document).

Nothing else of the two-stage compiler returns: Stage A, the span
matcher, and the class disambiguation rules stay archived.
"""

from __future__ import annotations

import html
import re
from html.parser import HTMLParser

_WS_RE = re.compile(r"\s+")
_TAG_RE = re.compile(r"<[^>]+>")
_SEP_CELL_RE = re.compile(r"[-:\s]+")
_SCRIPT_STYLE_RE = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.I | re.S)
_BLOCK_END_RE = re.compile(
    r"</?(?:p|div|tr|br|li|h[1-6]|hr|blockquote)\b[^>]*>", re.I
)


def strip_markup(text: str) -> str:
    """The document text with its HTML/iXBRL markup removed: script
    and style bodies dropped entire, block-level tags turned into
    line breaks, every remaining tag into a space, and character
    entities decoded. The index builder tokenizes this form, so a
    filing's postings, sentence ends, and blocks all derive from
    one markup-free text and no tag name, attribute, taxonomy
    fragment, or entity leftover enters the token stream as a
    spurious token. A text carrying neither '<' nor '&' is
    returned unchanged, so a plain-text filing's build is
    untouched."""
    if "<" not in text and "&" not in text:
        return text
    cleaned = html.unescape(text)
    cleaned = _SCRIPT_STYLE_RE.sub(" ", cleaned)
    cleaned = _BLOCK_END_RE.sub("\n", cleaned)
    return _TAG_RE.sub(" ", cleaned)

SCALE_FACTORS: tuple[tuple[re.Pattern, float], ...] = (
    (re.compile(r"\bin\s+billions\b", re.I), 1e9),
    (re.compile(r"\bin\s+millions\b", re.I), 1e6),
    (re.compile(r"\bin\s+thousands\b", re.I), 1e3),
)

NUM_RE = re.compile(r"^\$?([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)$")
YEAR_RE = re.compile(r"\b(19[89][0-9]|20[0-3][0-9])\b")


def normalize_token(tok: str) -> str:
    t = tok.lower().replace("\u2019", "'").replace("\u2018", "'")
    if t.startswith("$"):
        t = t[1:]
    # Strip possessive 's while keeping core word; keep contraction stem
    if t.endswith("'s") and len(t) > 2:
        t = t[:-2]
    return t


class _HTMLBlockAndTableParser(HTMLParser):
    """Parse HTML into ordered paragraph text chunks and structured <table> matrices (with colspan & rowspan)."""

    _BLOCK_BREAK_TAGS = frozenset(
        {"p", "div", "br", "h1", "h2", "h3", "h4", "h5", "h6", "li", "hr", "blockquote"}
    )

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.events: list[
            tuple[str, object]
        ] = []  # ("text", str) | ("table", List[List[str]])
        self._para_buf: list[str] = []
        self._in_table = 0
        self._in_row = False
        self._in_cell = False
        self._in_skip = 0
        self._cur_table: list[list[str]] = []
        self._cur_row: list[str] = []
        self._cur_cell: list[str] = []
        self._cur_colspan = 1
        self._cur_rowspan = 1
        self._col_idx = 0
        self._pending_rowspans: dict[int, tuple[int, str]] = {}

    def _flush_para(self) -> None:
        if self._para_buf:
            txt = _WS_RE.sub(" ", "".join(self._para_buf)).strip()
            if txt:
                self.events.append(("text", txt))
            self._para_buf = []

    def _consume_pending_rowspans(self, limit_to_existing: bool = True) -> None:
        while self._col_idx in self._pending_rowspans:
            rem, rtxt = self._pending_rowspans[self._col_idx]
            self._cur_row.append(rtxt)
            if rem > 1:
                self._pending_rowspans[self._col_idx] = (rem - 1, rtxt)
            else:
                del self._pending_rowspans[self._col_idx]
            self._col_idx += 1
        if not limit_to_existing and self._pending_rowspans:
            max_c = max(self._pending_rowspans)
            while self._col_idx <= max_c:
                if self._col_idx in self._pending_rowspans:
                    rem, rtxt = self._pending_rowspans[self._col_idx]
                    self._cur_row.append(rtxt)
                    if rem > 1:
                        self._pending_rowspans[self._col_idx] = (rem - 1, rtxt)
                    else:
                        del self._pending_rowspans[self._col_idx]
                else:
                    self._cur_row.append("")
                self._col_idx += 1

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in ("script", "style"):
            self._in_skip += 1
            return
        if self._in_skip:
            return
        if t == "table":
            if self._in_table == 0:
                self._flush_para()
                self._cur_table = []
                self._pending_rowspans = {}
            self._in_table += 1
        elif self._in_table > 0:
            if t == "tr":
                self._in_row = True
                self._cur_row = []
                self._col_idx = 0
            elif t in ("td", "th") and self._in_row:
                self._in_cell = True
                self._cur_cell = []
                cs = 1
                rs = 1
                for k, v in attrs:
                    kl = k.lower()
                    if kl == "colspan" and v:
                        try:
                            cs = max(1, min(32, int(str(v).strip())))
                        except ValueError:
                            cs = 1
                    elif kl == "rowspan" and v:
                        try:
                            rs = max(1, min(32, int(str(v).strip())))
                        except ValueError:
                            rs = 1
                self._cur_colspan = cs
                self._cur_rowspan = rs
            elif t == "br" and self._in_cell:
                self._cur_cell.append(" ")
        else:
            if t in self._BLOCK_BREAK_TAGS:
                self._flush_para()

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style") and self._in_skip > 0:
            self._in_skip -= 1
            return
        if self._in_skip:
            return
        if t == "table" and self._in_table > 0:
            self._in_table -= 1
            if self._in_table == 0:
                if self._in_cell:
                    self._finish_cell()
                if self._in_row:
                    self._consume_pending_rowspans(limit_to_existing=False)
                    if self._cur_row:
                        self._cur_table.append(self._cur_row)
                    self._cur_row = []
                self._in_row = False
                self._pending_rowspans = {}
                if self._cur_table:
                    self.events.append(("table", self._cur_table))
                self._cur_table = []
        elif self._in_table > 0:
            if t in ("td", "th") and self._in_cell:
                self._finish_cell()
            elif t == "tr" and self._in_row:
                if self._in_cell:
                    self._finish_cell()
                self._consume_pending_rowspans(limit_to_existing=False)
                if any(c.strip() for c in self._cur_row):
                    self._cur_table.append(self._cur_row)
                self._cur_row = []
                self._in_row = False
        else:
            if t in self._BLOCK_BREAK_TAGS:
                self._flush_para()

    def _finish_cell(self) -> None:
        self._consume_pending_rowspans(limit_to_existing=True)
        txt = _WS_RE.sub(" ", "".join(self._cur_cell)).strip()
        pad = (
            txt
            if (
                self._cur_colspan > 1
                and YEAR_RE.search(txt)
                and not NUM_RE.match(normalize_token(txt).lstrip("$"))
            )
            else ""
        )
        for k in range(self._cur_colspan):
            val = txt if k == 0 else pad
            self._cur_row.append(val)
            if self._cur_rowspan > 1:
                self._pending_rowspans[self._col_idx] = (self._cur_rowspan - 1, val)
            self._col_idx += 1
        self._cur_cell = []
        self._in_cell = False
        self._cur_colspan = 1
        self._cur_rowspan = 1

    def handle_data(self, data: str) -> None:
        if self._in_skip:
            return
        if self._in_table > 0:
            if self._in_cell:
                self._cur_cell.append(data)
        else:
            self._para_buf.append(data)

    def close(self) -> None:
        super().close()
        self._flush_para()


_TBL_EXHIBIT_RE = re.compile(
    r"\b(?:exhibit\s+no\.?|exhibit\s+index|incorporated\s+by\s+reference)\b", re.I
)
_TBL_EXH_NUM_RE = re.compile(r"^(?:3|4|10|21|23|24|31|32|99|101)\.\d+$")
_TBL_PERIOD_ENDED_RE = re.compile(
    r"\b(?:years?\s+ended|three\s+months\s+ended|twelve\s+months\s+ended|for\s+the\s+(?:year|period)s?\s+ended)\b",
    re.I,
)
_TBL_AS_OF_RE = re.compile(
    r"\b(?:as\s+of|at\s+(?:december|january|february|march|june|september))\b", re.I
)
_TBL_POS_HDR_RE = re.compile(
    r"\b(?:balance\s+sheets?|fair\s+value(?!\s+(?:gains?|loss(?:es)?|changes?))|notional|outstanding|carrying\s+(?:amount|value)|assets|liabilities)\b",
    re.I,
)
_TBL_FLOW_HDR_RE = re.compile(
    r"\b(?:statements?\s+of\s+(?:operations|income|comprehensive\s+income|cash\s+flows)|"
    r"gains?\s*(?:or\s+)?\(?loss(?:es)?\)?|realized|unrealized|amortization|"
    r"reclassified\s+from\s*(?:aoci|accumulated\s+oci))\b",
    re.I,
)


def _header_row_limit(tbl: list[list[str]]) -> int:
    """Return index after all leading header rows (handles >5 header rows)."""
    limit = 0
    for idx, row in enumerate(tbl[:25]):
        non_empty = [c.strip() for c in row if c.strip()]
        if not non_empty:
            limit = idx + 1
            continue
        has_data_num = any(
            NUM_RE.match(normalize_token(c).lstrip("$"))
            and not YEAR_RE.fullmatch(c.strip())
            for c in non_empty
        )
        if has_data_num and idx >= 1:
            break
        limit = idx + 1
    return max(min(len(tbl), 5), limit)


def _extract_table_col_years(tbl: list[list[str]]) -> tuple[dict[int, str], list[str]]:
    col_year_map: dict[int, str] = {}
    hdr_end = _header_row_limit(tbl)
    for row in tbl[:hdr_end]:
        for c_i, cell in enumerate(row):
            yrs = YEAR_RE.findall(cell)
            if yrs:
                col_year_map[c_i] = yrs[-1]
    seen: set[str] = set()
    col_years: list[str] = []
    for c_i in sorted(col_year_map):
        yr = col_year_map[c_i]
        if yr not in seen:
            seen.add(yr)
            col_years.append(yr)
    return col_year_map, col_years



def split_sections_and_blocks(text: str) -> list[dict[str, object]]:
    """
    Parse raw/HTML/Markdown filing text into sections -> paragraphs & table rows,
    parsing actual HTML <table><tr><td>/<th> blocks (with colspan) and Markdown
    pipe tables, inheriting table caption/header scale multipliers and column date headers.
    """
    clean = html.unescape(text)
    blocks: list[dict[str, object]] = []
    cur_scale = 1.0
    cur_col_years: list[str] = []

    if "<table" in clean.lower():
        parser = _HTMLBlockAndTableParser()
        try:
            parser.feed(clean)
            parser.close()
        except Exception:
            parser = None
        if parser is not None and parser.events:
            for kind, payload in parser.events:
                if kind == "text":
                    txt = str(payload)
                    for pat, fac in SCALE_FACTORS:
                        if pat.search(txt):
                            cur_scale = fac
                    blocks.append(
                        {
                            "kind": "paragraph",
                            "text": txt,
                            "scale": cur_scale,
                            "col_years": list(cur_col_years),
                        }
                    )
                elif kind == "table":
                    tbl = payload  # type: ignore[assignment]
                    if not tbl:
                        continue
                    hdr_end = _header_row_limit(tbl)
                    hdr_txt = " ".join(" ".join(r) for r in tbl[:hdr_end])
                    tbl_scale = cur_scale
                    for pat, fac in SCALE_FACTORS:
                        if pat.search(hdr_txt):
                            tbl_scale = fac
                    col_year_map, col_years = _extract_table_col_years(tbl)
                    if col_years:
                        cur_col_years = col_years
                    is_exhibit = bool(_TBL_EXHIBIT_RE.search(hdr_txt)) or (
                        sum(
                            1
                            for r in tbl[:25]
                            if r and _TBL_EXH_NUM_RE.match(r[0].strip())
                        )
                        >= 2
                    )
                    has_pe = bool(_TBL_PERIOD_ENDED_RE.search(hdr_txt))
                    has_ao = bool(_TBL_AS_OF_RE.search(hdr_txt))
                    hdr_flow = (has_pe and not has_ao) or (
                        bool(_TBL_FLOW_HDR_RE.search(hdr_txt))
                        and not bool(_TBL_POS_HDR_RE.search(hdr_txt))
                    )
                    hdr_pos = bool(_TBL_POS_HDR_RE.search(hdr_txt)) and not (
                        has_pe and not has_ao
                    )
                    for row in tbl:
                        if not any(c.strip() for c in row):
                            continue
                        # Skip pure header year rows when emitting data rows
                        row_yrs = [
                            YEAR_RE.search(c).group(1) for c in row if YEAR_RE.search(c)
                        ]
                        if row_yrs and all(
                            not NUM_RE.match(normalize_token(c).lstrip("$"))
                            or YEAR_RE.fullmatch(c.strip())
                            for c in row
                            if c.strip()
                        ):
                            continue
                        row_text = " ".join(c for c in row if c.strip())
                        blocks.append(
                            {
                                "kind": "table_row",
                                "text": row_text,
                                "cells": list(row),
                                "scale": tbl_scale,
                                "col_years": list(col_years),
                                "col_year_map": dict(col_year_map),
                                "hdr_flow": hdr_flow,
                                "hdr_pos": hdr_pos,
                                "is_exhibit": is_exhibit,
                                "hdr_txt": hdr_txt,
                            }
                        )
            return blocks

    lines = clean.splitlines()
    cur_para: list[str] = []

    def flush_para() -> None:
        nonlocal cur_para
        if cur_para:
            joined = " ".join(cur_para).strip()
            if joined:
                blocks.append(
                    {
                        "kind": "paragraph",
                        "text": joined,
                        "scale": cur_scale,
                        "col_years": list(cur_col_years),
                    }
                )
            cur_para = []

    for raw_line in lines:
        line = _TAG_RE.sub(" ", raw_line).strip()
        for pat, fac in SCALE_FACTORS:
            if pat.search(line):
                cur_scale = fac
        if "|" in raw_line and raw_line.strip().startswith("|"):
            flush_para()
            cells = [c.strip() for c in raw_line.strip().strip("|").split("|")]
            if all(_SEP_CELL_RE.fullmatch(c or "-") for c in cells):
                continue
            yrs = [YEAR_RE.search(c).group(1) for c in cells if YEAR_RE.search(c)]
            if (
                yrs
                and len(yrs) >= 1
                and all(
                    not NUM_RE.match(normalize_token(c).lstrip("$"))
                    or YEAR_RE.fullmatch(c.strip())
                    for c in cells
                    if c.strip()
                )
            ):
                cur_col_years = yrs
                continue
            row_text = " ".join(cells)
            col_year_map = {1 + idx: yr for idx, yr in enumerate(cur_col_years)}
            blocks.append(
                {
                    "kind": "table_row",
                    "text": row_text,
                    "cells": cells,
                    "scale": cur_scale,
                    "col_years": list(cur_col_years),
                    "col_year_map": col_year_map,
                    "hdr_flow": False,
                    "hdr_pos": False,
                    "is_exhibit": False,
                    "hdr_txt": "",
                }
            )
        elif not line:
            flush_para()
        else:
            cur_para.append(line)
    flush_para()
    return blocks


# ---------------------------------------------------------------------------
# The per-filing re-aim: blocks as the section partition of the stream
# ---------------------------------------------------------------------------


def _collapse_consecutive(tokens: list[str]) -> list[str]:
    """The token sequence with consecutive duplicates collapsed. The
    HTML table path pads a year cell across its colspan in the block
    text where the stream carries it once; the collapsed sequence is
    the fallback alignment for such a block."""
    out: list[str] = []
    for tok in tokens:
        if not out or out[-1] != tok:
            out.append(tok)
    return out


def _find_subseq(
    tokens: list[str], cand: list[str], start: int, end: int
) -> int | None:
    m = len(cand)
    if m == 0 or m > (end - start):
        return None
    first = cand[0]
    limit = end - m + 1
    pos = start
    while pos < limit:
        try:
            i = tokens.index(first, pos, limit)
        except ValueError:
            return None
        if m == 1 or tokens[i : i + m] == cand:
            return i
        pos = i + 1
    return None


def _match_start(
    tokens: list[str], needle: list[str], start: int
) -> int | None:
    """The first position at or after start where needle occurs as a
    contiguous run of tokens, or None. Uses C-speed list.index for
    exact and duplicate-collapsed needles, then a bounded window for
    leading anchors when inline SGML/HTML tags split a block."""
    n = len(tokens)
    for cand in (needle, _collapse_consecutive(needle)):
        hit = _find_subseq(tokens, cand, start, n)
        if hit is not None:
            return hit
    win_end = min(n, start + 2500)
    for k in (5, 3, 2, 1):
        if len(needle) > k:
            hit = _find_subseq(tokens, needle[:k], start, win_end)
            if hit is not None:
                return hit
    return None


def section_spans(
    blocks: list[dict[str, object]],
    tokens: list[str],
    tokenize,
    document: str,
    stream_offset: int = 0,
) -> list[dict[str, object]]:
    """Locate each block in the document's token stream, in order, and
    return the section partition of classifier/SCHEMA.md §2: one span
    per locatable block, carrying its section_key, its start and end
    token positions in the filing's stream, and the document it
    stands in.

    The spans partition the document's stream range entire: a span
    runs from its block's first token to the next block's first
    token, the first from the document's start and the last to the
    document's end, so tokens the splitter sets aside (a pure
    header-year row) fall inside the neighbouring span's territory
    rather than outside the partition. A block that cannot be
    located in the stream — its tokens split by stripped inline
    SGML/HTML tags beyond the anchor window's repair — is skipped
    rather than raised on, so one damaged block does not fail the
    filing's whole build; a document in which no block locates
    stands as a single whole-document span.
    """
    starts: list[tuple[int, str, bool]] = []
    cursor = 0
    for blk in blocks:
        block_tokens = tokenize(str(blk["text"]))
        if not block_tokens:
            continue
        at = _match_start(tokens, block_tokens, cursor)
        if at is None:
            continue
        raw_kind = str(blk.get("kind", "para"))
        kind = "table" if raw_kind in ("table", "table_row") else "prose"
        is_exhibit = bool(blk.get("is_exhibit", False))
        starts.append((at, kind, is_exhibit))
        cursor = at + 1
    if not starts:
        if not tokens:
            return []
        return [
            {
                "section_key": f"{document}#0",
                "start": stream_offset,
                "end": stream_offset + len(tokens),
                "document": document,
                "kind": "prose",
                "is_exhibit": False,
            }
        ]
    spans: list[dict[str, object]] = []
    for i, (at, kind, is_exhibit) in enumerate(starts):
        begin = 0 if i == 0 else at
        end = starts[i + 1][0] if i + 1 < len(starts) else len(tokens)
        spans.append(
            {
                "section_key": f"{document}#{i}",
                "start": stream_offset + begin,
                "end": stream_offset + end,
                "document": document,
                "kind": kind,
                "is_exhibit": is_exhibit,
            }
        )
    return spans
