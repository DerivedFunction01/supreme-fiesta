"""The restored parts' priced verdicts, re-aimed at the classifier
modules (archive transfer T2, priced in the archive transfer census
of 2026-12-25).

The archived production suites priced the evaluator and splitter
behavior the classifier's restoration carried over; their verdicts
stood as one-time build proofs while the standing gate carried
only fixture-level checks over the restored parts. This suite
re-aims those verdicts at classifier.leaves, classifier.sections,
and classifier.index_builder, in the per-filing form the
restoration gave them: the archived corpus evaluator returned
document sets over a DuckDB store; LeafEvaluator answers for one
filing, and each archived document-set verdict stands here as the
per-filing verdicts it decomposes into.

Subjects, by archived suite:

- archive/tests/production/test_span_subtract.py —
  LeafEvaluator.span_subtract's span arithmetic: a positive anchor
  inside the negation window is subtracted, a distant one survives.
- archive/tests/production/test_efts_sentence_leaf.py — the
  builder's sentence-ends store (sentence_ends segmentation, the
  per-filing store the build emits, sentence_index), the
  phrase-operand NEAR leaf (ENearPhrase), sentence-scope evaluation
  (ESentenceQuery co-occurrence and the fiscal-year window), and
  the refusal on a store-less evaluator.
- archive/tests/production/test_dynamic_ephrase.py — the dynamic
  {fy}/{fy_m1}/{fy_p1} operands inside EPhrase, resolved against
  the filing's own fiscal year.
- The section-splitter leg of
  archive/tests/production/test_two_stage_html_tables.py —
  split_sections_and_blocks' block partition of an HTML table
  document (colspan header, inherited scale, column years). The
  archived file's table Stage B and chainspec legs price machinery
  that stays archived (census H3 and the T1 inventory) and do not
  transfer.
- The index-backend leg of
  archive/tests/production/test_pseudo_sentence_translator.py —
  sentence-scope evaluation exactness over a built index: legs
  that co-occur only across sentences do not claim the filing at
  sentence scope. The archived file's NEAR-emission and refusal
  legs price the translator itself, which was not restored, and
  do not transfer.

Fictional in construction: every filing text and token stream here
is invented, and the fixture rows carried over from the archived
suites are the invented rows those suites were written over.
"""

import sys
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.index_builder import (  # noqa: E402
    build_filing_index,
    sentence_ends,
    tokenize_alnum,
)
from classifier.leaves import (  # noqa: E402
    ENear,
    ENearPhrase,
    EPhrase,
    ESentenceQuery,
    EToken,
    EFTSQuery,
    LeafEvaluator,
)
from classifier.sections import split_sections_and_blocks  # noqa: E402


def _postings(tokens):
    postings = {}
    for pos, tok in enumerate(tokens):
        postings.setdefault(tok, array("I")).append(pos)
    return postings


def _evaluator(tokens, fiscal_year):
    return LeafEvaluator(_postings(tokens), None, fiscal_year)


# ---------------------------------------------------------------------------
# span_subtract (archive/tests/production/test_span_subtract.py)
# ---------------------------------------------------------------------------

_SPAN_POS = EFTSQuery(legs=(ENear("interest", "rate", 2), EPhrase("rate swap")))
_SPAN_NEGS = (EFTSQuery(legs=(EPhrase("no interest rate"),)),)


def test_span_subtract_local_negation_covers_the_only_span():
    tokens = ["no", "interest", "rate", "swap", "contracts", "outstanding", "2021"]
    ev = _evaluator(tokens, 2021)
    assert ev.eval_query(_SPAN_POS)
    assert not ev.span_subtract(_SPAN_POS, _SPAN_NEGS, window=12)


def test_span_subtract_distant_active_span_survives():
    tokens = (
        ["no", "interest", "rate", "swap"]
        + ["revenue"] * 20
        + ["interest", "rate", "swap", "2021"]
    )
    ev = _evaluator(tokens, 2021)
    assert ev.span_subtract(_SPAN_POS, _SPAN_NEGS, window=12)


def test_span_subtract_contract_edges():
    tokens = ["interest", "rate", "swap", "contracts", "outstanding"]
    ev = _evaluator(tokens, 2021)
    # No negation anchors: a holding positive query stands.
    assert ev.span_subtract(_SPAN_POS, _SPAN_NEGS, window=12)
    # A positive query that does not hold subtracts to False.
    absent = EFTSQuery(legs=(EPhrase("credit default swap"),))
    assert not ev.span_subtract(absent, _SPAN_NEGS, window=12)


