"""The stage-store builder.

Builds a stage snapshot from register state: one text part per
class plus a manifest carrying per-class counts. The stage form is
append-only text (JSON lines and a JSON manifest), never a binary
rewritten in place.
"""

from __future__ import annotations

import json
from pathlib import Path

from derivative_user.domain.register.store import RegisterStore
from derivative_user.foundation.atomic import write_text_atomic


def build_stage_store(store: RegisterStore, out_dir: Path) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    by_class: dict[str, list[dict[str, object]]] = {}
    for (entity, year, class_), state in store.states():
        by_class.setdefault(class_, []).append(
            {"entity": entity, "year": year, "state": state}
        )
    counts: dict[str, int] = {}
    for class_ in sorted(by_class):
        rows = sorted(by_class[class_], key=lambda r: (r["entity"], r["year"]))
        part = out / f"class-{class_}.jsonl"
        write_text_atomic(
            part,
            "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows),
            encoding="utf-8",
        )
        counts[class_] = len(rows)
    manifest = {"classes": counts, "total": sum(counts.values())}
    write_text_atomic(
        out / "manifest.json",
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return out
