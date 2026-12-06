"""spec: the spec as machine-readable data.

States, eras, and flags are data files code consumes; the rules
register is the versioned source the llm prompt assembly reads; the
prose spec is a rendering of the data. Where prose and data
disagree, the data is the defect surface the gate checks. Era
boundaries and state definitions here are generic; a programme's
priced instances live in its register, not in this package.
"""

from derivative_user.domain.spec.data import (
    Era,
    Flag,
    State,
    era_for_year,
    load_eras,
    load_flags,
    load_rules,
    load_states,
)

__all__ = [
    "Era",
    "Flag",
    "State",
    "era_for_year",
    "load_eras",
    "load_flags",
    "load_rules",
    "load_states",
]
