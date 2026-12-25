"""Harvest family seam proof: the client fires one query through
its transport and deposits the hits on the store. Extracted from
tests/engine/test_families.py with the client seam it serves."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from derivative_user.engine.families.harvest import HITS_SPEC, HarvestClient
from derivative_user.infra.stores.catalog import Catalog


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


if __name__ == "__main__":
    unittest.main()
