"""Controls for the querytree one-pass matcher core.

Fixtures are fictional and minimal: each string or pattern set
is the smallest that decides the claim its test names.
"""
import re

from classifier.querytree import anchors as anchors_mod
from classifier.querytree import derive as derive_mod
from classifier.querytree import patterns as patterns_mod
from classifier.querytree import screen as screen_mod
from classifier.querytree import trie as trie_mod

STREAM_TOKENIZERS = {
    "anchors": anchors_mod.tokens,
    "screen": screen_mod._tokens,
    "derive": derive_mod.tokens,
}

# The smallest string on which the three streams disagree.
ADVERSARIAL = "Don't ship 2fast or Fast2, O'Brien said"


def test_tokenize_parity_per_stream_on_adversarial_strings():
    strings = [ADVERSARIAL, "rock'n'roll 99 Luftballons x9y", ""]
    for stream, standing in STREAM_TOKENIZERS.items():
        for text in strings:
            toks, _offsets = trie_mod.tokenize(stream, text)
            assert toks == standing(text), (stream, text)


def test_tokenize_parity_for_derive_against_its_standing_form():
    # The derive stream's standing form, stated inline so the
    # control survives the extraction it also covers.
    for text in (ADVERSARIAL, "abc123 def45", ""):
        toks, _offsets = trie_mod.tokenize("derive", text)
        assert toks == re.findall(r"[a-z]+", text.lower())


def test_streams_still_disagree_where_they_stood():
    toks, _ = trie_mod.tokenize("anchors", ADVERSARIAL)
    assert "don't" in toks and "2" in toks and "fast" in toks
    toks, _ = trie_mod.tokenize("screen", ADVERSARIAL)
    assert "don" in toks and "2fast" in toks and "fast2" in toks
    toks, _ = trie_mod.tokenize("derive", ADVERSARIAL)
    assert "don" in toks and "fast" in toks and "2fast" not in toks


def test_offsets_slice_back_to_their_tokens():
    for stream in STREAM_TOKENIZERS:
        for text in (ADVERSARIAL, "One. Two 2fast!", ""):
            toks, offsets = trie_mod.tokenize(stream, text)
            assert len(toks) == len(offsets)
            for tok, (start, end) in zip(toks, offsets):
                assert text[start:end].lower() == tok, (
                    stream, text, tok, start, end)


def _matcher():
    return trie_mod.Matcher("screen", {
        "ab": ("alpha", "beta"),
        "bc": ("beta", "gamma"),
        "abc": ("alpha", "beta", "gamma"),
        "a": ("alpha",),
    })


def test_matcher_overlapping_and_prefix_hits_in_stated_order():
    # End ascending, then start ascending.
    hits = _matcher().match(["alpha", "beta", "gamma"])
    assert hits == [("a", 0, 1), ("ab", 0, 2),
                    ("abc", 0, 3), ("bc", 1, 3)]


def test_matcher_repeated_pattern_and_patterns_at_both_ends():
    matcher = trie_mod.Matcher("screen", {"ab": ("alpha", "beta")})
    hits = matcher.match(["alpha", "beta", "alpha", "beta"])
    assert hits == [("ab", 0, 2), ("ab", 2, 4)]


def test_matcher_hit_order_is_deterministic_across_calls():
    matcher = _matcher()
    toks = ["alpha", "beta", "gamma", "alpha", "beta"]
    assert matcher.match(toks) == matcher.match(list(toks))


def test_matcher_from_texts_uses_the_stream_tokenizer():
    matcher = trie_mod.Matcher.from_texts(
        "anchors", {"dont": "Don't stop", "num": "42"})
    assert matcher.match(["don't", "stop", "42"]) == [
        ("dont", 0, 2), ("num", 2, 3)]


def test_matcher_refuses_an_empty_pattern():
    refused = False
    try:
        trie_mod.Matcher("screen", {"empty": ()})
    except trie_mod.EmptyPatternError:
        refused = True
    assert refused


def test_document_index_spans_tokens_and_sentences():
    bodies = [
        ("d1", "One ships fast. Two ships 2fast! Three?"),
        ("d2", "Solo sentence, no terminator"),
    ]
    index = trie_mod.DocumentIndex(bodies, {"screen", "anchors"})
    assert index.doc_ids == ["d1", "d2"]
    for doc_id, body in bodies:
        assert index.body(doc_id) == body
        assert index.sentence_spans(doc_id) == \
            patterns_mod.sentence_spans(body)
        assert index.sentences(doc_id) == \
            [body[a:b] for a, b in patterns_mod.sentence_spans(body)]
        for stream in ("screen", "anchors"):
            toks, offsets = trie_mod.tokenize(stream, body)
            assert index.tokens(doc_id, stream) == toks
            assert index.offsets(doc_id, stream) == offsets


def test_document_index_reads_are_consistent_across_reads():
    index = trie_mod.DocumentIndex(
        [("d1", "One. Two.")], {"derive"})
    first = (index.tokens("d1", "derive"),
             index.offsets("d1", "derive"),
             index.sentence_spans("d1"), index.sentences("d1"))
    second = (index.tokens("d1", "derive"),
              index.offsets("d1", "derive"),
              index.sentence_spans("d1"), index.sentences("d1"))
    assert first == second == (["one", "two"],
                               [(0, 3), (5, 8)],
                               [(0, 4), (5, 9)], ["One.", "Two."])
