"""Config database proofs: seed, multi-instance shape, export."""

from __future__ import annotations

import inspect
import os
import tempfile
import unittest
from pathlib import Path

from derivative_user.engine.llm.config import (
    DEFAULT_DB_PATH,
    ConfigDB,
    export_seed,
    load_seed,
    seed_database,
)
from derivative_user.engine.llm.models import candidacy_failures
from derivative_user.foundation.paths import RootPaths

ROOT = Path(__file__).resolve().parent.parent.parent
EXAMPLE = ROOT / "derivative_user" / "engine" / "llm" / "llm-config.example.yaml"


class ConfigSeedTest(unittest.TestCase):
    def setUp(self) -> None:
        self.db = ConfigDB(":memory:")
        seed_database(self.db, load_seed(EXAMPLE))

    def tearDown(self) -> None:
        self.db.close()

    def test_example_seed_loads(self) -> None:
        self.assertEqual(len(self.db.instances()), 4)
        self.assertEqual(len(self.db.budgets()), 2)
        self.assertEqual(len(self.db.models()), 3)

    def test_same_provider_many_instances(self) -> None:
        same = [i for i in self.db.instances() if i.provider == "openrouter"]
        self.assertEqual(len(same), 3)
        key_refs = {i.key_ref for i in same}
        self.assertEqual(len(key_refs), 3)
        budgets = {i.budget for i in same}
        self.assertEqual(budgets, {"decision-stage", "census-bulk"})
        paused = [i for i in same if i.status == "paused"]
        self.assertEqual(len(paused), 1)

    def test_keys_are_references_only(self) -> None:
        for inst in self.db.instances():
            self.assertTrue(
                inst.key_ref.startswith(("env:", "vault:")),
                f"key_ref is not a reference: {inst.instance}",
            )

    def test_export_round_trips(self) -> None:
        seed = load_seed(EXAMPLE)
        exported = export_seed(self.db)
        self.assertEqual(exported["budgets"], seed["budgets"])
        by_id = {m["id"]: m for m in exported["models"]}
        self.assertEqual(by_id, {m["id"]: m for m in seed["models"]})
        by_name = {i["instance"]: i for i in exported["provider_instances"]}
        self.assertEqual(
            by_name, {i["instance"]: i for i in seed["provider_instances"]}
        )

    def test_candidacy_facts(self) -> None:
        jev = self.db.model("jev")
        self.assertEqual(candidacy_failures(jev), [])
        turbo = self.db.model("schematron-turbo")
        self.assertTrue(candidacy_failures(turbo))


class DefaultPathTest(unittest.TestCase):
    def test_default_db_path_is_the_canonical_root_path(self) -> None:
        self.assertEqual(DEFAULT_DB_PATH, RootPaths.discover().llm_db)
        self.assertTrue(DEFAULT_DB_PATH.is_absolute())

    def test_default_db_path_ignores_cwd(self) -> None:
        # The default derives from the tree root, not the
        # working directory: re-deriving elsewhere agrees.
        with tempfile.TemporaryDirectory() as other:
            previous = os.getcwd()
            os.chdir(other)
            try:
                self.assertEqual(RootPaths.discover().llm_db, DEFAULT_DB_PATH)
            finally:
                os.chdir(previous)

    def test_config_db_default_is_the_module_default(self) -> None:
        default = inspect.signature(ConfigDB.__init__).parameters["path"].default
        self.assertEqual(default, DEFAULT_DB_PATH)


if __name__ == "__main__":
    unittest.main()
