"""Matching: the word lists over the corpus token stream, one pass,
to hit rows in the hit relation's form. The corpus token stream is
the matcher's one consumed stream; no stage here tokenizes corpus
text or re-splits a sentence."""

from __future__ import annotations

from classifier.querytree import trie as trie_mod
from corpus.producer import tokenize as tokenize_mod

from . import lists as lists_mod

REGEX_WINDOW_MAX = 8

_CORPUS_STREAM_PATTERN = tokenize_mod.TOKEN_RE
"""The corpus stream pattern: the tokenizer module's compiled
token form, the pattern's one home, registered here under the
corpus stream name."""

if "corpus" not in trie_mod.STREAMS:
    trie_mod.STREAMS["corpus"] = _CORPUS_STREAM_PATTERN
    trie_mod.STREAM_TOKENIZERS["corpus"] = (
        lambda text: (
            [m.group(0).lower()
             for m in _CORPUS_STREAM_PATTERN.finditer(text.lower())],
            [(m.start(), m.end())
             for m in _CORPUS_STREAM_PATTERN.finditer(text.lower())],
        )
    )


class CorpusIndex:
    """The per-run document index over corpus records: each document's
    sentences as token lists, in record order, built once. Accessors
    return the stored objects."""

    def __init__(self, records):
        self._records = []
        self._spans = {}
        for record in records:
            sentences = [list(sentence) for sentence in record["sentences"]]
            spans = []
            offset = 0
            for sentence in sentences:
                spans.append((offset, offset + len(sentence)))
                offset += len(sentence)
            self._records.append((record, sentences))
            self._spans[record["filing_key"]] = spans

    @property
    def filing_keys(self):
        return [record["filing_key"] for record, _ in self._records]

    def documents(self):
        """(record, sentences) pairs in corpus order."""
        return list(self._records)

    def sentence_spans(self, filing_key):
        """One document's sentence spans as (start, end) token
        ranges over its concatenated token stream."""
        return list(self._spans[filing_key])


def _regex_hits(entry, tokens):
    """One regex entry's hits over one sentence's tokens, as
    (start, end) token ranges: at each start, the longest window
    within the bound that fullmatches, if any."""
    hits = []
    if len(tokens) == 0:
        return hits
    single = " " not in entry.text and "\\s" not in entry.text
    if single:
        for index, token in enumerate(tokens):
            if entry.pattern.fullmatch(token):
                hits.append((index, index + 1))
        return hits
    for start in range(len(tokens)):
        best = None
        upper = min(len(tokens), start + REGEX_WINDOW_MAX)
        for end in range(start + 1, upper + 1):
            if entry.pattern.fullmatch(" ".join(tokens[start:end])):
                best = (start, end)
        if best is not None:
            hits.append(best)
    return hits


def match_index_with_coverage(index, list_set):
    """Every hit row and per-document coverage row over the index,
    sorted by each relation's sort order."""
    matcher = trie_mod.Matcher("corpus", list_set.trie_patterns())
    by_id = list_set.by_id()
    rows = []
    coverage_rows = []
    for record, sentences in index.documents():
        sentences_read = 0
        for sentence_index, tokens in enumerate(sentences):
            occurrences = {}
            for entry_id, start, _end in matcher.match(tokens):
                occurrences.setdefault(entry_id, []).append(start)
            for entry in list_set.regex_entries():
                for start, _end in _regex_hits(entry, tokens):
                    occurrences.setdefault(entry.entry_id, []).append(start)
            for entry_id, starts in occurrences.items():
                entry = by_id[entry_id]
                rows.append({
                    "filing_key": record["filing_key"],
                    "accession": record["accession"],
                    "cik": record["cik"],
                    "fiscal_year": int(record["fiscal_year"]),
                    "sentence_index": sentence_index,
                    "entry_id": entry_id,
                    "token_positions": sorted(set(starts)),
                    "slot_assignments": list(entry.slot_assignments),
                })
            sentences_read += 1
        fully_read = (
            sentences_read == len(sentences)
            and bool(record.get("fully_read", True))
        )
        coverage_rows.append({
            "filing_key": record["filing_key"],
            "accession": record["accession"],
            "cik": record["cik"],
            "fiscal_year": int(record["fiscal_year"]),
            "fully_read": fully_read,
            "sentence_count": len(sentences),
        })
    rows.sort(key=lambda row: (
        row["filing_key"], row["sentence_index"], row["entry_id"],
    ))
    coverage_rows.sort(key=lambda row: row["filing_key"])
    return rows, coverage_rows


def match_index(index, list_set):
    """Every hit row over the index, in the hit relation's sort
    order (filing_key, sentence_index, entry_id)."""
    return match_index_with_coverage(index, list_set)[0]


def match_records_with_coverage(records, list_set):
    """Every hit row and coverage row over an iterable of corpus
    records: the per-run index built once, then one-pass match."""
    return match_index_with_coverage(CorpusIndex(records), list_set)


def match_records(records, list_set):
    """Every hit row over an iterable of corpus records: the
    per-run index built once, then the one-pass match."""
    return match_index(CorpusIndex(records), list_set)
