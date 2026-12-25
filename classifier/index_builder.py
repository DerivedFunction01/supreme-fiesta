"""Build one filing's index: positional postings, sentence ends, and
section spans over the filing's document set alone.

Restored from archive/production/efts_index_builder.py (build_index
and sentence_ends, with the tokenizer they are defined over) under
archive/MANIFEST.md's restoration rule, and re-aimed per filing:
the archived builder wrote one corpus-wide DuckDB over a frame's
documents; here each build is one filing's document set (primary
plus EX-13, per classifier/SCHEMA.md §1), positions are token
ordinals over the whole document set in document order, sentence
ends stand over the same stream, and the section spans come from
the restored splitter (classifier/sections.py). Each document's
text is stripped of its HTML/iXBRL markup first
(classifier/sections.py strip_markup), so the tokens, the
sentence ends, and the blocks all derive from one markup-free
text. The record the
build emits is the per-filing index record of classifier/SCHEMA.md
§2; its canonical form's hash is its content address under the
run's home.

The DuckDB corpus store, the frame declaration, and the cohort
guard do not return: a per-filing build has no cohort to guard.
"""

from __future__ import annotations

import hashlib
import json
from array import array
from pathlib import Path

from classifier.sections import (
    section_spans,
    split_sections_and_blocks,
    strip_markup,
)

BUILDER_VERSION = "index-builder/1"

# Fast ASCII translation table: non-alphanumeric -> space, A-Z -> a-z.
_TRANS_CHARS = []
for _c in range(256):
    _ch = chr(_c)
    if "A" <= _ch <= "Z":
        _TRANS_CHARS.append(_ch.lower())
    elif ("a" <= _ch <= "z") or ("0" <= _ch <= "9"):
        _TRANS_CHARS.append(_ch)
    else:
        _TRANS_CHARS.append(" ")
_ASCII_NORM_TABLE = str.maketrans({chr(i): _TRANS_CHARS[i] for i in range(256)})


def tokenize_alnum(text: str) -> list[str]:
    """Tokenize text into lowercase ASCII alphanumeric tokens without `re`."""
    if not text:
        return []
    if text.isascii():
        return text.translate(_ASCII_NORM_TABLE).split()
    out: list[str] = []
    buf: list[str] = []
    for ch in text:
        o = ord(ch)
        if 65 <= o <= 90:
            buf.append(chr(o + 32))
        elif (97 <= o <= 122) or (48 <= o <= 57):
            buf.append(ch)
        else:
            if buf:
                out.append("".join(buf))
                buf.clear()
    if buf:
        out.append("".join(buf))
    return out


_TERMINATORS = ".!?"


def _is_token_char(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ("0" <= ch <= "9")


def sentence_ends(text: str) -> array:
    """Sentence end positions in token space: entry i is the token count at which
    sentence i ends. A sentence ends at a terminator ('.', '!', '?') followed by
    whitespace or the text's end; the last entry equals len(tokenize_alnum(text))."""
    ends = array("I")
    count = 0
    in_token = False
    last = len(text) - 1
    for i, ch in enumerate(text):
        if _is_token_char(ch):
            in_token = True
            continue
        if in_token:
            count += 1
            in_token = False
        if ch in _TERMINATORS and (i == last or text[i + 1].isspace()):
            if count and (not ends or ends[-1] != count):
                ends.append(count)
    if in_token:
        count += 1
    if count and (not ends or ends[-1] != count):
        ends.append(count)
    return ends


def build_filing_index(
    key: str,
    accession: str,
    documents: list[dict],
) -> dict:
    """Build the per-filing index record of classifier/SCHEMA.md §2
    over one filing's document set. Each document is a dict carrying
    its role ("primary" or "ex13"), its stored name, and its text.
    Positions run over the whole document set in document order;
    each document's sentence ends are offset into the stream, so the
    record's last sentence end is the stream's token count."""
    postings: dict[str, array] = {}
    ends_all = array("I")
    spans_all: list[dict] = []
    doc_records: list[dict] = []
    offset = 0
    for doc in documents:
        text = strip_markup(str(doc["text"]))
        name = str(doc["name"])
        tokens = tokenize_alnum(text)
        for pos, tok in enumerate(tokens):
            postings.setdefault(tok, array("I")).append(offset + pos)
        for end in sentence_ends(text):
            ends_all.append(offset + int(end))
        blocks = split_sections_and_blocks(text)
        spans_all.extend(
            section_spans(blocks, tokens, tokenize_alnum, name, offset)
        )
        doc_records.append(
            {"role": str(doc["role"]), "name": name, "token_count": len(tokens)}
        )
        offset += len(tokens)
    return {
        "key": key,
        "accession": accession,
        "builder_version": BUILDER_VERSION,
        "documents": doc_records,
        "postings": postings,
        "sentence_ends": ends_all,
        "section_spans": spans_all,
    }


def _canonical(record: dict) -> str:
    """The index record's canonical form: the serialization its
    content address hashes and dump_index writes."""
    payload = {
        "key": record["key"],
        "accession": record["accession"],
        "builder_version": record["builder_version"],
        "documents": record["documents"],
        "postings": {
            tok: list(pos)
            for tok, pos in sorted(record["postings"].items())
        },
        "sentence_ends": list(record["sentence_ends"]),
        "section_spans": record["section_spans"],
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def index_address(record: dict) -> str:
    """The record's content address under the run's home
    (classifier/SCHEMA.md §2): the hash of its canonical form."""
    return hashlib.sha256(_canonical(record).encode("utf-8")).hexdigest()


def dump_index(record: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_canonical(record) + "\n", encoding="utf-8")


def load_index(path: Path) -> dict:
    """Read a dumped index record, restoring its position arrays.
    An index built by another builder version is a different record
    (classifier/SCHEMA.md §2) and is refused, never read across
    versions."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload["builder_version"] != BUILDER_VERSION:
        raise ValueError(
            f"index at {path} was built by {payload['builder_version']}, "
            f"not {BUILDER_VERSION}: rebuild it, never read across versions"
        )
    return {
        "key": payload["key"],
        "accession": payload["accession"],
        "builder_version": payload["builder_version"],
        "documents": payload["documents"],
        "postings": {
            tok: array("I", pos) for tok, pos in payload["postings"].items()
        },
        "sentence_ends": array("I", payload["sentence_ends"]),
        "section_spans": payload["section_spans"],
    }
