"""Corpus tokenization: cleaned text to the schema's token stream.

A document record's sentences are token lists. Sentences split on
sentence-final punctuation followed by whitespace; tokens are word
forms (letters with internal apostrophes or hyphens), numbers
(grouped digits with decimal and percent forms kept whole), and the
currency sign as its own token. Tokens are lowercased; every other
character is a separator. The form is the corpus's own: it produces
the data the schema declares, and no other module tokenizes for the
corpus.
"""

from __future__ import annotations

import re

_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"\u201c])")
TOKEN_RE = re.compile(
    r"[a-z]+(?:['\u2019\-][a-z]+)*|\d[\d,]*(?:\.\d+)?%?|\$|€|£", re.I
)
"""The corpus token form, the pattern's one home: the consumer's
list-entry rendering and its corpus stream registration match
through this compiled pattern, so the token form the schema
declares has exactly one definition."""


def split_sentences(text):
    """The text's sentences, in order, whitespace collapsed."""
    flat = re.sub(r"\s+", " ", text).strip()
    if not flat:
        return []
    return [part.strip() for part in _SENTENCE_RE.split(flat) if part.strip()]


def tokens_of(sentence):
    """One sentence's tokens, lowercased, in order."""
    return [match.group(0).lower() for match in TOKEN_RE.finditer(sentence)]


def tokenize_text(text):
    """Cleaned text to sentences of tokens; empty sentences drop."""
    out = []
    for sentence in split_sentences(text):
        tokens = tokens_of(sentence)
        if tokens:
            out.append(tokens)
    return out
