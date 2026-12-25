"""Client proofs: budget enforcement, instance charging, replay."""

from __future__ import annotations

import unittest

from derivative_user.engine.llm.budget import BudgetExceeded
from derivative_user.engine.llm.client import DecisionClient, NotCandidateError
from derivative_user.engine.llm.config import ConfigDB, seed_database
from derivative_user.engine.llm.providers import FakeProvider
from derivative_user.engine.llm.routing import RoutingPolicy

RULES = "Decide whether the span carries the instrument.\n"
SPANS_A = ("The fund may enter into swap agreements.",)
SPANS_B = ("Interest is payable each quarter.", "See note four.")

SEED = {
    "budgets": {
        "tight": {
            "per_decision_max_usd": 0.005,
            "per_run_cap_usd": 0.0005,
            "tier_allowlist": ["cheap"],
            "on_cap": "refuse",
        },
        "roomy": {
            "per_decision_max_usd": 0.005,
            "per_run_cap_usd": 10.0,
            "tier_allowlist": ["cheap"],
            "on_cap": "refuse",
        },
        "stingy": {
            "per_decision_max_usd": 0.0001,
            "per_run_cap_usd": 10.0,
            "tier_allowlist": ["cheap"],
            "on_cap": "refuse",
        },
    },
    "provider_instances": [
        {
            "instance": "fake-a",
            "provider": "fake",
            "key_ref": "env:FAKE_KEY_A",
            "budget": "tight",
            "models": ["jev"],
            "status": "active",
        },
        {
            "instance": "fake-b",
            "provider": "fake",
            "key_ref": "env:FAKE_KEY_B",
            "budget": "roomy",
            "models": ["jev"],
            "status": "active",
        },
        {
            "instance": "fake-c",
            "provider": "fake",
            "key_ref": "env:FAKE_KEY_C",
            "budget": "stingy",
            "models": ["jev"],
            "status": "active",
        },
    ],
    "models": [
        {
            "id": "jev",
            "provider_model": "fake/jev",
            "tier": "cheap",
            "cost_per_decision_usd": 0.00041,
            "typed_schema": True,
            "per_type_probabilities": True,
            "probabilities_degenerate": False,
            "candidate": True,
        },
        {
            "id": "turbo",
            "provider_model": "fake/turbo",
            "tier": "cheap",
            "cost_per_decision_usd": 0.00009,
            "typed_schema": True,
            "per_type_probabilities": True,
            "probabilities_degenerate": True,
            "candidate": False,
        },
    ],
}


class ClientTest(unittest.TestCase):
    def setUp(self) -> None:
        self.db = ConfigDB(":memory:")
        seed_database(self.db, SEED)
        self.fake = FakeProvider()
        self.client = DecisionClient(self.db, {"fake": self.fake})

    def tearDown(self) -> None:
        self.db.close()

    def _decide(self, run_id: str, **kw: object):
        kw.setdefault("model_id", "jev")
        kw.setdefault("rules_text", RULES)
        kw.setdefault("spans", SPANS_A)
        kw.setdefault("anchor", "December 31")
        return self.client.decide(run_id=run_id, **kw)  # type: ignore[arg-type]

    def test_decide_records_and_charges_instance(self) -> None:
        decision = self._decide("run-1", instance="fake-a")
        self.assertEqual(decision.instance, "fake-a")
        self.assertEqual(decision.cost_usd, 0.00041)
        entries = self.client.ledger.entries("run-1")
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].instance, "fake-a")
        self.assertEqual(entries[0].cost_usd, 0.00041)
        policy = RoutingPolicy()
        self.assertEqual(decision.route, policy.route(decision.probability))

    def test_multi_instance_same_provider_two_budgets(self) -> None:
        self._decide("run-2", instance="fake-a")
        with self.assertRaises(BudgetExceeded):
            self._decide("run-2", instance="fake-a")
        decision = self._decide("run-2", budget="roomy")
        self.assertEqual(decision.instance, "fake-b")
        charged = {
            e.instance for e in self.client.ledger.entries("run-2") if e.cost_usd > 0
        }
        self.assertEqual(charged, {"fake-a", "fake-b"})

    def test_per_decision_ceiling_refuses(self) -> None:
        with self.assertRaises(BudgetExceeded):
            self._decide("run-3", instance="fake-c")

    def test_non_candidate_refused(self) -> None:
        with self.assertRaises(NotCandidateError):
            self._decide("run-4", instance="fake-a", model_id="turbo")

    def test_replay_reproduces_without_provider_calls(self) -> None:
        first = self._decide("run-5", instance="fake-b", spans=SPANS_A)
        second = self._decide("run-5", instance="fake-b", spans=SPANS_B)
        calls_before = self.fake.calls
        replayed = self.client.replay(
            "run-5",
            rules_text=RULES,
            spans_by_hash={
                first.span_set_sha256: SPANS_A,
                second.span_set_sha256: SPANS_B,
            },
        )
        self.assertEqual(self.fake.calls, calls_before)
        self.assertEqual(len(replayed), 2)
        by_hash = {d.span_set_sha256: d for d in replayed}
        self.assertEqual(by_hash[first.span_set_sha256].label, first.label)
        self.assertEqual(by_hash[second.span_set_sha256].route, second.route)


if __name__ == "__main__":
    unittest.main()
