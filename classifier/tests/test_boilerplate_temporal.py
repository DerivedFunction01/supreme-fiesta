"""Unit tests for reusable boilerplate sentence tagging and temporal classification."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.boilerplate import boilerplate_sentence_indices, tag_boilerplate_sentences
from classifier.index_builder import build_filing_index
from classifier.temporal import classify_temporal_span


def _build(text: str, fy: int = 2020) -> dict:
    return build_filing_index(f"1_{fy}", "acc1", [{"name": "primary", "role": "primary", "text": text}])


def test_boilerplate_tags_all_three_generator2_classes():
    text = (
        "Cash flow hedge and fair value hedge are types of hedge accounting. "
        "Amounts reclassified from accumulated other comprehensive income are included in earnings. "
        "Formal documentation is prepared at inception for all hedging relationships. "
        "The company held an interest rate swap as of December 31, 2020."
    )
    idx = _build(text)
    rows = tag_boilerplate_sentences(idx)
    by_s = {r["sentence_idx"]: set(r["labels"]) for r in rows}
    assert "designation_definition" in by_s[0]
    assert "aoci_reclassification_policy" in by_s[1]
    assert "hedge_documentation" in by_s[2]
    assert 3 not in by_s


def test_boilerplate_sentence_indices_filters_by_label():
    text = (
        "Under the 2020 equity plan options vest over four years. "
        "The company may enter into swaps from time to time. "
        "An active interest rate swap remained outstanding at year end."
    )
    idx = _build(text)
    assert boilerplate_sentence_indices(idx, labels=["equity_comp_plan"]) == {0}
    assert boilerplate_sentence_indices(idx, labels=["policy_may_use"]) == {1}
    assert boilerplate_sentence_indices(idx) == {0, 1}


def test_temporal_separates_duration_maturity_and_point_in_time():
    tokens = (
        "as of december 31 2020 swaps with remaining term of three to five years "
        "paid quarterly and maturing in 2024"
    ).split()
    res = classify_temporal_span(tokens, fiscal_year=2020)
    dur_texts = {h["text"] for h in res["duration"]}
    mat_texts = {h["text"] for h in res["maturity"]}
    pit_texts = {h["text"] for h in res["point_in_time"]}
    assert "remaining term" in dur_texts
    assert "three to five years" in dur_texts
    assert "quarterly" in dur_texts
    assert "maturing in" in mat_texts
    assert "as of" in pit_texts
    assert "december 31" in pit_texts
    slots = {r["year"]: r["slot"] for r in res["fy_relative"]}
    assert slots[2020] == "{fy}"
    assert slots[2024] == "{fy+4}"
    assert not (dur_texts & pit_texts)


def test_temporal_fy_previous_and_next_offsets():
    tokens = "fiscal year ended 2019 compared with 2020 and expiring in 2021".split()
    res = classify_temporal_span(tokens, fiscal_year=2020)
    assert [(r["year"], r["slot"]) for r in res["fy_relative"]] == [
        (2019, "{fy-1}"),
        (2020, "{fy}"),
        (2021, "{fy+1}"),
    ]


def test_boilerplate_tags_adapted_generator2_noise_classes():
    from classifier.index_builder import build_filing_index
    text = (
        "Table of contents item market risk. "
        "For further information see note 12. "
        "The company evaluated reference rate reform and sofr transition provisions. "
        "Any derivative position had an immaterial effect on earnings."
    )
    rec = build_filing_index("9990001_2022", "000999000122000001", [{"role": "primary", "name": "p.txt", "text": text}])
    tagged = {row["sentence_idx"]: row["labels"] for row in tag_boilerplate_sentences(rec)}
    assert "filing_furniture" in tagged[0]
    assert "cross_reference_pointer" in tagged[1]
    assert "libor_transition" in tagged[2]
    assert "immaterial_dismissal" in tagged[3]


if __name__ == "__main__":
    test_boilerplate_tags_all_three_generator2_classes()
    test_boilerplate_sentence_indices_filters_by_label()
    test_temporal_separates_duration_maturity_and_point_in_time()
    test_temporal_fy_previous_and_next_offsets()
    test_boilerplate_tags_adapted_generator2_noise_classes()
    print("test_boilerplate_temporal: all passed")
