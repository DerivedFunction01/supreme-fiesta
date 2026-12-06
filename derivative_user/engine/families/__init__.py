"""families: the old scratch code's shared families, one home each.

The scratch tree's thousands of scripts are a few families sharing
one setup and one intent each. Each family lands here once, as a
mechanism over the shared seams — claim over the register seam,
deposit and body-read over the store seam, span construction, the
battery loader, the harvest client, the template engine, the A7
classifier — and the per-run scripts stay
behind as artifacts of their runs.
"""

from derivative_user.engine.families.battery import (
    BatteryCase,
    load_battery,
    run_battery,
)
from derivative_user.engine.families.claim import ClaimRunner
from derivative_user.engine.families.classifier import Bundle, load_bundle, score
from derivative_user.engine.families.deposit import deposit_results
from derivative_user.engine.families.harvest import HarvestClient
from derivative_user.engine.families.hitcache import (
    EvalResult,
    evaluate,
    parse,
    project_keys,
)
from derivative_user.engine.families.spans import Span, build_spans, strip_furniture
from derivative_user.engine.families.templates import TemplateEngine
from derivative_user.foundation.bootstrap import ensure_on_path, package_root

__all__ = [
    "BatteryCase",
    "Bundle",
    "ClaimRunner",
    "EvalResult",
    "HarvestClient",
    "Span",
    "TemplateEngine",
    "build_spans",
    "deposit_results",
    "ensure_on_path",
    "evaluate",
    "load_battery",
    "load_bundle",
    "package_root",
    "parse",
    "project_keys",
    "run_battery",
    "score",
    "strip_furniture",
]
