"""register: the gold register's machinery, behind one store seam.

The state store (entity x year x class states, knowns, counts, draw
queue), the stage-store builder, the supply watchdog, the trigger
table, and completion authorizations — as operations on a store
seam. Register data does not live in this tree; the machinery does,
generic, and a programme's register instance consumes it via the
seam. The register's database is a binary under update, so under
the write-in-place rule it lives untracked or on its data branch;
the seam is the contract, not the file.
"""

from derivative_user.domain.register.authorize import CompletionAuthorizer
from derivative_user.domain.register.coverage import CoverageRow, coverage_report
from derivative_user.domain.register.stage import build_stage_store
from derivative_user.domain.register.store import RegisterStore, SqliteRegisterStore
from derivative_user.domain.register.triggers import Trigger, TriggerTable
from derivative_user.domain.register.watchdog import Shortfall, supply_watchdog

__all__ = [
    "CompletionAuthorizer",
    "CoverageRow",
    "RegisterStore",
    "Shortfall",
    "SqliteRegisterStore",
    "Trigger",
    "TriggerTable",
    "build_stage_store",
    "coverage_report",
    "supply_watchdog",
]