# ---------------------------------------------------------------------------
# The sentence-ends store and the sentence leaves
# (archive/tests/production/test_efts_sentence_leaf.py)
# ---------------------------------------------------------------------------

FIXTURE_DOCS = [
    {
        "key": "101_2020",
        "accession": "fixture-acc-a",
        "fy": 2020,
        "text": (
            "The company does not use interest rate swaps. "
            "Its borrowings are fixed rate only."
        ),
        "ends": [8, 14],
    },
    {
        "key": "202_2020",
        "accession": "fixture-acc-b",
        "fy": 2020,
        "text": (
            "The company uses derivatives. "
            "It does not use interest rate swaps in hedging."
        ),
        "ends": [4, 13],
    },
    {
        "key": "303_2019",
        "accession": "fixture-acc-c",
        "fy": 2019,
        "text": ("Interest rate swaps are used. In 2019 the program continued."),
        "ends": [5, 10],
    },
]


def _filing_evaluator(doc):
    record = build_filing_index(
        doc["key"],
        doc["accession"],
        [{"role": "primary", "name": "primary.txt", "text": doc["text"]}],
    )
    return record, LeafEvaluator.from_record(record, doc["fy"])


def test_sentence_ends_terminators_and_decimals():
    text = "Revenue grew 3.5 percent this year! Did sales rise? Yes."
    assert list(sentence_ends(text)) == [7, 10, 11]


def test_sentence_ends_last_entry_is_the_token_count():
    for doc in FIXTURE_DOCS:
        ends = sentence_ends(doc["text"])
        assert ends[-1] == len(tokenize_alnum(doc["text"]))


def test_builder_emits_the_sentence_ends_store():
    for doc in FIXTURE_DOCS:
        record, ev = _filing_evaluator(doc)
        assert list(record["sentence_ends"]) == doc["ends"]
        assert ev.sentence_index(0) == 0
    _, ev_a = _filing_evaluator(FIXTURE_DOCS[0])
    assert ev_a.sentence_index(7) == 0
    assert ev_a.sentence_index(8) == 1
    _, ev_c = _filing_evaluator(FIXTURE_DOCS[2])
    assert ev_c.sentence_index(6) == 1


def test_phrase_operand_near():
    evs = [_filing_evaluator(doc)[1] for doc in FIXTURE_DOCS]

    def verdicts(query):
        return [ev.eval_query(query) for ev in evs]

    assert verdicts(EFTSQuery((ENearPhrase("interest rate swaps", "used", 3),))) == [
        False,
        False,
        False,
    ]
    assert verdicts(EFTSQuery((ENearPhrase("interest rate swaps", "used", 4),))) == [
        False,
        False,
        True,
    ]
    assert verdicts(
        EFTSQuery((ENearPhrase("swaps", "interest rate", 2, ordered=True),))
    ) == [False, False, False]
    assert verdicts(EFTSQuery((ENearPhrase("interest rate", "swaps", 2),))) == [
        True,
        True,
        True,
    ]


def test_sentence_cooccurrence():
    evs = [_filing_evaluator(doc)[1] for doc in FIXTURE_DOCS]
    q = ESentenceQuery(legs=(EPhrase("interest rate swaps"), EToken("not")))
    assert [ev.eval_sentence_query(q) for ev in evs] == [True, True, False]
    # The same legs claim the second filing at document level; its
    # legs sit in different sentences, so the sentence leaf does not.
    legs = (EToken("derivatives"), EToken("swaps"))
    assert [ev.eval_query(EFTSQuery(legs)) for ev in evs] == [False, True, False]
    assert [ev.eval_sentence_query(ESentenceQuery(legs=legs)) for ev in evs] == [
        False,
        False,
        False,
    ]


def test_sentence_fy_window():
    evs = [_filing_evaluator(doc)[1] for doc in FIXTURE_DOCS]
    legs = (EPhrase("interest rate swaps"), EToken("{fy}"))
    q0 = ESentenceQuery(legs=legs, fy_window=0)
    assert [ev.eval_sentence_query(q0) for ev in evs] == [False, False, False]
    q1 = ESentenceQuery(legs=legs, fy_window=1)
    assert [ev.eval_sentence_query(q1) for ev in evs] == [False, False, True]
    # With no window the fiscal-year leg binds at document level
    # only and takes no part in the sentence pass.
    qn = ESentenceQuery(legs=legs, fy_window=None)
    assert [ev.eval_sentence_query(qn) for ev in evs] == [True, True, True]


