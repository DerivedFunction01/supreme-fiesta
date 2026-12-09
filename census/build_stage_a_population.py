"""Build the Stage A lowering population snapshot.

Extracts the population of record from its sources in the main
checkout (the finalized lineage does not carry harvest/ or
pricing/): the battery's LEAVES and its composition sets from
harvest/build_leaves.py, the two standing re-expression
registers, and the counts master (per-leaf totals and capped
cells). The snapshot is the lowering run's input of record;
this builder is run once per population change, by hand, with
the source checkout as its argument — the lowering itself never
reaches outside this tree.

Usage: build_stage_a_population.py <source-checkout> <output>
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


def extract_battery(source: Path) -> tuple[list[dict], dict[str, list[str]]]:
    spec = importlib.util.spec_from_file_location(
        "build_leaves", source / "harvest" / "build_leaves.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    leaves = [
        {
            "id": leaf["id"],
            "cls": leaf["class"],
            "kind": leaf["kind"],
            "query": leaf["query"],
            "source": leaf["source"],
            "role": leaf["role"],
        }
        for leaf in module.LEAVES
    ]
    sets = {
        name: sorted(getattr(module, name))
        for name in (
            "COMPOSITION_ONLY_NONUSE",
            "WITHDRAWN_NONUSE",
            "UNANCHORED_COMPOSITION",
        )
    }
    return leaves, sets


def load_successors(source: Path) -> list[dict]:
    cr = json.loads((source / "pricing" / "cr-near-reexpression.json").read_text())
    out = [
        {
            "id": row["id"],
            "supersedes": row["supersedes_leaf"],
            "cls": row["class"],
            "kind": row["kind"],
            "query": row["query"],
            "role": row["role"],
            "register": "cr-near-reexpression",
        }
        for row in cr
    ]
    step0 = json.loads((source / "pricing" / "tuning-step0-nd-flat.json").read_text())
    for row in step0["leaves"]:
        origin = row["from"].split("of ", 1)[1].split(" (", 1)[0].strip()
        out.append(
            {
                "id": row["id"],
                "supersedes": origin,
                "cls": row["class"],
                "kind": row["kind"],
                "query": row["query"],
                "role": row["role"] or "evidence",
                "register": "tuning-step0-nd-flat",
            }
        )
    return out


def load_counts(source: Path) -> dict[str, dict]:
    master = json.loads((source / "harvest" / "efts-counts.json").read_text())
    counts: dict[str, dict] = {}
    for leaf_id, forms in master["counts"].items():
        total = 0
        capped = False
        cells: list[dict] = []
        for form, years in forms.items():
            if form == "splits":
                for split in years.values():
                    cells.extend(split)
            else:
                cells.extend(years.values())
        for cell in cells:
            total += cell["total"]
            if cell["relation"] == "gte" and cell["total"] >= 10000:
                capped = True
        counts[leaf_id] = {"total": total, "capped": capped}
    return counts


def main() -> None:
    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    leaves, sets = extract_battery(source)
    successors = load_successors(source)
    counts = load_counts(source)
    snapshot = {
        "provenance": (
            "harvest/build_leaves.py (LEAVES + composition sets); "
            "pricing/cr-near-reexpression.json; "
            "pricing/tuning-step0-nd-flat.json; "
            "harvest/efts-counts.json (counts section)"
        ),
        "battery": leaves,
        "source_sets": sets,
        "successors": successors,
        "counts": counts,
    }
    output.write_text(json.dumps(snapshot, indent=1, sort_keys=True) + "\n")
    print(
        f"battery={len(leaves)} successors={len(successors)} "
        f"counted={len(counts)} capped="
        f"{sum(1 for c in counts.values() if c['capped'])}"
    )


if __name__ == "__main__":
    main()
