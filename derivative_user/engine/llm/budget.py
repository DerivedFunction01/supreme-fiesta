"""Budget enforcement and the spend ledger.

A budget profile is policy data the caller names: a per-decision
ceiling and a per-run cap. The client refuses past the cap (or routes
to readers, when the profile says so). Every call — served, refused
for price, or failed — is a ledger row, so a run's spend is accounted
per instance and per model.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from derivative_user.engine.llm.config import BudgetProfile, ConfigDB


class BudgetExceeded(RuntimeError):
    """A call would breach its budget profile.

    Carries the profile's on_cap disposition so the client can apply
    it: 'refuse' propagates; 'route-to-readers' becomes a routed
    decision with no provider call.
    """

    def __init__(self, message: str, *, on_cap: str) -> None:
        super().__init__(message)
        self.on_cap = on_cap


@dataclass(frozen=True, slots=True)
class LedgerEntry:
    run_id: str
    instance: str
    model: str
    cost_usd: float
    latency_ms: float
    error_class: str | None


def _now() -> str:
    return datetime.now(UTC).isoformat()


class SpendLedger:
    def __init__(self, db: ConfigDB) -> None:
        self._db = db

    def record(self, entry: LedgerEntry) -> None:
        self._db.connection.execute(
            "INSERT INTO spend_ledger"
            " (run_id, instance, model, cost_usd, latency_ms, error_class,"
            "  created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                entry.run_id,
                entry.instance,
                entry.model,
                entry.cost_usd,
                entry.latency_ms,
                entry.error_class,
                _now(),
            ),
        )
        self._db.connection.commit()

    def run_spend(self, run_id: str) -> float:
        row = self._db.connection.execute(
            "SELECT COALESCE(SUM(cost_usd), 0) AS s FROM spend_ledger WHERE run_id = ?",
            (run_id,),
        ).fetchone()
        return float(row["s"])

    def instance_spend(self, run_id: str, instance: str) -> float:
        row = self._db.connection.execute(
            "SELECT COALESCE(SUM(cost_usd), 0) AS s FROM spend_ledger"
            " WHERE run_id = ? AND instance = ?",
            (run_id, instance),
        ).fetchone()
        return float(row["s"])

    def entries(self, run_id: str) -> list[LedgerEntry]:
        rows = self._db.connection.execute(
            "SELECT * FROM spend_ledger WHERE run_id = ? ORDER BY id", (run_id,)
        ).fetchall()
        return [
            LedgerEntry(
                run_id=r["run_id"],
                instance=r["instance"],
                model=r["model"],
                cost_usd=r["cost_usd"],
                latency_ms=r["latency_ms"],
                error_class=r["error_class"],
            )
            for r in rows
        ]


def check_price(profile: BudgetProfile, model_cost: float) -> None:
    if model_cost > profile.per_decision_max_usd:
        raise BudgetExceeded(
            f"per-decision cost {model_cost} exceeds ceiling"
            f" {profile.per_decision_max_usd} of profile {profile.name}",
            on_cap=profile.on_cap,
        )


def check_run_cap(profile: BudgetProfile, spent: float, model_cost: float) -> None:
    if spent + model_cost > profile.per_run_cap_usd:
        raise BudgetExceeded(
            f"run spend {spent} + {model_cost} exceeds cap"
            f" {profile.per_run_cap_usd} of profile {profile.name}",
            on_cap=profile.on_cap,
        )
