"""Schema for the llm configuration database.

One small database holds provider instances, budget profiles, the
model registry, the spend ledger, and the run record. The database
file itself is untracked runtime state (under var/ by default); this
DDL is the tracked source of its shape. No key values are stored:
provider_instances.key_ref is a reference (an env: name or a vault:
path), never a secret.
"""

from __future__ import annotations

SCHEMA_VERSION = 1

DDL = """
CREATE TABLE IF NOT EXISTS provider_instances (
    instance TEXT PRIMARY KEY,
    provider TEXT NOT NULL,
    key_ref TEXT NOT NULL,
    budget TEXT NOT NULL REFERENCES budgets(name),
    models TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'active'
);
CREATE TABLE IF NOT EXISTS budgets (
    name TEXT PRIMARY KEY,
    per_decision_max_usd REAL NOT NULL,
    per_run_cap_usd REAL NOT NULL,
    tier_allowlist TEXT NOT NULL DEFAULT '[]',
    on_cap TEXT NOT NULL DEFAULT 'refuse'
);
CREATE TABLE IF NOT EXISTS models (
    id TEXT PRIMARY KEY,
    provider_model TEXT NOT NULL,
    tier TEXT NOT NULL,
    cost_per_decision_usd REAL NOT NULL,
    typed_schema INTEGER NOT NULL DEFAULT 0,
    per_type_probabilities INTEGER NOT NULL DEFAULT 0,
    probabilities_degenerate INTEGER NOT NULL DEFAULT 0,
    candidate INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS spend_ledger (
    id INTEGER PRIMARY KEY,
    run_id TEXT NOT NULL,
    instance TEXT NOT NULL,
    model TEXT NOT NULL,
    cost_usd REAL NOT NULL,
    latency_ms REAL NOT NULL DEFAULT 0,
    error_class TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT NOT NULL,
    instance TEXT NOT NULL,
    model TEXT NOT NULL,
    assembly_version TEXT NOT NULL,
    span_set_sha256 TEXT NOT NULL,
    label TEXT NOT NULL,
    probability REAL NOT NULL,
    route TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (run_id, instance, model, span_set_sha256)
);
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""
