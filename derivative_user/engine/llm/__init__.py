"""llm: one client for any provider, model, or budget.

Provider-agnostic by construction. Configuration names provider
instances (one provider may appear many times: different key
reference, different budget, different model allowlist); instances,
budget profiles, the model registry, and the spend ledger live in
one small configuration database seeded from a YAML interchange
form. Keys are held only as references and are never written to a
tracked file or to the database.
"""

from derivative_user.engine.llm.client import DecisionClient
from derivative_user.engine.llm.config import ConfigDB, load_seed, seed_database
from derivative_user.engine.llm.models import ModelEntry, candidacy_failures
from derivative_user.engine.llm.providers import (
    DecisionRequest,
    FakeProvider,
    ProviderResult,
)

__all__ = [
    "ConfigDB",
    "DecisionClient",
    "DecisionRequest",
    "FakeProvider",
    "ModelEntry",
    "ProviderResult",
    "candidacy_failures",
    "load_seed",
    "seed_database",
]
