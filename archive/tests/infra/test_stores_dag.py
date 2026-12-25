"""DAG store proofs: publish CAS, lineage, pruning, chunking, memory."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pyarrow as pa

from derivative_user.infra.stores.build import build_node
from derivative_user.infra.stores.catalog import BrokenLineageError, Catalog
from derivative_user.infra.stores.manifest import ParentRef
from derivative_user.infra.stores.publish import StaleTipError, publish_node, read_tip
from derivative_user.infra.stores.relations import RelationSpec
from derivative_user.infra.stores.resources import derive_memory_budget

SCHEMA = pa.schema([("key", pa.string()), ("body", pa.string())])
SPEC = RelationSpec(name="bodies", key_column="key", schema=SCHEMA, max_rows_per_part=2)
SPECS = {"bodies": SPEC}


def _table(rows: list[tuple[str, str]]) -> pa.Table:
    return pa.Table.from_pylist([{"key": k, "body": b} for k, b in rows], schema=SCHEMA)


def _publish(root: Path, rows, parents=(), provenance=()):
    manifest, staged = build_node(
        root,
        relations={"bodies": _table(rows)},
        specs=SPECS,
        parents=parents,
        provenance=provenance,
    )
    publish_node(root, manifest, staged)
    return manifest


class DagStoreTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "store"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_publish_and_fetch_with_shadowing(self) -> None:
        first = _publish(
            self.root,
            [("k-a", "old-a"), ("k-b", "body-b"), ("k-c", "body-c")],
            provenance=[
                {
                    "relation": "bodies",
                    "record_key": "k-a",
                    "origin": "capture",
                    "note": "first",
                }
            ],
        )
        parent = ParentRef(first.snapshot_id, first.manifest_sha256)
        second = _publish(self.root, [("k-a", "new-a")], parents=[parent])
        self.assertEqual(read_tip(self.root), second.snapshot_id)
        catalog = Catalog(self.root, specs=SPECS)
        self.assertEqual(catalog.fetch("bodies", "k-a")["body"], "new-a")
        self.assertEqual(catalog.fetch("bodies", "k-b")["body"], "body-b")
        self.assertIsNone(catalog.fetch("bodies", "k-missing"))
        self.assertTrue(catalog.verify_node(first.snapshot_id))
        prov = catalog.provenance()
        self.assertEqual(len(prov), 1)
        self.assertEqual(prov[0]["origin"], "capture")

    def test_stale_tip_publish_refused(self) -> None:
        first = _publish(self.root, [("k-a", "one")])
        parent = ParentRef(first.snapshot_id, first.manifest_sha256)
        second = _publish(self.root, [("k-a", "two")], parents=[parent])
        manifest, staged = build_node(
            self.root,
            relations={"bodies": _table([("k-a", "three")])},
            specs=SPECS,
            parents=[parent],
        )
        with self.assertRaises(StaleTipError):
            publish_node(self.root, manifest, staged)
        self.assertEqual(read_tip(self.root), second.snapshot_id)

    def test_broken_lineage_fails_closed(self) -> None:
        ghost = ParentRef("0" * 64, "0" * 64)
        manifest, staged = build_node(
            self.root,
            relations={"bodies": _table([("k-a", "x")])},
            specs=SPECS,
            parents=[ghost],
        )
        # Publish onto an empty tip is allowed; reading must fail closed.
        publish_node(self.root, manifest, staged, expected_parent_id=None)
        catalog = Catalog(self.root, specs=SPECS)
        with self.assertRaises(BrokenLineageError):
            catalog.fetch("bodies", "k-a")

    def test_fetch_prunes_parts_by_key_bounds(self) -> None:
        rows = [(f"k-{i:02d}", f"body-{i}") for i in range(6)]
        _publish(self.root, rows)
        catalog = Catalog(self.root, specs=SPECS)
        row = catalog.fetch("bodies", "k-05")
        self.assertEqual(row["body"], "body-5")
        self.assertEqual(catalog.last_fetch["parts_read"], 1)
        self.assertEqual(catalog.last_fetch["row_groups_read"], 1)

    def test_chunked_iteration_is_bounded_and_shadowed(self) -> None:
        first = _publish(self.root, [("k-a", "old"), ("k-b", "b"), ("k-c", "c")])
        parent = ParentRef(first.snapshot_id, first.manifest_sha256)
        _publish(self.root, [("k-a", "new")], parents=[parent])
        catalog = Catalog(self.root, specs=SPECS)
        chunks = list(catalog.iter_chunks("bodies", chunk_rows=2))
        self.assertTrue(all(c.num_rows <= 2 for c in chunks))
        seen = [r["key"] for c in chunks for r in c.to_pylist()]
        self.assertEqual(sorted(seen), ["k-a", "k-b", "k-c"])
        bodies = {r["key"]: r["body"] for c in chunks for r in c.to_pylist()}
        self.assertEqual(bodies["k-a"], "new")


class PeakMemoryTest(unittest.TestCase):
    def test_fetch_peak_under_derived_ceiling(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "store"
            import random
            import string

            def body(i: int) -> str:
                rng = random.Random(1000 + i)
                return "".join(rng.choices(string.ascii_lowercase, k=32768))

            big = body(39)
            rows = [(f"specimen-{i:04d}", body(i)) for i in range(40)]
            manifest, staged = build_node(
                root,
                relations={"bodies": _table(rows)},
                specs={
                    "bodies": RelationSpec(
                        name="bodies",
                        key_column="key",
                        schema=SCHEMA,
                        max_rows_per_part=4,
                    )
                },
            )
            publish_node(root, manifest, staged)
            store_bytes = sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
            self.assertGreater(store_bytes, 20 * len(big))
            script = (
                "import resource, sys\n"
                "sys.path.insert(0, sys.argv[1])\n"
                "import pyarrow as pa\n"
                "from derivative_user.infra.stores.catalog import Catalog\n"
                "from derivative_user.infra.stores.relations import RelationSpec\n"
                "schema = pa.schema([('key', pa.string()), ('body', pa.string())])\n"
                "spec = RelationSpec(name='bodies', key_column='key',"
                " schema=schema, max_rows_per_part=4)\n"
                "catalog = Catalog(sys.argv[2], specs={'bodies': spec})\n"
                "row = catalog.fetch('bodies', 'specimen-0039')\n"
                "print(len(row['body']))\n"
                "print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)\n"
                "print(catalog.last_fetch['parts_read'])\n"
            )
            repo_root = Path(__file__).resolve().parent.parent.parent
            out = subprocess.run(
                [sys.executable, "-c", script, str(repo_root), str(root)],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.splitlines()
            self.assertEqual(int(out[0]), len(big))
            self.assertEqual(int(out[2]), 1)
            peak_bytes = int(out[1]) * 1024
            ceiling = derive_memory_budget(fraction=0.25)
            self.assertLess(peak_bytes, ceiling)


if __name__ == "__main__":
    unittest.main()
