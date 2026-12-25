"""Step 4's fixture proof: the index build's run form produces
one verified index per built filing under the run's home, and a
filing whose fetch fails stands named in the build ledger.

Fictional in construction: the roster, its accessions, and every
filing text are invented, and every assertion reads the built
records against the fixtures' own texts, never a frozen count.
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.build_run import run_build  # noqa: E402
from classifier.check import (  # noqa: E402
    FIXTURE_DOCS,
    FIXTURE_ROSTER,
    _fixture_fetcher,
    _fixture_frame_source,
)
from classifier.index_builder import (  # noqa: E402
    index_address,
    load_index,
    tokenize_alnum,
)

DECLARATION = {
    "run_id": "test-index-build-verify",
    "source": "fictional fixture roster (classifier/check.py)",
    "selection": {"kind": "keys", "keys": [f["key"] for f in FIXTURE_ROSTER]},
    "form_set": "fixture",
}


def _run(tmp):
    return run_build(
        DECLARATION, _fixture_frame_source, _fixture_fetcher, Path(tmp) / "runs"
    )


def test_built_filings_verify_against_their_texts():
    with tempfile.TemporaryDirectory() as tmp:
        ledger = _run(tmp)
        entries = {e["key"]: e for e in ledger["entries"]}
        for filing in FIXTURE_ROSTER[:2]:
            entry = entries[filing["key"]]
            assert entry["status"] == "built"
            path = (
                Path(tmp)
                / "runs"
                / DECLARATION["run_id"]
                / "indexes"
                / f"{entry['address']}.json"
            )
            record = load_index(path)
            total = sum(
                len(tokenize_alnum(d["text"])) for d in FIXTURE_DOCS[filing["key"]]
            )
            positions = sorted(
                pos for ps in record["postings"].values() for pos in ps
            )
            assert positions == list(range(total))
            assert list(record["sentence_ends"])[-1] == total
            spans = record["section_spans"]
            assert spans[0]["start"] == 0 and spans[-1]["end"] == total
            assert index_address(record) == entry["address"]


def test_failed_filing_stands_named_in_the_ledger():
    with tempfile.TemporaryDirectory() as tmp:
        ledger = _run(tmp)
        entries = {e["key"]: e for e in ledger["entries"]}
        assert set(entries) == {f["key"] for f in FIXTURE_ROSTER}
        failed = entries["1000003_2020"]
        assert failed["status"] == "failed"
        assert "fixture fetch failure" in failed["error"]
        assert "address" not in failed
        assert ledger["totals"] == {
            "frame": len(FIXTURE_ROSTER),
            "built": len(FIXTURE_ROSTER) - 1,
            "failed": 1,
        }
