"""families: the old scratch code's shared families, one home each.

The scratch tree's thousands of scripts are a few families sharing
one setup and one intent each. Each family lands here once, as a
mechanism over the shared seams — claim over the register seam,
deposit and body-read over the store seam, span construction, the
battery loader, the harvest client, the template engine, and the
shared bootstrap — and the per-run scripts stay behind as artifacts
of their runs.

Vendored from finalized at 2dc623eb (cutover Phase B). Master-side
form: submodule imports are lazy (PEP 562), so a consumer of one
family does not drag the seams of the others — on master the
register/store seams land with their own family lanes, and a
module whose seam is absent fails only when it is itself imported.
families/token_templates.py is the master-side extension (the
templates family's token-window form), carried back to finalized
at the tree merge.
"""

from __future__ import annotations

import importlib
from typing import Any

_LAZY = {
    "BatteryCase": "families.battery",
    "load_battery": "families.battery",
    "run_battery": "families.battery",
    "ensure_on_path": "families.bootstrap",
    "package_root": "families.bootstrap",
    "ClaimRunner": "families.claim",
    "deposit_results": "families.deposit",
    "HarvestClient": "families.harvest",
    "Span": "families.spans",
    "build_spans": "families.spans",
    "strip_furniture": "families.spans",
    "TemplateEngine": "families.templates",
}

__all__ = sorted(_LAZY)


def __getattr__(name: str) -> Any:
    module_name = _LAZY.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = importlib.import_module(module_name)
    return getattr(module, name)


def __dir__() -> list[str]:
    return sorted(__all__)
