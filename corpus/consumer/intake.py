"""Engine intake over the corpus: records, and the slice export.
documents() yields the schema's document records as they stand;
slice_rows() is an export only, for stages outside the re-formed
engine. No re-formed surface reads it."""

from __future__ import annotations


def documents(corpus):
    """The corpus's document records, in order."""
    yield from corpus.records()


def text_of(record):
    """A record's text: its sentences joined in order."""
    return " ".join(" ".join(sentence) for sentence in record["sentences"])


def slice_rows(corpus):
    """The standing slice form over the corpus: doc, year, text."""
    for record in corpus.records():
        yield {
            "doc": record["filing_key"],
            "year": record["fiscal_year"],
            "text": text_of(record),
        }
