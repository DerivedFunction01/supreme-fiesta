"""Fixture controls for Step 3: per-family drop-risk sampling,
equivocal expansion, adjudication summary, and empty-population
blocking. Fixtures are fictional and minimal."""

from classifier.querytree import drop_risk


def _make_rows(family, count):
    return [
        {"doc": f"d{i:04d}", "sentence_idx": 0,
         "text": f"Sample sentence {i}.", "boilerplate": [family]}
        for i in range(count)
    ]


def test_empty_population_reports_blocker():
    res = drop_risk.sample_population([])
    assert res["state"] == "blocked-no-population"
    assert res["blocker"] == drop_risk.POPULATION_BLOCKER
    assert res["families"] == {}


def test_deterministic_sample_respects_floor_and_shortfall():
    rows = _make_rows("filing_furniture", 45)
    s1 = drop_risk.deterministic_sample(rows, "filing_furniture", size=30)
    s2 = drop_risk.deterministic_sample(rows, "filing_furniture", size=30)
    assert s1["available"] == 45
    assert len(s1["drawn"]) == 30
    assert s1["shortfall"] == 0
    assert [r["doc"] for r in s1["drawn"]] == [r["doc"] for r in s2["drawn"]]

    short = drop_risk.deterministic_sample(rows[:10], "filing_furniture")
    assert short["shortfall"] == 20


def test_summarize_family_placement_verdicts():
    below = [{"substantive": False}] * 10
    assert drop_risk.summarize_family("f", 10, below)["placement"] == (
        "unmeasured-below-floor")

    clean = [{"substantive": False}] * 30
    res_clean = drop_risk.summarize_family("f", 50, clean)
    assert res_clean["placement"] == "pre-tree"
    assert res_clean["drop_rate"] == 0.0

    equivocal = [{"substantive": True}] * 3 + [{"substantive": False}] * 27
    res_eq = drop_risk.summarize_family("f", 50, equivocal)
    assert res_eq["needs_expansion"] is True
    assert res_eq["placement"] == "expand-sample"

    high_drop = [{"substantive": True}] * 10 + [{"substantive": False}] * 20
    res_hi = drop_risk.summarize_family("f", 50, high_drop)
    assert res_hi["placement"] == "in-tree"