def test_storeless_evaluator_refuses_sentence_scope():
    record, _ = _filing_evaluator(FIXTURE_DOCS[0])
    ev = LeafEvaluator(record["postings"], None, FIXTURE_DOCS[0]["fy"])
    try:
        ev.eval_sentence_query(ESentenceQuery(legs=(EToken("swaps"),)))
    except RuntimeError as exc:
        assert "SENTENCE_ENDS_REQUIRED" in str(exc)
    else:
        raise AssertionError("a store-less evaluator evaluated a sentence query")


# ---------------------------------------------------------------------------
# Dynamic EPhrase operands
# (archive/tests/production/test_dynamic_ephrase.py)
# ---------------------------------------------------------------------------

_DYNAMIC_DOCS = [
    (2022, "as of december 31 2021 the swap notional was 50 million"),
    (2022, "as of december 31 2022 the swap notional was 60 million"),
    (2022, "as of december 31 2023 the swap notional matures"),
    (2020, "fiscal 2019 had no swaps"),
]


def _dynamic_evaluators():
    return [
        _evaluator(tokenize_alnum(text), fy) for fy, text in _DYNAMIC_DOCS
    ]


def test_single_token_dynamic_ephrase():
    evs = _dynamic_evaluators()

    def verdicts(phrase):
        return [ev.eval_query(EFTSQuery((EPhrase(phrase),))) for ev in evs]

    assert verdicts("{fy_m1}") == [True, False, False, True]
    assert verdicts("{fy}") == [False, True, False, False]
    assert verdicts("{fy_p1}") == [False, False, True, False]


def test_multi_token_dynamic_ephrase():
    evs = _dynamic_evaluators()

    def verdicts(phrase):
        return [ev.eval_query(EFTSQuery((EPhrase(phrase),))) for ev in evs]

    assert verdicts("december 31 {fy_m1}") == [True, False, False, False]
    assert verdicts("december 31 {fy}") == [False, True, False, False]
    assert verdicts("december 31 {fy_p1}") == [False, False, True, False]


# ---------------------------------------------------------------------------
# The section splitter's block partition (the splitter leg of
# archive/tests/production/test_two_stage_html_tables.py)
# ---------------------------------------------------------------------------

_SPLITTER_HTML = """
<html><body>
<p>Note 7 - Derivative Instruments (in thousands)</p>
<table>
  <tr><th>Instrument</th><th colspan="2">December 31, 2023</th><th colspan="2">December 31, 2022</th></tr>
  <tr><td>Interest rate swaps</td><td>$</td><td>12,500</td><td>$</td><td>0</td></tr>
  <tr><td>Foreign currency forwards</td><td>$</td><td>-</td><td>$</td><td>4,200</td></tr>
</table>
</body></html>
"""


def test_splitter_table_rows_carry_scale_and_column_years():
    blocks = split_sections_and_blocks(_SPLITTER_HTML)
    rows = [b for b in blocks if b["kind"] == "table_row"]
    assert len(rows) >= 2
    assert rows[0]["scale"] == 1000.0
    assert "2023" in rows[0]["col_years"]
    assert "2022" in rows[0]["col_years"]


# ---------------------------------------------------------------------------
# Sentence-scope exactness over a built index (the index-backend leg of
# archive/tests/production/test_pseudo_sentence_translator.py)
# ---------------------------------------------------------------------------


def test_index_backend_sentence_scope_is_exact():
    evs = [_filing_evaluator(doc)[1] for doc in FIXTURE_DOCS]
    q = ESentenceQuery(
        legs=(EPhrase("does not use"), ENear("interest", "swaps", 4))
    )
    assert [ev.eval_sentence_query(q) for ev in evs] == [True, True, False]
    # A form whose legs co-occur only across sentences in the second
    # filing claims it at document level and not at sentence scope.
    cross = ESentenceQuery(legs=(EToken("derivatives"), EToken("swaps")))
    assert [ev.eval_sentence_query(cross) for ev in evs] == [False, False, False]
    assert [ev.eval_query(EFTSQuery(cross.legs)) for ev in evs] == [
        False,
        True,
        False,
    ]


# ---------------------------------------------------------------------------
# The runner the check entry calls
# ---------------------------------------------------------------------------


def run_verdicts() -> list[str]:
    """Run every priced verdict above and return the failures, one
    problem string per failed verdict; an empty list is a pass."""
    problems = []
    for name, fn in sorted(
        ((n, f) for n, f in globals().items() if n.startswith("test_")),
        key=lambda item: item[0],
    ):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - a verdict failure is data
            problems.append(f"{name}: {type(exc).__name__}: {exc}")
    return problems


if __name__ == "__main__":
    failures = run_verdicts()
    for failure in failures:
        print(f"FAIL {failure}")
    if failures:
        raise SystemExit(1)
    print("PASS restored-parts verdicts")
