"""Register seam proofs: census stability, claim, coverage, gates."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from derivative_user.domain.register.authorize import CompletionAuthorizer
from derivative_user.domain.register.coverage import coverage_report
from derivative_user.domain.register.stage import build_stage_store
from derivative_user.domain.register.store import SqliteRegisterStore, census
from derivative_user.domain.register.triggers import Trigger, TriggerTable
from derivative_user.domain.register.watchdog import supply_watchdog

KEY_A = ("entity-a", 2021, "alpha")
KEY_B = ("entity-b", 2021, "alpha")
KEY_C = ("entity-c", 2022, "beta")


def _filled(store: SqliteRegisterStore) -> SqliteRegisterStore:
    store.set_state(KEY_A, "open")
    store.set_state(KEY_B, "done")
    store.set_state(KEY_C, "open")
    store.record_known(KEY_A, "adjudicated")
    store.enqueue(KEY_A)
    store.enqueue(KEY_B)
    store.enqueue(KEY_C)
    return store


class RegisterStoreTest(unittest.TestCase):
    def test_census_identical_across_reopen(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "register.db"
            store = _filled(SqliteRegisterStore(path))
            before = census(store)
            store.close()
            reopened = SqliteRegisterStore(path)
            after = census(reopened)
            reopened.close()
            self.assertEqual(before, after)

    def test_claim_packets_do_not_overlap(self) -> None:
        store = _filled(SqliteRegisterStore(":memory:"))
        first = store.claim(packet=2)
        second = store.claim(packet=2)
        self.assertEqual(len(first), 2)
        self.assertEqual(len(second), 1)
        self.assertFalse(set(first) & set(second))
        store.complete_claim(first[0])
        self.assertEqual(store.claim(packet=5), [])
        store.close()

    def test_coverage_is_per_class(self) -> None:
        store = _filled(SqliteRegisterStore(":memory:"))
        rows = {r.class_: r for r in coverage_report(store)}
        self.assertFalse(rows["alpha"].covered)
        self.assertEqual(rows["alpha"].terminal, 1)
        self.assertEqual(rows["alpha"].total, 2)
        self.assertFalse(rows["beta"].covered)
        store.set_state(KEY_A, "done")
        store.set_state(KEY_C, "done")
        rows = {r.class_: r for r in coverage_report(store)}
        self.assertTrue(all(r.covered for r in rows.values()))
        store.close()

    def test_completion_requires_authorization(self) -> None:
        store = _filled(SqliteRegisterStore(":memory:"))
        authorizer = CompletionAuthorizer(store)
        with self.assertRaises(PermissionError):
            authorizer.complete(KEY_A)
        authorizer.grant(KEY_A, granted_by="reviewer")
        authorizer.complete(KEY_A)
        self.assertEqual(store.get_state(KEY_A), "done")
        store.close()

    def test_watchdog_reports_shortfall(self) -> None:
        store = _filled(SqliteRegisterStore(":memory:"))
        shortfalls = supply_watchdog(store, minimums={"alpha": 3, "beta": 1})
        self.assertEqual(len(shortfalls), 1)
        self.assertEqual(shortfalls[0].class_, "alpha")
        self.assertEqual(shortfalls[0].pending, 2)
        store.close()

    def test_triggers_fire_on_state(self) -> None:
        store = _filled(SqliteRegisterStore(":memory:"))
        table = TriggerTable(
            [Trigger(name="t-open", class_="beta", state="open", action="draw")]
        )
        fired = table.evaluate(store)
        self.assertEqual(len(fired), 1)
        self.assertEqual(fired[0].key, KEY_C)
        store.close()

    def test_stage_store_manifest_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = _filled(SqliteRegisterStore(":memory:"))
            out = build_stage_store(store, Path(tmp) / "stage")
            import json

            manifest = json.loads((out / "manifest.json").read_text())
            self.assertEqual(manifest["classes"], {"alpha": 2, "beta": 1})
            self.assertEqual(manifest["total"], 3)
            store.close()


if __name__ == "__main__":
    unittest.main()
