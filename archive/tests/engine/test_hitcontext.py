"""Hit-context return faces, pinned on authored fixture bodies."""

from __future__ import annotations

import json

import pytest

from derivative_user.engine.hitcontext import Chunk, hit_contexts, main


def test_sentence_near_hit_returns_its_sentence():
    body = (
        "<p>The Company does not use derivatives in its operations.</p>"
        "<p>At year end, the Company held interest rate swaps with "
        "notional amounts totaling 500 million.</p>"
    )
    contexts = hit_contexts(
        "swap_phrase NEAR(3) notional",
        {"swap_phrase": r"interest rate swaps", "notional": r"notional"},
        [("doc-1", body)],
    )
    assert len(contexts) == 1
    hit = contexts[0]
    assert hit.doc_id == "doc-1"
    assert hit.unit_kind == "sentence"
    assert hit.sentence_index == 1
    assert hit.sentence_count == 1
    assert hit.unit_text.startswith("At year end,")
    assert [leg.leaf_id for leg in hit.legs] == ["swap_phrase", "notional"]
    assert [leg.text for leg in hit.legs] == ["interest rate swaps", "notional"]


def test_wide_near_over_list_enumeration():
    body = (
        "Risk is managed centrally. The Company holds interest rate, "
        "foreign exchange and credit default swaps in its program."
    )
    contexts = hit_contexts(
        "rate_phrase NEAR(10) swaps",
        {"rate_phrase": r"interest rate", "swaps": r"swaps"},
        [("doc-2", body)],
    )
    assert len(contexts) == 1
    hit = contexts[0]
    assert hit.unit_kind == "sentence"
    assert hit.sentence_index == 1
    assert hit.unit_text == (
        "The Company holds interest rate, foreign exchange and "
        "credit default swaps in its program."
    )
    # Token-granular spans: a leg's text is its bound tokens' text,
    # boundary punctuation of the touched token included.
    assert [leg.text for leg in hit.legs] == ["interest rate,", "swaps"]


def test_table_chunk_hit_returns_the_chunk():
    bodies = [
        (
            "doc-3",
            [
                Chunk("The Company reports results each quarter.", "text"),
                Chunk(
                    "Interest rate swaps | notional 500 | fair value 12",
                    "table",
                ),
            ],
        )
    ]
    contexts = hit_contexts("notional", {"notional": r"notional"}, bodies)
    assert len(contexts) == 1
    hit = contexts[0]
    assert hit.unit_kind == "chunk"
    assert hit.chunk_kind == "table"
    assert hit.chunk_index == 1
    assert hit.unit_text == ("Interest rate swaps | notional 500 | fair value 12")
    assert hit.legs[0].text == "notional"


def test_multi_leg_leaf_returns_every_leg():
    body = (
        "The Company entered into interest rate swaps and concurrently "
        "designated cash flow hedges for the exposure."
    )
    contexts = hit_contexts(
        "swaps_p NEAR(6) desig AND hedges",
        {
            "swaps_p": r"interest rate swaps",
            "desig": r"designated",
            "hedges": r"cash flow hedges",
        },
        [("doc-4", body)],
    )
    assert contexts
    seen = {leg.leaf_id for hit in contexts for leg in hit.legs}
    assert seen == {"swaps_p", "desig", "hedges"}
    near_hit = next(
        hit
        for hit in contexts
        if {leg.leaf_id for leg in hit.legs} == {"swaps_p", "desig"}
    )
    assert [leg.text for leg in near_hit.legs] == ["interest rate swaps", "designated"]
    assert all(hit.unit_kind == "sentence" for hit in contexts)


def test_no_hit_and_not_semantics():
    patterns = {"swaps_p": r"interest rate swaps", "desig": r"designated"}
    assert (
        hit_contexts("swaps_p", patterns, [("doc-5", "No derivatives are held.")]) == []
    )
    blocked = hit_contexts(
        "swaps_p NOT desig",
        patterns,
        [("doc-6", "It held interest rate swaps and designated them.")],
    )
    assert blocked == []
    fired = hit_contexts(
        "swaps_p NOT desig",
        patterns,
        [("doc-7", "It held interest rate swaps for hedging.")],
    )
    assert len(fired) == 1
    assert fired[0].legs[0].text == "interest rate swaps"


def test_unpatterned_leaf_is_named():
    with pytest.raises(ValueError, match="no pattern"):
        hit_contexts("ghost", {}, [("doc-8", "Any body.")])


def test_cli_writes_hit_rows(tmp_path):
    bodies = tmp_path / "bodies.jsonl"
    bodies.write_text(
        json.dumps(
            {
                "doc_id": "doc-9",
                "chunks": [{"text": "Swaps | notional 40", "kind": "table"}],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    out = tmp_path / "hits.jsonl"
    main(
        [
            "--leaf",
            "notional=notional",
            "--expression",
            "notional",
            "--bodies",
            str(bodies),
            "--out",
            str(out),
        ]
    )
    rows = [json.loads(line) for line in out.read_text("utf-8").splitlines()]
    assert len(rows) == 1
    assert rows[0]["unit_kind"] == "chunk"
    assert rows[0]["chunk_kind"] == "table"
    assert rows[0]["legs"][0]["text"] == "notional"
