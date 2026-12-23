"""Harvest payload error-semantics tests: failures injected at
the efts_retry seam, never the live endpoint — hit-phase and
split-leg 500s are recorded, skipped, and outlived.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import time
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

PAYLOAD = Path(__file__).resolve().parents[2] / "harvest" / "harvest_efts.py"
FORMS = ["10-K", "10-Q", "EX-13"]
YEARS = list(range(2001, 2026))

GOOD = {"id": "fx.demo_good", "class": "fx", "kind": "term", "query": '"demo good"'}
BAD = {"id": "fx.demo_bad", "class": "fx", "kind": "term", "query": '"demo bad"'}
BAD_CELL = "fx.demo_bad|10-K|2011-01-01|2011-12-31"
GOOD_CELL = "fx.demo_good|10-K|2011-01-01|2011-12-31"
BAD_SPLIT = "fx.demo_bad|10-K:2011"


def load_payload(out_dir: Path, soft_minutes: str):
    argv = sys.argv
    sys.argv = ["harvest_efts.py", soft_minutes, str(out_dir)]
    try:
        spec = importlib.util.spec_from_file_location(
            f"harvest_efts_under_test_{out_dir.name}", PAYLOAD
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.argv = argv
    return mod


def hit(idx: int, adsh: str) -> dict:
    return {
        "_id": f"{adsh}:{idx}",
        "_source": {
            "adsh": adsh,
            "ciks": ["123456"],
            "form": "10-K",
            "file_type": "10-K",
            "file_date": "2011-05-01",
            "period_of_report": "2011-03-31",
            "display_names": ["Demo Corp (DEMO)"],
        },
    }


def page(total: int, hits: list) -> dict:
    return {"hits": {"total": {"value": total, "relation": "eq"}, "hits": hits}}


def http500() -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        "https://efts.invalid", 500, "Internal Server Error", {}, None
    )


def counts_fixture(cells: dict) -> dict:
    """A complete counts state: every leaf x form x year present at
    total 0 except the (leaf, form, year) cells named in `cells`."""
    counts = {}
    for leaf in (GOOD, BAD):
        counts[leaf["id"]] = {
            form: {str(y): {"total": 0, "relation": "eq"} for y in YEARS}
            for form in FORMS
        }
    for (lid, form, year), total in cells.items():
        counts[lid][form][str(year)] = {"total": total, "relation": "eq"}
    return counts


class HarvestErrorSemanticsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.out = Path(self._tmp.name)
        sleep = mock.patch.object(time, "sleep", lambda *a, **k: None)
        sleep.start()
        self.addCleanup(sleep.stop)
        self.addCleanup(self._tmp.cleanup)

    def write_state(self, counts: dict | None) -> None:
        (self.out / "leaves.json").write_text(json.dumps([GOOD, BAD]))
        if counts is not None:
            (self.out / "counts.json").write_text(json.dumps(counts, indent=1))

    def run_main(self, soft_minutes: str, retry) -> tuple[int, object]:
        mod = load_payload(self.out, soft_minutes)
        mod.efts_retry = retry
        return mod.main(), mod

    def progress(self) -> dict:
        return json.loads((self.out / "efts-progress.json").read_text())

    def hits(self) -> list:
        path = self.out / "hits.jsonl"
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text().splitlines()]

    def log_text(self) -> str:
        return (self.out / "efts-harvest-log.txt").read_text()

    def test_hit_phase_500_recorded_skipped_and_run_continues(self):
        self.write_state(
            counts_fixture(
                {(BAD["id"], "10-K", 2011): 3, (GOOD["id"], "10-K", 2011): 2}
            )
        )

        def retry(q, form, start, end, frm=0, size=1, tries=4):
            if q == BAD["query"]:
                raise http500()
            return page(2, [hit(0, "demo-adsh-a"), hit(1, "demo-adsh-a")])

        rc, _ = self.run_main("30", retry)
        self.assertEqual(rc, 0)
        progress = self.progress()
        self.assertTrue(progress["tranche_complete"])
        self.assertEqual(progress["errored_cells"], {BAD_CELL: "HTTP 500"})
        self.assertNotIn(BAD_CELL, progress["harvested_cells"])
        self.assertIn(GOOD_CELL, progress["harvested_cells"])
        self.assertEqual(progress["hits_stored"], 2)
        hits = self.hits()
        self.assertEqual(len(hits), 2)
        self.assertTrue(all(h["leaf"] == GOOD["id"] for h in hits))
        log = self.log_text()
        self.assertIn("CELL ERROR HTTP 500 — cell skipped", log)
        self.assertIn(f"errored cells 1: {BAD_CELL}", log)

    def test_hit_phase_mid_pagination_error_keeps_written_pages(self):
        self.write_state(
            counts_fixture(
                {(BAD["id"], "10-K", 2011): 250, (GOOD["id"], "10-K", 2011): 2}
            )
        )

        def retry(q, form, start, end, frm=0, size=1, tries=4):
            if q == BAD["query"]:
                if frm == 0:
                    return page(250, [hit(i, "demo-adsh-b") for i in range(100)])
                raise http500()
            return page(2, [hit(0, "demo-adsh-a"), hit(1, "demo-adsh-a")])

        rc, _ = self.run_main("30", retry)
        self.assertEqual(rc, 0)
        progress = self.progress()
        self.assertEqual(progress["errored_cells"], {BAD_CELL: "HTTP 500"})
        self.assertNotIn(BAD_CELL, progress["harvested_cells"])
        self.assertIn(GOOD_CELL, progress["harvested_cells"])
        self.assertEqual(len(self.hits()), 102)
        self.assertEqual(progress["hits_stored"], 102)

    def test_error_free_run_outputs_keep_the_standing_form(self):
        counts = counts_fixture(
            {(BAD["id"], "10-K", 2011): 1, (GOOD["id"], "10-K", 2011): 2}
        )
        self.write_state(counts)
        counts_bytes = (self.out / "counts.json").read_bytes()

        def retry(q, form, start, end, frm=0, size=1, tries=4):
            if q == BAD["query"]:
                return page(1, [hit(0, "demo-adsh-c")])
            return page(2, [hit(0, "demo-adsh-a"), hit(1, "demo-adsh-a")])

        rc, _ = self.run_main("30", retry)
        self.assertEqual(rc, 0)
        progress = self.progress()
        self.assertEqual(
            set(progress), {"harvested_cells", "hits_stored", "tranche_complete"}
        )
        self.assertEqual(progress["harvested_cells"], sorted([BAD_CELL, GOOD_CELL]))
        self.assertEqual(progress["hits_stored"], 3)
        self.assertEqual(len(self.hits()), 3)
        self.assertEqual((self.out / "counts.json").read_bytes(), counts_bytes)
        log = self.log_text()
        self.assertNotIn("CELL ERROR", log)
        self.assertNotIn("errored cells", log)

    def write_state_bad_first(self, counts: dict) -> None:
        (self.out / "leaves.json").write_text(json.dumps([BAD, GOOD]))
        (self.out / "counts.json").write_text(json.dumps(counts, indent=1))

    def test_c2_split_500_recorded_skipped_and_run_continues(self):
        self.write_state_bad_first(
            counts_fixture(
                {(BAD["id"], "10-K", 2011): 9000, (GOOD["id"], "10-K", 2011): 9000}
            )
        )

        def retry(q, form, start, end, frm=0, size=1, tries=4):
            if q == BAD["query"]:
                raise http500()
            return page(100, [])

        rc, _ = self.run_main("0", retry)
        self.assertEqual(rc, 0)
        progress = self.progress()
        self.assertTrue(progress["counts_complete"])
        self.assertEqual(progress["errored_cells"], {BAD_SPLIT: "HTTP 500"})
        counts = json.loads((self.out / "counts.json").read_text())
        bad = counts[BAD["id"]]
        self.assertEqual(bad["10-K"]["2011"], {"total": 9000, "relation": "eq"})
        self.assertNotIn("10-K:2011", bad.get("splits", {}))
        good_splits = counts[GOOD["id"]]["splits"]["10-K:2011"]
        self.assertEqual(len(good_splits), 4)
        self.assertTrue(all(q["total"] == 100 for q in good_splits))
        log = self.log_text()
        self.assertIn(
            "C2 fx.demo_bad 10-K:2011: CELL ERROR HTTP 500 — cell skipped", log
        )
        self.assertIn(f"errored cells 1: {BAD_SPLIT}", log)
        self.assertIn("C2 fx.demo_good 10-K:2011: split into 4 quarters", log)

    def test_c2_month_500_discards_the_partial_split(self):
        self.write_state_bad_first(
            counts_fixture(
                {(BAD["id"], "10-K", 2011): 9000, (GOOD["id"], "10-K", 2011): 9000}
            )
        )

        def retry(q, form, start, end, frm=0, size=1, tries=4):
            if q == BAD["query"]:
                if start[:7] == end[:7]:
                    raise http500()
                return page(9000, [])
            return page(100, [])

        rc, _ = self.run_main("0", retry)
        self.assertEqual(rc, 0)
        self.assertEqual(self.progress()["errored_cells"], {BAD_SPLIT: "HTTP 500"})
        counts = json.loads((self.out / "counts.json").read_text())
        self.assertNotIn("10-K:2011", counts[BAD["id"]].get("splits", {}))
        self.assertEqual(len(counts[GOOD["id"]]["splits"]["10-K:2011"]), 4)

    def test_c2_error_free_counts_run_keeps_the_standing_form(self):
        counts = counts_fixture(
            {(BAD["id"], "10-K", 2011): 9000, (GOOD["id"], "10-K", 2011): 9000}
        )
        self.write_state(counts)

        def retry(q, form, start, end, frm=0, size=1, tries=4):
            return page(100, [])

        rc, _ = self.run_main("0", retry)
        self.assertEqual(rc, 0)
        progress = self.progress()
        self.assertEqual(set(progress), {"harvested_cells", "counts_complete"})
        counts = json.loads((self.out / "counts.json").read_text())
        for leaf in (GOOD, BAD):
            splits = counts[leaf["id"]]["splits"]["10-K:2011"]
            self.assertEqual(len(splits), 4)
        log = self.log_text()
        self.assertNotIn("CELL ERROR", log)
        self.assertNotIn("errored cells", log)

    def test_counts_phase_query_error_path_unchanged(self):
        self.write_state(None)

        def retry(q, form, start, end, frm=0, size=1, tries=4):
            if q == BAD["query"]:
                raise http500()
            return page(0, [])

        rc, _ = self.run_main("0", retry)
        self.assertEqual(rc, 0)
        counts = json.loads((self.out / "counts.json").read_text())
        self.assertEqual(counts[BAD["id"]]["query_error"], "HTTP 500")
        good = counts[GOOD["id"]]
        self.assertNotIn("query_error", good)
        for form in FORMS:
            for y in YEARS:
                self.assertEqual(good[form][str(y)]["total"], 0)
        self.assertEqual(
            self.progress(), {"harvested_cells": [], "counts_complete": True}
        )


if __name__ == "__main__":
    unittest.main()
