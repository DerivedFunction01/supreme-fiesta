"""Runs every registered policy scanner and reports findings.

A finding prints file, line and rule only — never matched text.
Returns 0 when clean (an unprovisioned denylist is reported as a
notice, not a finding), 1 when any scanner reports a hit.
"""

from __future__ import annotations

from pathlib import Path

from tools.scanners import (
    denylist_literals,
    infra_paths,
    live_specifics,
    scratch_residue,
)

SCANNERS = [infra_paths, denylist_literals, live_specifics, scratch_residue]


def run_all(root: Path) -> int:
    total = 0
    for module in SCANNERS:
        hits = module.scan(root)
        for rel, lineno, rule in hits:
            print(f"{rule}: {rel}:{lineno}")
        total += len(hits)
        print(f"==> {module.RULE}: {len(hits)} finding(s)")
    if denylist_literals.unprovisioned(root):
        print(
            "==> denylist-literals: UNPROVISIONED "
            "(no untracked denylist found; provisioning is an owed act)"
        )
    if total:
        print(f"==> scanners FAILED: {total} finding(s)")
        return 1
    print("==> scanners passed.")
    return 0
