"""Step 2's fixture proof: the restored machinery builds a
per-filing index in the schema's form, and the leaf classes
evaluate over it.

Fictional in construction: both filings are invented, and every
assertion reads the built record against the fixture's own text,
never a frozen count.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.index_builder import (  # noqa: E402
    BUILDER_VERSION,
    build_filing_index,
    index_address,
    tokenize_alnum,
)
from classifier.leaves import (  # noqa: E402
    ENearPhrase,
    EPhrase,
    ESentenceQuery,
    EToken,
    EFTSQuery,
    LeafEvaluator,
)

PRIMARY = (
    "Meridian Fictional Holdings is a fictional registrant with no "
    "operating history. The company enters into interest rate swaps "
    "to hedge its exposure to variable rate debt. The swaps had a "
    "notional amount of 500 million at December 31 2021. The company "
    "does not use foreign currency forwards."
)
EX13 = (
    "Fictional exhibit. The company also holds equity options in a "
    "brokerage account."
)
DOCS = [
    {"role": "primary", "name": "a-primary.txt", "text": PRIMARY},
    {"role": "ex13", "name": "a-ex13.txt", "text": EX13},
]


def _record():
    return build_filing_index("1000001_2021", "000100000121000001", DOCS)


def test_index_record_carries_the_schema_components():
    rec = _record()
    total = sum(len(tokenize_alnum(d["text"])) for d in DOCS)
    assert rec["builder_version"] == BUILDER_VERSION
    assert [d["role"] for d in rec["documents"]] == ["primary", "ex13"]
    assert sum(len(p) for p in rec["postings"].values()) == total
    assert list(rec["sentence_ends"])[-1] == total
    spans = rec["section_spans"]
    assert spans[0]["start"] == 0 and spans[-1]["end"] == total
    assert all(a["end"] == b["start"] for a, b in zip(spans, spans[1:]))
    assert index_address(rec) == index_address(_record())


def test_leaf_classes_evaluate_over_the_built_index():
    ev = LeafEvaluator.from_record(_record(), 2021)
    assert ev.eval_query(EFTSQuery(legs=(EPhrase("interest rate swaps"),)))
    assert not ev.eval_query(EFTSQuery(legs=(EToken("futures"),)))
    assert ev.eval_query(
        EFTSQuery(legs=(ENearPhrase("interest rate swaps", "notional amount", 30),))
    )
    assert ev.eval_sentence_query(
        ESentenceQuery(legs=(EToken("swaps"), EToken("hedge")))
    )
    assert not ev.eval_sentence_query(
        ESentenceQuery(legs=(EToken("swaps"), EToken("forwards")))
    )
