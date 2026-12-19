"""Hit cache store, ingest legs, and the query compiler.

Synthetic leaves and documents only — the finalized tree carries no
programme data. All tests run offline against an in-memory DuckDB.
"""

from __future__ import annotations

import unittest

from derivative_user.engine.families.harvest import ingest_efts_shard, ingest_regex_leaf
from derivative_user.engine.families.hitcache import (
    AmbiguityError,
    NearRefusedError,
    ProvenanceError,
    _within_width,
    evaluate,
    parse,
    project_keys,
)
from derivative_user.infra.stores.hitcache import HitCache

SNAP = "snap-1"
STAMP = "2026-01-01T00:00:00Z"


def efts_cache() -> HitCache:
    """Leaves a and b over two snapshots: a = doc-1, doc-2, doc-3 (doc-3 is a
    10-K/A txt filing); b = doc-2, doc-3, doc-4; universe: doc-1 .. doc-5.
    """
    cache = HitCache(":memory:")
    rows_a = [
        {
            "doc_id": "doc-1",
            "adsh": "adsh-1",
            "ciks": ["111"],
            "form_doc": "10-K",
            "file_type": "htm",
            "file_date": "2024-02-01",
        },
        {
            "doc_id": "doc-2",
            "adsh": "adsh-2",
            "ciks": ["222", "999"],
            "form_doc": "10-K",
            "file_type": "htm",
            "file_date": "2024-03-01",
        },
        {
            "doc_id": "doc-3",
            "adsh": "adsh-3",
            "ciks": ["333"],
            "form_doc": "10-K/A",
            "file_type": "txt",
            "file_date": "2025-01-15",
        },
    ]
    rows_b = [
        {
            "doc_id": "doc-2",
            "adsh": "adsh-2",
            "ciks": ["222"],
            "form_doc": "10-K",
            "file_type": "htm",
            "file_date": "2024-03-01",
        },
        {
            "doc_id": "doc-3",
            "adsh": "adsh-3",
            "ciks": ["333"],
            "form_doc": "10-K/A",
            "file_type": "txt",
            "file_date": "2025-01-15",
        },
        {
            "doc_id": "doc-4",
            "adsh": "adsh-4",
            "ciks": ["444"],
            "form_doc": "10-Q",
            "file_type": "htm",
            "file_date": "2024-06-01",
        },
    ]
    ingest_efts_shard(cache, rows_a, leaf_id="a", snapshot_id=SNAP, harvested_at=STAMP)
    ingest_efts_shard(cache, rows_b, leaf_id="b", snapshot_id=SNAP, harvested_at=STAMP)
    cache.set_universe(SNAP, ["doc-1", "doc-2", "doc-3", "doc-4", "doc-5"])
    return cache


