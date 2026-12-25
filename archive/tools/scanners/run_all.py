"""Runs every registered policy scanner and reports findings.

Findings print file, line and rule only — never matched text.
A module may also expose notices(root): notices print in the
same form and never fail the gate. Returns 0 when clean.
"""

from __future__ import annotations

from pathlib import Path

from tools.scanners.content import (
    denylist_literals,
    infra_paths,
    literal,
    live_specifics,
    living_dates,
    portability,
    prose_length,
    restatement,
    skill_form,
    tracking,
    value_source,
)
from tools.scanners.mechanics import (
    csv_loader,
    fire_materialization,
    json_io,
    sentence_level,
    sql_interpolation,
    uncompiled_regex,
    whole_file_read,
    whole_store_read,
)
from tools.scanners.runtime import clean_exit, security_baseline
from tools.scanners.structure import (
    folder_density,
    in_place_binary,
    layers,
    legacy_shims,
    length,
    no_reexport,
    one_home,
    path_discipline,
    scratch_residue,
    tests_tracked_only,
)

SCANNERS = [
    infra_paths,
    denylist_literals,
    live_specifics,
    scratch_residue,
    csv_loader,
    whole_store_read,
    fire_materialization,
    one_home,
    in_place_binary,
    layers,
    length,
    folder_density,
    legacy_shims,
    no_reexport,
    path_discipline,
    tests_tracked_only,
    living_dates,
    portability,
    literal,
    prose_length,
    restatement,
    skill_form,
    tracking,
    value_source,
    clean_exit,
    security_baseline,
    json_io,
    whole_file_read,
    uncompiled_regex,
    sql_interpolation,
    sentence_level,
]


def run_all(root: Path) -> int:
    total = 0
    for module in SCANNERS:
        hits = module.scan(root)
        for rel, lineno, rule in hits:
            print(f"{rule}: {rel}:{lineno}")
        total += len(hits)
        print(f"==> {module.RULE}: {len(hits)} finding(s)")
        notices = getattr(module, "notices", None)
        if notices is not None:
            for rel, lineno, rule in notices(root):
                print(f"notice {rule}: {rel}:{lineno}")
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
