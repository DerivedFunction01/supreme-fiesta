"""Step 4's fetch-shape proof: the Archives fetch reads the
-index.json payload in either of its two shapes — the
filing-detail shape (filingDocs) and the classic directory shape
as fallback — through the one normalization, so the standing
document selection is the same selection over either shape's
candidates, each document fetched at its own URL.

Fictional in construction: the filings, their accessions, and
every document text are invented, and every assertion reads the
selected documents against the fixtures' own texts.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import classifier.build_run as build_run_module  # noqa: E402
from classifier.check import (  # noqa: E402
    FIXTURE_FETCH_DETAIL_FILES,
    FIXTURE_FETCH_FILING,
    FIXTURE_FETCH_SPECIMEN_FILING,
    FIXTURE_FETCH_SPECIMEN_FILES,
    FIXTURE_FETCH_TEXTS,
    _fetch_with_payload,
    _fixture_detail_payload,
    _fixture_directory_payload,
)


def test_detail_shape_selects_primary_and_largest_ex13():
    payload = _fixture_detail_payload(
        FIXTURE_FETCH_FILING, FIXTURE_FETCH_DETAIL_FILES
    )
    documents, requested = _fetch_with_payload(
        build_run_module, FIXTURE_FETCH_FILING, payload
    )
    assert [(d["role"], d["name"]) for d in documents] == [
        ("primary", "filing-primary.htm"),
        ("ex13", "filing-ex13-data.htm"),
    ]
    for document in documents:
        assert document["text"] == FIXTURE_FETCH_TEXTS[document["name"]]
    assert (
        "https://www.sec.gov/Archives/edgar/data/0001000001/"
        "000100000121000001/filing-primary.htm" in requested
    )


def test_directory_shape_selects_identically():
    detail = _fixture_detail_payload(
        FIXTURE_FETCH_FILING, FIXTURE_FETCH_DETAIL_FILES
    )
    directory = _fixture_directory_payload(FIXTURE_FETCH_DETAIL_FILES)
    detail_documents, _ = _fetch_with_payload(
        build_run_module, FIXTURE_FETCH_FILING, detail
    )
    directory_documents, _ = _fetch_with_payload(
        build_run_module, FIXTURE_FETCH_FILING, directory
    )
    assert directory_documents == detail_documents


def test_specimen_proportions_select_the_complete_submission():
    payload = _fixture_detail_payload(
        FIXTURE_FETCH_SPECIMEN_FILING,
        [("format-files", entry) for entry in FIXTURE_FETCH_SPECIMEN_FILES],
    )
    documents, _ = _fetch_with_payload(
        build_run_module, FIXTURE_FETCH_SPECIMEN_FILING, payload
    )
    assert [(d["role"], d["name"]) for d in documents] == [
        ("primary", "0001000002-19-000004.txt")
    ]


def test_shapeless_payload_is_refused_by_name():
    try:
        _fetch_with_payload(build_run_module, FIXTURE_FETCH_FILING, {})
    except RuntimeError as exc:
        assert "neither" in str(exc)
    else:
        raise AssertionError("a payload in neither shape was not refused")


def test_primary_less_payload_is_refused_by_name():
    payload = _fixture_directory_payload(
        [
            (
                "format-files",
                {"type": "EX-13", "doc": "filing-ex13.htm", "size": 1200},
            )
        ]
    )
    try:
        _fetch_with_payload(build_run_module, FIXTURE_FETCH_FILING, payload)
    except RuntimeError as exc:
        assert "no primary document" in str(exc)
    else:
        raise AssertionError("a payload with no primary was not refused")
