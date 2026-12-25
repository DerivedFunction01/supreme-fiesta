"""Memory budgets, derived — never hardcoded.

A store consumer's memory ceiling derives from the machine's
available memory and a named fraction. Nothing in the store layer
carries a literal byte budget.
"""

from __future__ import annotations

import os
from pathlib import Path


def available_bytes() -> int:
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_AVPHYS_PAGES")


def derive_memory_budget(*, fraction: float = 0.10) -> int:
    """A memory ceiling as a named fraction of available memory."""
    if not 0 < fraction <= 1:
        raise ValueError(f"fraction out of range: {fraction}")
    return int(available_bytes() * fraction)