class StoreTest(unittest.TestCase):
    def test_efts_ingest_and_fetch(self) -> None:
        cache = efts_cache()
        self.assertEqual(cache.leaf_status("a", "efts", SNAP), 3)
        self.assertIsNone(cache.leaf_status("nope", "efts", SNAP))
        rows = cache.fetch_postings("a", "efts", SNAP)
        self.assertEqual([r["doc_id"] for r in rows], ["doc-1", "doc-2", "doc-3"])
        # A multi-cik row writes the first cik.
        self.assertEqual(rows[1]["cik"], "222")
        self.assertEqual(str(rows[0]["file_date"]), "2024-02-01")
        self.assertEqual(
            cache.universe(SNAP), ["doc-1", "doc-2", "doc-3", "doc-4", "doc-5"]
        )

    def test_fetch_filters_pushdown(self) -> None:
        cache = efts_cache()
        rows = cache.fetch_postings("a", "efts", SNAP, {"form_doc": "10-K"})
        self.assertEqual([r["doc_id"] for r in rows], ["doc-1", "doc-2"])
        rows = cache.fetch_postings("a", "efts", SNAP, {"file_date_min": "2024-06-01"})
        self.assertEqual([r["doc_id"] for r in rows], ["doc-3"])
        rows = cache.fetch_postings("a", "efts", SNAP, {"file_type": ["txt", "xml"]})
        self.assertEqual([r["doc_id"] for r in rows], ["doc-3"])

    def test_harvested_at_is_typed_timestamp(self) -> None:
        from datetime import datetime

        cache = efts_cache()
        info = cache.leaf_info("a", "efts", SNAP)
        self.assertIsNotNone(info)
        stamp = info["harvested_at"]
        self.assertIsInstance(stamp, datetime)
        self.assertEqual(stamp.replace(tzinfo=None), datetime(2026, 1, 1))
        self.assertEqual(info["hit_count"], 3)
        self.assertIsNone(cache.leaf_info("nope", "efts", SNAP))
        # A datetime object is accepted directly, too.
        cache.register_leaf("b", "expr", "efts", SNAP, datetime(2026, 2, 3, 4, 5, 6), 7)
        info_b = cache.leaf_info("b", "efts", SNAP)
        self.assertEqual(info_b["harvested_at"], datetime(2026, 2, 3, 4, 5, 6))

    def test_spans_refuse_efts(self) -> None:
        cache = HitCache(":memory:")
        with self.assertRaises(ValueError):
            cache.add_spans(
                [
                    {
                        "leaf_id": "a",
                        "source": "efts",
                        "snapshot_id": SNAP,
                        "doc_id": "doc-1",
                        "start_tok": 0,
                        "end_tok": 1,
                    }
                ]
            )


class RegexIngestTest(unittest.TestCase):
    def test_spans_in_token_offsets(self) -> None:
        cache = HitCache(":memory:")
        bodies = [
            ("doc-1", "alpha beta gamma beta delta"),
            ("doc-2", "nothing here at all"),
            ("doc-3", "beta at start and beta again"),
        ]
        count = ingest_regex_leaf(
            cache, "rb", r"beta", bodies, snapshot_id=SNAP, harvested_at=STAMP
        )
        self.assertEqual(count, 2)
        self.assertEqual(cache.leaf_status("rb", "regex", SNAP), 2)
        spans = cache.fetch_spans("rb", "regex", SNAP)
        self.assertEqual(
            spans,
            [
                ("doc-1", 1, 2),
                ("doc-1", 3, 4),
                ("doc-3", 0, 1),
                ("doc-3", 4, 5),
            ],
        )
        rows = cache.fetch_postings("rb", "regex", SNAP)
        self.assertEqual([r["doc_id"] for r in rows], ["doc-1", "doc-3"])

    def test_multiword_match_span(self) -> None:
        cache = HitCache(":memory:")
        bodies = [("doc-1", "the quick brown fox jumps")]
        ingest_regex_leaf(
            cache,
            "phrase",
            r"quick\s+brown",
            bodies,
            snapshot_id=SNAP,
            harvested_at=STAMP,
        )
        self.assertEqual(cache.fetch_spans("phrase", "regex", SNAP), [("doc-1", 1, 3)])


class CompilerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.cache = efts_cache()

    def docs(self, expression: str, **kwargs) -> frozenset[str] | None:
        result = evaluate(
            self.cache, expression, source="efts", snapshot_id=SNAP, **kwargs
        )
        return result.documents

    def test_and_or(self) -> None:
        self.assertEqual(self.docs("a AND b"), frozenset({"doc-2", "doc-3"}))
        self.assertEqual(
            self.docs("a OR b"),
            frozenset({"doc-1", "doc-2", "doc-3", "doc-4"}),
        )

    def test_not_binary_and_unary(self) -> None:
        self.assertEqual(self.docs("a NOT b"), frozenset({"doc-1"}))
        self.assertEqual(self.docs("NOT a"), frozenset({"doc-4", "doc-5"}))
        self.assertEqual(self.docs("(a OR b) NOT a"), frozenset({"doc-4"}))

    def test_precedence_and_quoting(self) -> None:
        # AND binds tighter than OR; NOT tighter than AND.
        self.assertEqual(
            self.docs("a OR b AND a"), frozenset({"doc-1", "doc-2", "doc-3"})
        )
        self.assertEqual(self.docs("'a' AND 'b'"), frozenset({"doc-2", "doc-3"}))
        ast = parse("a AND b")
        result = evaluate(self.cache, ast, source="efts", snapshot_id=SNAP)
        self.assertEqual(result.documents, frozenset({"doc-2", "doc-3"}))
        self.assertEqual(result.missing, ())
        self.assertEqual(result.source, "efts")

    def test_filter_pushdown(self) -> None:
        self.assertEqual(
            self.docs("a AND b", filters={"form_doc": "10-K"}),
            frozenset({"doc-2"}),
        )
        self.assertEqual(
            self.docs("a OR b", filters={"file_date_min": "2024-06-01"}),
            frozenset({"doc-3", "doc-4"}),
        )

    def test_cache_miss_is_named(self) -> None:
        result = evaluate(self.cache, "a AND ghost", source="efts", snapshot_id=SNAP)
        self.assertIsNone(result.documents)
        self.assertEqual(result.missing, ("ghost",))

    def test_near_refused_for_efts(self) -> None:
        with self.assertRaises(NearRefusedError):
            evaluate(self.cache, "a NEAR(3) b", source="efts", snapshot_id=SNAP)


class RegexCompilerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.cache = HitCache(":memory:")
        ingest_regex_leaf(
            self.cache,
            "x",
            r"alpha",
            [
                ("doc-1", "alpha one two three beta"),
                ("doc-2", "alpha beta"),
                ("doc-3", "alpha one two three four five beta"),
            ],
            snapshot_id=SNAP,
            harvested_at=STAMP,
        )
        ingest_regex_leaf(
            self.cache,
            "y",
            r"beta",
            [
                ("doc-1", "alpha one two three beta"),
                ("doc-2", "alpha beta"),
                ("doc-3", "alpha one two three four five beta"),
            ],
            snapshot_id=SNAP,
            harvested_at=STAMP,
        )

    def test_near_exactness(self) -> None:
        # doc-1: alpha tok 0, beta tok 4 -> gap 3. doc-2: gap 0.
        # doc-3: beta tok 6 -> gap 5.
        result = evaluate(self.cache, "x NEAR(3) y", source="regex", snapshot_id=SNAP)
        self.assertEqual(result.documents, frozenset({"doc-1", "doc-2"}))
        result = evaluate(self.cache, "x NEAR(5) y", source="regex", snapshot_id=SNAP)
        self.assertEqual(result.documents, frozenset({"doc-1", "doc-2", "doc-3"}))
        result = evaluate(self.cache, "x NEAR(0) y", source="regex", snapshot_id=SNAP)
        self.assertEqual(result.documents, frozenset({"doc-2"}))


class ProvenanceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.cache = efts_cache()
        ingest_regex_leaf(
            self.cache,
            "rb",
            r"beta",
            [("doc-2", "beta here"), ("doc-9", "beta there")],
            snapshot_id=SNAP,
            harvested_at=STAMP,
        )

    def test_unstated_mix_raises(self) -> None:
        with self.assertRaises(ProvenanceError):
            evaluate(self.cache, "a AND rb", source="efts", snapshot_id=SNAP)

    def test_stated_mix_evaluates(self) -> None:
        result = evaluate(self.cache, "MIX a AND rb", source="efts", snapshot_id=SNAP)
        self.assertEqual(result.documents, frozenset({"doc-2"}))
        self.assertEqual(result.source, "mix")

    def test_mix_near_with_efts_side_refused(self) -> None:
        with self.assertRaises(NearRefusedError):
            evaluate(self.cache, "MIX a NEAR(3) rb", source="efts", snapshot_id=SNAP)

    def test_mix_unregistered_leaf_is_named_miss(self) -> None:
        # EQ-23b under MIX: a leaf registered under no source is a named miss
        # in the result, uniform with the non-MIX path - no exception escapes.
        result = evaluate(
            self.cache, "MIX a AND ghost", source="efts", snapshot_id=SNAP
        )
        self.assertIsNone(result.documents)
        self.assertEqual(result.missing, ("ghost",))
        self.assertEqual(result.source, "mix")

    def test_mix_ambiguous_leaf(self) -> None:
        ingest_regex_leaf(
            self.cache,
            "a",
            r"alpha",
            [("doc-1", "alpha")],
            snapshot_id=SNAP,
            harvested_at=STAMP,
        )
        with self.assertRaises(AmbiguityError):
            evaluate(self.cache, "MIX a AND b", source="efts", snapshot_id=SNAP)


