"""llm: one client for any provider, model, or budget.

Provider-agnostic by construction: configuration names provider
instances; instances, budget profiles, the model registry, and
the spend ledger live in one configuration database. Keys are
held only as references, never written to a tracked file.
"""
