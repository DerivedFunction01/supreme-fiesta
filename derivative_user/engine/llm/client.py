"""The decision client.

A caller names a provider instance (or a budget profile) and a
model; the client checks candidacy and budget before any call,
assembles the prompt, calls the instance's provider adapter, records
the spend in the ledger and the decision in the run record, and
applies the routing bar. A recorded run replays from (model,
assembly version, span set) with zero provider calls.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import UTC, datetime

from derivative_user.engine.llm.budget import (
    BudgetExceeded,
    LedgerEntry,
    SpendLedger,
    check_price,
    check_run_cap,
)
from derivative_user.engine.llm.config import ConfigDB, ProviderInstance
from derivative_user.engine.llm.models import candidacy_failures
from derivative_user.engine.llm.prompts import assemble
from derivative_user.engine.llm.providers import DecisionRequest, Provider
from derivative_user.engine.llm.routing import READERS, RoutingPolicy


class NotCandidateError(RuntimeError):
    """The named model fails the registry's candidacy facts."""


class NoInstanceError(RuntimeError):
    """No active instance can serve the named model and budget."""


@dataclass(frozen=True, slots=True)
class Decision:
    run_id: str
    instance: str
    model: str
    label: str
    probability: float
    route: str
    assembly_version: str
    span_set_sha256: str
    cost_usd: float


class DecisionClient:
    def __init__(
        self,
        db: ConfigDB,
        providers: dict[str, Provider],
        *,
        routing: RoutingPolicy | None = None,
    ) -> None:
        self._db = db
        self._providers = providers
        self._routing = routing or RoutingPolicy()
        self._ledger = SpendLedger(db)

    @property
    def ledger(self) -> SpendLedger:
        return self._ledger

    def _resolve_instance(
        self, *, instance: str | None, budget: str | None, model_id: str
    ) -> ProviderInstance:
        if instance is not None:
            inst = self._db.instance(instance)
            if inst.status != "active":
                raise NoInstanceError(f"instance is not active: {instance}")
            if model_id not in inst.models:
                raise NoInstanceError(
                    f"model {model_id} not in allowlist of instance {instance}"
                )
            return inst
        if budget is None:
            raise NoInstanceError("name an instance or a budget profile")
        model = self._db.model(model_id)
        for inst in self._db.instances():
            if inst.budget != budget or inst.status != "active":
                continue
            if model_id not in inst.models:
                continue
            profile = self._db.budget(inst.budget)
            if model.tier not in profile.tier_allowlist:
                continue
            return inst
        raise NoInstanceError(
            f"no active instance serves model {model_id} under budget {budget}"
        )

    def decide(
        self,
        *,
        run_id: str,
        model_id: str,
        rules_text: str,
        spans: tuple[str, ...],
        anchor: str,
        instance: str | None = None,
        budget: str | None = None,
    ) -> Decision:
        model = self._db.model(model_id)
        failures = candidacy_failures(model)
        if failures:
            raise NotCandidateError(
                f"model {model_id} fails candidacy: {'; '.join(failures)}"
            )
        inst = self._resolve_instance(
            instance=instance, budget=budget, model_id=model_id
        )
        profile = self._db.budget(inst.budget)
        if model.tier not in profile.tier_allowlist:
            raise BudgetExceeded(
                f"tier {model.tier} not in allowlist of profile {profile.name}",
                on_cap=profile.on_cap,
            )
        prompt = assemble(rules_text, spans, anchor=anchor)
        try:
            check_price(profile, model.cost_per_decision_usd)
            check_run_cap(
                profile,
                self._ledger.run_spend(run_id),
                model.cost_per_decision_usd,
            )
        except BudgetExceeded as exc:
            self._ledger.record(
                LedgerEntry(run_id, inst.instance, model_id, 0.0, 0.0, "budget")
            )
            if exc.on_cap == "route-to-readers":
                return self._record(
                    run_id,
                    inst,
                    model_id,
                    label="",
                    probability=0.0,
                    route=READERS,
                    prompt=prompt,
                    cost=0.0,
                )
            raise
        provider = self._providers.get(inst.provider)
        if provider is None:
            raise NoInstanceError(f"no adapter for provider: {inst.provider}")
        started = time.monotonic()
        try:
            result = provider.decide(
                inst,
                DecisionRequest(
                    provider_model=model.provider_model,
                    prompt=prompt.text,
                    span_set_sha256=prompt.span_set_sha256,
                ),
            )
        except Exception:
            self._ledger.record(
                LedgerEntry(
                    run_id,
                    inst.instance,
                    model_id,
                    0.0,
                    (time.monotonic() - started) * 1000.0,
                    "provider-error",
                )
            )
            raise
        latency_ms = (time.monotonic() - started) * 1000.0
        self._ledger.record(
            LedgerEntry(
                run_id,
                inst.instance,
                model_id,
                model.cost_per_decision_usd,
                latency_ms,
                None,
            )
        )
        probability = float(result.probabilities.get(result.label, 0.0))
        return self._record(
            run_id,
            inst,
            model_id,
            label=result.label,
            probability=probability,
            route=self._routing.route(probability),
            prompt=prompt,
            cost=model.cost_per_decision_usd,
        )

    def _record(
        self, run_id, inst, model_id, *, label, probability, route, prompt, cost
    ) -> Decision:
        self._db.connection.execute(
            "INSERT OR REPLACE INTO runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                run_id,
                inst.instance,
                model_id,
                prompt.assembly_version,
                prompt.span_set_sha256,
                label,
                probability,
                route,
                datetime.now(UTC).isoformat(),
            ),
        )
        self._db.connection.commit()
        return Decision(
            run_id=run_id,
            instance=inst.instance,
            model=model_id,
            label=label,
            probability=probability,
            route=route,
            assembly_version=prompt.assembly_version,
            span_set_sha256=prompt.span_set_sha256,
            cost_usd=cost,
        )

    def replay(
        self, run_id: str, *, rules_text: str, spans_by_hash: dict[str, tuple[str, ...]]
    ) -> list[Decision]:
        """Reproduce a run's decisions from its record, provider-free.

        spans_by_hash maps each recorded span-set hash to its spans;
        the assembly is recomputed and must match the recorded
        assembly version, and the routing bar is re-applied to the
        recorded probabilities.
        """
        rows = self._db.connection.execute(
            "SELECT * FROM runs WHERE run_id = ? ORDER BY span_set_sha256",
            (run_id,),
        ).fetchall()
        out: list[Decision] = []
        for row in rows:
            spans = spans_by_hash[row["span_set_sha256"]]
            prompt = assemble(rules_text, spans, anchor="")
            if (
                prompt.assembly_version.split("-tmpl-")[0]
                != (row["assembly_version"].split("-tmpl-")[0])
            ):
                raise ValueError(
                    "recorded assembly does not reproduce from the rules register"
                )
            route = self._routing.route(float(row["probability"]))
            if route != row["route"]:
                raise ValueError("recorded route does not reproduce")
            out.append(
                Decision(
                    run_id=run_id,
                    instance=row["instance"],
                    model=row["model"],
                    label=row["label"],
                    probability=float(row["probability"]),
                    route=route,
                    assembly_version=row["assembly_version"],
                    span_set_sha256=row["span_set_sha256"],
                    cost_usd=self._db.model(row["model"]).cost_per_decision_usd,
                )
            )
        return out
