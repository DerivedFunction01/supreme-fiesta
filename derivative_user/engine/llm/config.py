"""Configuration database: provider instances, budgets, models.

The database is the runtime source of record. The YAML form is the
human-readable seed and interchange shape: load_seed reads it,
seed_database writes it into the database, export_seed renders the
database back to the same shape, so the two never drift silently.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from derivative_user.engine.llm import schema
from derivative_user.engine.llm.models import ModelEntry

DEFAULT_DB_PATH = Path("var") / "llm" / "llm.db"


@dataclass(frozen=True, slots=True)
class ProviderInstance:
    instance: str
    provider: str
    key_ref: str
    budget: str
    models: tuple[str, ...]
    status: str


@dataclass(frozen=True, slots=True)
class BudgetProfile:
    name: str
    per_decision_max_usd: float
    per_run_cap_usd: float
    tier_allowlist: tuple[str, ...]
    on_cap: str


def load_seed(path: Path) -> dict[str, Any]:
    """Read a YAML seed file into the interchange dict shape."""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"seed file is not a mapping: {path}")
    return data


class ConfigDB:
    """The configuration database over one sqlite3 connection."""

    def __init__(self, path: Path | str = DEFAULT_DB_PATH) -> None:
        self.path = Path(path)
        if str(self.path) != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self._con = sqlite3.connect(self.path)
        self._con.row_factory = sqlite3.Row
        self._con.execute("PRAGMA foreign_keys = ON")
        self._con.executescript(schema.DDL)
        self._con.execute(
            "INSERT OR REPLACE INTO meta(key, value) VALUES ('schema_version', ?)",
            (str(schema.SCHEMA_VERSION),),
        )
        self._con.commit()

    def close(self) -> None:
        self._con.close()

    def __enter__(self) -> ConfigDB:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    @property
    def connection(self) -> sqlite3.Connection:
        return self._con

    # -- instances -------------------------------------------------

    def instances(self) -> list[ProviderInstance]:
        rows = self._con.execute(
            "SELECT * FROM provider_instances ORDER BY instance"
        ).fetchall()
        return [
            ProviderInstance(
                instance=r["instance"],
                provider=r["provider"],
                key_ref=r["key_ref"],
                budget=r["budget"],
                models=tuple(json.loads(r["models"])),
                status=r["status"],
            )
            for r in rows
        ]

    def instance(self, name: str) -> ProviderInstance:
        for inst in self.instances():
            if inst.instance == name:
                return inst
        raise KeyError(f"unknown provider instance: {name}")

    # -- budgets ---------------------------------------------------

    def budgets(self) -> list[BudgetProfile]:
        rows = self._con.execute("SELECT * FROM budgets ORDER BY name").fetchall()
        return [
            BudgetProfile(
                name=r["name"],
                per_decision_max_usd=r["per_decision_max_usd"],
                per_run_cap_usd=r["per_run_cap_usd"],
                tier_allowlist=tuple(json.loads(r["tier_allowlist"])),
                on_cap=r["on_cap"],
            )
            for r in rows
        ]

    def budget(self, name: str) -> BudgetProfile:
        for profile in self.budgets():
            if profile.name == name:
                return profile
        raise KeyError(f"unknown budget profile: {name}")

    # -- models ----------------------------------------------------

    def models(self) -> list[ModelEntry]:
        rows = self._con.execute("SELECT * FROM models ORDER BY id").fetchall()
        return [
            ModelEntry(
                id=r["id"],
                provider_model=r["provider_model"],
                tier=r["tier"],
                cost_per_decision_usd=r["cost_per_decision_usd"],
                typed_schema=bool(r["typed_schema"]),
                per_type_probabilities=bool(r["per_type_probabilities"]),
                probabilities_degenerate=bool(r["probabilities_degenerate"]),
                candidate=bool(r["candidate"]),
            )
            for r in rows
        ]

    def model(self, model_id: str) -> ModelEntry:
        for entry in self.models():
            if entry.id == model_id:
                return entry
        raise KeyError(f"unknown model: {model_id}")


def seed_database(db: ConfigDB, seed: dict[str, Any]) -> None:
    """Load an interchange dict into the database (idempotent)."""
    con = db.connection
    for name, body in sorted((seed.get("budgets") or {}).items()):
        con.execute(
            "INSERT OR REPLACE INTO budgets VALUES (?, ?, ?, ?, ?)",
            (
                name,
                float(body["per_decision_max_usd"]),
                float(body["per_run_cap_usd"]),
                json.dumps(list(body.get("tier_allowlist") or [])),
                str(body.get("on_cap", "refuse")),
            ),
        )
    for body in seed.get("provider_instances") or []:
        con.execute(
            "INSERT OR REPLACE INTO provider_instances VALUES (?, ?, ?, ?, ?, ?)",
            (
                str(body["instance"]),
                str(body["provider"]),
                str(body["key_ref"]),
                str(body["budget"]),
                json.dumps(list(body.get("models") or [])),
                str(body.get("status", "active")),
            ),
        )
    for body in seed.get("models") or []:
        con.execute(
            "INSERT OR REPLACE INTO models VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                str(body["id"]),
                str(body["provider_model"]),
                str(body["tier"]),
                float(body["cost_per_decision_usd"]),
                int(bool(body.get("typed_schema"))),
                int(bool(body.get("per_type_probabilities"))),
                int(bool(body.get("probabilities_degenerate"))),
                int(bool(body.get("candidate"))),
            ),
        )
    con.commit()


def export_seed(db: ConfigDB) -> dict[str, Any]:
    """Render the database back to the YAML interchange shape."""
    return {
        "provider_instances": [
            {
                "instance": i.instance,
                "provider": i.provider,
                "key_ref": i.key_ref,
                "budget": i.budget,
                "models": list(i.models),
                "status": i.status,
            }
            for i in db.instances()
        ],
        "budgets": {
            b.name: {
                "per_decision_max_usd": b.per_decision_max_usd,
                "per_run_cap_usd": b.per_run_cap_usd,
                "tier_allowlist": list(b.tier_allowlist),
                "on_cap": b.on_cap,
            }
            for b in db.budgets()
        },
        "models": [
            {
                "id": m.id,
                "provider_model": m.provider_model,
                "tier": m.tier,
                "cost_per_decision_usd": m.cost_per_decision_usd,
                "typed_schema": m.typed_schema,
                "per_type_probabilities": m.per_type_probabilities,
                "probabilities_degenerate": m.probabilities_degenerate,
                "candidate": m.candidate,
            }
            for m in db.models()
        ],
    }