class SpanGapWidthTest(unittest.TestCase):
    """ENear span width, band 7-10 (G2G-006): span gap over token spans,
    caught iff gap <= width; a gap in 7-10 misses 6, is caught at 10."""

    def test_gaps_7_to_10_miss_6_and_hit_10(self) -> None:
        for gap in (7, 8, 9, 10):
            a = [(0, 1)]
            b = [(1 + gap, 2 + gap)]
            self.assertFalse(_within_width(a, b, 6), f"gap {gap} at width 6")
            self.assertTrue(_within_width(a, b, 10), f"gap {gap} at width 10")

    def test_gap_boundaries_6_and_11(self) -> None:
        self.assertTrue(_within_width([(0, 1)], [(7, 8)], 6))
        self.assertFalse(_within_width([(0, 1)], [(12, 13)], 10))
        self.assertTrue(_within_width([(0, 1)], [(12, 13)], 15))

    def test_start_distance_10_span_gap_9(self) -> None:
        # Lane E's discriminating pair: start-distance 10, span gap 9.
        # Missed at widths 6 and 8, caught at 10.
        a = [(0, 1)]
        b = [(10, 11)]
        self.assertEqual(max(0, max(0, 10) - min(1, 11)), 9)
        for width in (6, 8):
            self.assertFalse(_within_width(a, b, width))
        self.assertTrue(_within_width(a, b, 10))

    def test_start_distance_8_span_gap_within_6(self) -> None:
        # Converse: starts 8 apart (start-distance misses at width 6)
        # but gap only 3, so span gap catches it at 6; the metrics differ.
        a = [(0, 5)]
        b = [(8, 9)]
        self.assertEqual(8 - 0, 8)
        self.assertEqual(max(0, max(0, 8) - min(5, 9)), 3)
        self.assertTrue(_within_width(a, b, 6))

    def test_public_near_over_gap_9_spans(self) -> None:
        # The gap-9 pair through the public NEAR form: NEAR(6) and
        # NEAR(8) miss the document, NEAR(10) catches it.
        cache = HitCache(":memory:")
        body = " ".join(["alpha"] + [f"f{i}" for i in range(9)] + ["beta"])
        bodies = [("doc-1", body)]
        ingest_regex_leaf(
            cache, "x", r"alpha", bodies, snapshot_id=SNAP, harvested_at=STAMP
        )
        ingest_regex_leaf(
            cache, "y", r"beta", bodies, snapshot_id=SNAP, harvested_at=STAMP
        )
        self.assertEqual(cache.fetch_spans("x", "regex", SNAP), [("doc-1", 0, 1)])
        self.assertEqual(cache.fetch_spans("y", "regex", SNAP), [("doc-1", 10, 11)])
        for width in (6, 8):
            result = evaluate(
                cache, f"x NEAR({width}) y", source="regex", snapshot_id=SNAP
            )
            self.assertEqual(result.documents, frozenset())
        result = evaluate(cache, "x NEAR(10) y", source="regex", snapshot_id=SNAP)
        self.assertEqual(result.documents, frozenset({"doc-1"}))


class ProjectKeysTest(unittest.TestCase):
    def test_projection_with_drop(self) -> None:
        keys, dropped = project_keys(
            frozenset({"doc-1", "doc-2", "doc-3"}),
            {"doc-1": ("111", 2024), "doc-2": ("222", 2024)},
        )
        self.assertEqual(keys, {("111", 2024), ("222", 2024)})
        self.assertEqual(dropped, 1)


if __name__ == "__main__":
    unittest.main()
