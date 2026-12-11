"""families: the old scratch code's shared families, one home each.

The scratch tree's thousands of scripts are a few families sharing
one setup and one intent each. Each family lands here once, as a
mechanism over the shared seams — claim over the register seam,
deposit and body-read over the store seam, span construction, the
battery loader, the harvest client, the template engine, the A7
classifier, and the shared bootstrap — and the per-run scripts stay
behind as artifacts of their runs.
"""

from families.battery import BatteryCase, load_battery, run_battery
from families.bootstrap import ensure_on_path, package_root
from families.chainspec import ChainSpec, Level, TargetState
from families.claim import ClaimRunner
from families.classifier import Bundle, load_bundle, score
from families.deposit import deposit_results
from families.eftsleaf import EFTSLeafIR, LeafRefusedError, validate_leaf
from families.harvest import HarvestClient
from families.hitcache import EvalResult, evaluate, parse, project_keys
from families.spans import Span, build_spans, strip_furniture
from families.templates import TemplateEngine
from families.twostage import StructureTemplate, TemplateNode

__all__ = [
    "BatteryCase",
    "Bundle",
    "ChainSpec",
    "ClaimRunner",
    "EFTSLeafIR",
    "EvalResult",
    "HarvestClient",
    "LeafRefusedError",
    "Level",
    "Span",
    "StructureTemplate",
    "TargetState",
    "TemplateEngine",
    "TemplateNode",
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
    "validate_leaf",
]
