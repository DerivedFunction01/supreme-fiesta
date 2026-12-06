"""Family seam proofs: claim, deposit, body-read, spans, battery,
harvest, templates, bootstrap — each over its shared seam."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import pyarrow as pa

from derivative_user.domain.register.store import SqliteRegisterStore
from derivative_user.engine.families.battery import (
    battery_phrases,
    load_battery,
    load_leaves,
    load_phrase_extract,
    run_battery,
)
from derivative_user.engine.families.bodyread import html_to_text, spans_for
from derivative_user.engine.families.claim import ClaimRunner
from derivative_user.engine.families.deposit import deposit_results
from derivative_user.engine.families.harvest import HITS_SPEC, HarvestClient
from derivative_user.engine.families.spans import build_spans, strip_furniture
from derivative_user.engine.families.templates import TemplateEngine
from derivative_user.foundation.bootstrap import (
    ensure_cwd_on_path,
    ensure_on_path,
    ensure_sibling_on_path,
    package_root,
)
from derivative_user.infra.stores.bakeoff import BODY_SCHEMA, BODY_SPEC
from derivative_user.infra.stores.catalog import Catalog

BODY = (
    "Page 3 of 9\n"
    "The fund may use derivatives &amp; swaps. Returns vary.\n"
    "12\n"
    "See the notes. Past performance is no guide.\n"
)


class BootstrapTest(unittest.TestCase):
    def test_root_and_path(self) -> None:
        root = package_root()
        self.assertTrue((root / "check.py").is_file())
        self.assertEqual(ensure_on_path(), root)
        self.assertEqual(ensure_on_path(), root)

    def test_root_needs_only_pyproject(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "pyproject.toml").write_text("", encoding="utf-8")
            nested = base / "a" / "b"
            nested.mkdir(parents=True)
            self.assertEqual(package_root(nested), base)

    def test_cwd_insert_is_literal_dot(self) -> None:
        import sys

        before = list(sys.path)
        try:
            sys.path[:] = [p for p in sys.path if p != "."]
            self.assertEqual(ensure_cwd_on_path(), ".")
            self.assertEqual(sys.path[0], ".")
            self.assertEqual(ensure_cwd_on_path(), ".")
            self.assertEqual(sys.path.count("."), 1)
        finally:
            sys.path[:] = before

    def test_sibling_insert_is_own_directory(self) -> None:
        import sys

        with tempfile.TemporaryDirectory() as tmp:
            consumer = Path(tmp) / "lane" / "pass1.py"
            consumer.parent.mkdir(parents=True)
            consumer.write_text("", encoding="utf-8")
            before = list(sys.path)
            try:
                got = ensure_sibling_on_path(consumer)
                self.assertEqual(got, consumer.parent.resolve())
                self.assertEqual(sys.path[0], str(consumer.parent.resolve()))
                again = ensure_sibling_on_path(consumer)
                self.assertEqual(again, got)
                self.assertEqual(sys.path.count(str(got)), 1)
            finally:
                sys.path[:] = before


class ClaimFamilyTest(unittest.TestCase):
    def test_claim_run_deposits_outcomes(self) -> None:
        store = SqliteRegisterStore(":memory:")
        keys = [("entity-a", 2021, "alpha"), ("entity-b", 2021, "alpha")]
        for key in keys:
            store.enqueue(key)
        runner = ClaimRunner(store)
        done = runner.run(packet=5, work=lambda key: "decided")
        self.assertEqual(done, keys)
        self.assertEqual(store.get_state(keys[0]), "decided")
        self.assertEqual(store.pending(), [])
        store.close()


class HtmlToTextTest(unittest.TestCase):
    HTML = (
        "<html><head><style>.x { color: red; }</style>"
        "<script>var a = 1;</script></head><body>"
        "<h1>Title</h1><p>First &amp; foremost.</p>"
        "<p>Second<br>line.</p></body></html>"
    )

    def test_canonical_collapsed_form(self) -> None:
        out = html_to_text(self.HTML)
        self.assertEqual(out, "Title First & foremost. Second line.")
        self.assertNotIn("color", out)
        self.assertNotIn("var a", out)
        self.assertNotIn("\n", out)

    def test_uncollapsed_variant_form(self) -> None:
        out = html_to_text(self.HTML, collapse=False)
        self.assertIn("\nFirst & foremost.", out)
        self.assertIn("\nSecond\nline.", out)

    def test_bytes_decode_replace(self) -> None:
        out = html_to_text(b"<p>caf\xe9</p>")
        self.assertIn("caf�", out)


class DepositBodyReadTest(unittest.TestCase):
    def test_deposit_then_read_spans(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "store"
            table = pa.Table.from_pylist(
                [{"key": "doc-a", "body": BODY}], schema=BODY_SCHEMA
            )
            tip = deposit_results(
                root, relations={"bodies": table}, specs={"bodies": BODY_SPEC}
            )
            catalog = Catalog(root, specs={"bodies": BODY_SPEC})
            self.assertEqual(catalog.tip(), tip)
            spans = spans_for(catalog, "doc-a", anchor="December 31")
            texts = [s.text for s in spans]
            self.assertTrue(any("derivatives & swaps" in t for t in texts))
            self.assertTrue(all(s.anchor == "December 31" for s in spans))
            self.assertFalse(any(t == "12" for t in texts))

    def test_second_deposit_chains_on_tip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "store"
            first = deposit_results(
                root,
                relations={
                    "bodies": pa.Table.from_pylist(
                        [{"key": "a", "body": "One."}], schema=BODY_SCHEMA
                    )
                },
                specs={"bodies": BODY_SPEC},
            )
            second = deposit_results(
                root,
                relations={
                    "bodies": pa.Table.from_pylist(
                        [{"key": "b", "body": "Two."}], schema=BODY_SCHEMA
                    )
                },
                specs={"bodies": BODY_SPEC},
            )
            catalog = Catalog(root, specs={"bodies": BODY_SPEC})
            self.assertEqual(catalog.manifest(second).parent_snapshot_id, first)
            self.assertEqual(catalog.fetch("bodies", "a")["body"], "One.")


class SpanTest(unittest.TestCase):
    def test_furniture_and_entities(self) -> None:
        cleaned = strip_furniture(BODY)
        self.assertNotIn("Page 3 of 9", cleaned)
        spans = build_spans(BODY, anchor="anchor-1")
        self.assertEqual(len(spans), 4)
        self.assertIn("&", spans[0].text)
        self.assertNotIn("&amp;", spans[0].text)


class BatteryTest(unittest.TestCase):
    def test_load_and_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "battery.json"
            path.write_text(
                json.dumps(
                    {
                        "cases": [
                            {"name": "c1", "input": 2, "expected": 4},
                            {"name": "c2", "input": 3, "expected": 9},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            cases = load_battery(path)
            results = run_battery(cases, lambda x: x * x)
            self.assertTrue(all(r.passed for r in results))


class BatteryLeavesTest(unittest.TestCase):
    def test_load_leaves_and_phrases(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "build_leaves.py"
            path.write_text(
                "L = [\n"
                "    ('l1', 'ir', 'phrase',\n"
                "     '\"Interest Rate\" OR \"fixed rate\"', 's', 'r'),\n"
                "    ('l2', 'fx', 'near',\n"
                "     '\"foreign exchange\" NEAR(3) \"hedge\"', 's', 'r'),\n"
                "]\n"
                "LEAVES = [row[3] for row in L]\n"
                "EXTRA = 41\n",
                encoding="utf-8",
            )
            leaves = load_leaves(path)
            self.assertEqual(len(leaves.entries), 2)
            self.assertEqual(leaves.entries[0].cls, "ir")
            self.assertEqual(leaves.entries[1].query.startswith('"foreign'), True)
            self.assertEqual(len(leaves.leaves), 2)
            self.assertEqual(leaves.module.EXTRA, 41)
            phrases = battery_phrases(leaves)
            # Behaviour-exact with the original loader: the query is
            # lowercased before the split, and the split pattern is
            # uppercase, so the OR / NEAR split never fires and a
            # compound query stays one whole phrase. The dead split
            # is the original's behaviour, preserved deliberately;
            # curing it is a separate, priced behaviour change.
            self.assertIn('interest rate" or "fixed rate', phrases)
            self.assertIn('foreign exchange" near(3) "hedge', phrases)
            self.assertNotIn("interest rate", phrases)
            self.assertNotIn("hedge", phrases)

    def test_phrase_extract_string_lists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "eq.json"
            path.write_text(
                json.dumps(
                    {
                        "eq": {"regex": ["alpha", "beta"], "n": 2},
                        "top": ["gamma"],
                    }
                ),
                encoding="utf-8",
            )
            extract = load_phrase_extract(path)
            lists = extract.string_lists()
            self.assertEqual(lists["eq.regex"], ["alpha", "beta"])
            self.assertEqual(lists["top"], ["gamma"])
            self.assertEqual(extract.data["eq"]["n"], 2)


class HarvestTest(unittest.TestCase):
    def test_harvest_deposits_hits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "store"
            client = HarvestClient(
                lambda q: [{"key": "hit-1", "form": "F1", "snippet": "s"}]
            )
            tip = client.harvest("derivatives", store_root=root)
            catalog = Catalog(root, specs={"hits": HITS_SPEC})
            self.assertEqual(catalog.tip(), tip)
            row = catalog.fetch("hits", "hit-1")
            self.assertEqual(row["form"], "F1")
            prov = catalog.provenance()
            self.assertEqual(prov[0]["origin"], "harvest")


class TemplateTest(unittest.TestCase):
    def test_windowed_match(self) -> None:
        spans = build_spans(
            "The fund may enter into. Swap agreements are used.",
            anchor="a",
        )
        engine = TemplateEngine(r"enter into[.\s]+(?P<value>\w+ agreements)")
        self.assertEqual(engine.find(spans, width=1), [])
        matches = engine.find(spans, width=2)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].value, "Swap agreements")


if __name__ == "__main__":
    unittest.main()
