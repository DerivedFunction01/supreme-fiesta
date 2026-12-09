"""The Stage A population run.

Lowers the full census population through the Stage A engine
— the battery (families.stagea.lower_battery), the 36 sentence
structures, and the template populations transcribed in
stage_a_templates — and writes the compiled set, the firing
plan, and the phrase-NEAR equivalence specimen set. The run is
data-in/data-out over the population snapshot; it is re-run
whenever the population or the engine changes, and the step
record's counts are read off its summary.

Usage: run_stage_a.py [compiled-out] [specimens-out]
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from stage_a_templates import (  # noqa: E402
    STRUCTURE_OBLIGATIONS,
    cp_population,
    eq_population,
    fx_population,
    ir_anchor_set,
    structures,
    tree_population,
)

from derivative_user.engine.families.stagea import (  # noqa: E402
    CompiledLeaf,
    Composition,
    NamedSet,
    Refusal,
    chain_legs,
    leg_key,
    lower_battery,
    parse_query,
)
from derivative_user.engine.families.stagea_nodes import (  # noqa: E402
    build_firing_plan,
    lower_node,
    lower_structure,
)
from derivative_user.engine.families.twostage import substitute  # noqa: E402

HERE = Path(__file__).resolve().parent


def lower_populations() -> tuple[list, list, list, list]:
    leaves: list[CompiledLeaf] = []
    sets: list[NamedSet] = []
    compositions: list[Composition] = []
    refusals: list[Refusal] = []
    for entry in structures():
        result = lower_structure(
            entry.template,
            obligations=STRUCTURE_OBLIGATIONS.get(entry.template.tag, ()),
        )
        compositions.extend(result.compositions)
        refusals.extend(result.refusals)
    for population in (
        ir_anchor_set(),
        cp_population(),
        fx_population(),
        eq_population(),
        tree_population(),
    ):
        for entry in population:
            if entry.refusal_fact is not None:
                refusals.append(
                    Refusal(entry.name, (entry.refusal_fact,), entry.refusal_detail)
                )
            if entry.material:
                sets.append(
                    NamedSet(
                        name=entry.name,
                        kind=entry.material_kind,
                        legs=entry.material,
                        standing=entry.census_disposition,
                    )
                )
            if entry.node is None:
                continue
            draws = entry.substitutions or ({},)
            for draw in draws:
                node = substitute(entry.node, draw) if draw else entry.node
                result = lower_node(node, name=entry.name, cls=entry.cls)
                new_leaves = list(result.leaves)
                new_comps = list(result.compositions)
                if entry.obligations:
                    if new_comps:
                        last = new_comps[-1]
                        new_comps[-1] = dataclasses.replace(
                            last,
                            obligations=last.obligations + entry.obligations,
                        )
                    else:
                        new_leaves = [
                            dataclasses.replace(
                                leaf,
                                obligations=leaf.obligations + entry.obligations,
                            )
                            for leaf in new_leaves
                        ]
                leaves.extend(new_leaves)
                compositions.extend(new_comps)
                refusals.extend(result.refusals)
    return leaves, sets, compositions, refusals


def _chain_fires(legs: tuple, sequence: list[str]) -> bool:
    """The flat chain emission read over a token sequence: every
    leg has at least one occurrence pair within its width
    (intervening tokens <= width, either direction — NEAR is
    symmetric)."""
    positions: dict[str, list[int]] = {}
    for index, token in enumerate(sequence):
        positions.setdefault(token, []).append(index)
    for leg in legs:
        left = positions.get(leg.left.lower(), [])
        right = positions.get(leg.right.lower(), [])
        fires = any(
            abs(i - j) - 1 <= leg.width for i in left for j in right if i != j
        ) or (
            leg.left.lower() == leg.right.lower()
            and any(abs(i - j) - 1 <= leg.width for i in left for j in left if i != j)
        )
        if not fires:
            return False
    return True


def build_specimens(snapshot: dict, battery) -> list[dict]:
    """The section-4 equivalence specimens over the quoted-
    operand population: for each leaf, the derived chain
    emission and its mechanical equivalence evidence — the
    chain fires on the canonical token path; it also fires on
    an interrupted path (the priced width-1 looseness: the
    phrase-exact reading dies, the chain read survives) and on
    a permuted path (the priced permutation superset); and its
    token content is compared against the compiled form the
    population run produced for the same leaf."""
    compiled_by_source = {leaf.source_id: leaf for leaf in battery.leaves}
    refused_by_source = {r.source_id: r for r in battery.refusals}
    composition_names = {c.name for c in battery.compositions}
    specimens: list[dict] = []
    for entry in snapshot["battery"]:
        try:
            parsed = parse_query(entry["query"])
        except Exception:
            continue
        near_parts = [p for p in parsed.parts if type(p).__name__ == "NearPart"]
        if not any(p.quoted for p in near_parts):
            continue
        part = near_parts[0]
        legs = chain_legs(part)
        left, right = list(part.left), list(part.right)
        canonical = left + right
        if len(left) >= 2:
            interrupted = left[:1] + ["monthly"] + left[1:] + right
            permuted = [left[1], left[0]] + left[2:] + right
        elif len(right) >= 2:
            interrupted = left + right[:1] + ["monthly"] + right[1:]
            permuted = left + [right[1], right[0]] + right[2:]
        else:
            interrupted = left + ["monthly"] + right
            permuted = right + left
        chain_tokens = sorted(t for leg in legs for t in (leg.left, leg.right))
        leaf_id = entry["id"]
        if leaf_id in compiled_by_source:
            leaf = compiled_by_source[leaf_id]
            compiled_tokens = sorted(
                token
                for leg in leaf.leaf.legs
                for token in (
                    [leg.left, leg.right]
                    if type(leg).__name__ == "NearLeg"
                    else [leg.token]
                    if type(leg).__name__ == "TokenLeg"
                    else leg.text.lower().split()
                )
            )
            chain_only = set(chain_tokens) - set(compiled_tokens)
            function_tokens = {
                "into",
                "of",
                "for",
                "to",
                "in",
                "on",
                "at",
                "by",
                "with",
                "from",
                "has",
                "have",
                "had",
            }
            relation = (
                "token-identical"
                if compiled_tokens == chain_tokens
                else "compiled-superset"
                if set(chain_tokens) <= set(compiled_tokens)
                else "compiled-restructures"
                if chain_only <= function_tokens
                else "compiled-differs"
            )
            compiled: dict = {
                "form": leaf.provenance,
                "disposition": leaf.disposition,
                "legs": [leg_key(leg) for leg in leaf.leaf.legs],
                "relation": relation,
            }
        elif leaf_id in composition_names:
            compiled = {"form": leaf_id, "disposition": "list-bridge-composition"}
        elif leaf_id in refused_by_source:
            compiled = {
                "form": None,
                "disposition": "refused",
                "facts": list(refused_by_source[leaf_id].facts),
            }
        else:
            compiled = {"form": None, "disposition": "set-material-or-withdrawn"}
        specimens.append(
            {
                "id": leaf_id,
                "class": entry["cls"],
                "quoted_query": entry["query"],
                "chain_emission": [leg_key(leg) for leg in legs],
                "checks": {
                    "canonical_path_fires": _chain_fires(legs, canonical),
                    "interrupted_path_fires": _chain_fires(legs, interrupted),
                    "permuted_path_fires": _chain_fires(legs, permuted),
                },
                "compiled": compiled,
            }
        )
    return specimens


def main() -> None:
    compiled_out = (
        Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "stage-a-compiled.json"
    )
    specimens_out = (
        Path(sys.argv[2])
        if len(sys.argv) > 2
        else HERE / "stage-a-phrase-near-specimens.json"
    )
    snapshot = json.loads((HERE / "stage-a-population.json").read_text())
    battery = lower_battery(snapshot)
    leaves, sets, compositions, refusals = lower_populations()
    all_leaves = list(battery.leaves) + leaves
    all_sets = list(battery.sets) + sets
    all_compositions = list(battery.compositions) + compositions
    all_refusals = list(battery.refusals) + refusals
    plan = build_firing_plan(
        tuple(all_leaves), tuple(all_sets), tuple(all_compositions), snapshot["counts"]
    )
    compiled = {
        "provenance": (
            "Stage A population run over census/stage-a-population.json "
            "and the transcribed template populations "
            "(census/stage_a_templates.py)"
        ),
        "leaves": [leaf.to_dict() for leaf in all_leaves],
        "sets": [named.to_dict() for named in all_sets],
        "compositions": [comp.to_dict() for comp in all_compositions],
        "refusals": [refusal.to_dict() for refusal in all_refusals],
        "withdrawn": list(battery.withdrawn),
        "plan": plan,
    }
    compiled_out.write_text(json.dumps(compiled, indent=1, sort_keys=True) + "\n")
    specimens = build_specimens(snapshot, battery)
    specimens_out.write_text(
        json.dumps(
            {
                "population": "the 118 quoted-operand NEAR leaves of the battery",
                "count": len(specimens),
                "specimens": specimens,
            },
            indent=1,
            sort_keys=True,
        )
        + "\n"
    )
    from collections import Counter

    print(
        "battery leaves:",
        len(battery.leaves),
        Counter(leaf.disposition for leaf in battery.leaves),
    )
    print(
        "battery compositions:",
        len(battery.compositions),
        "refusals:",
        len(battery.refusals),
        "withdrawn:",
        len(battery.withdrawn),
    )
    print(
        "template leaves:",
        len(leaves),
        "sets:",
        len(sets),
        "compositions:",
        len(compositions),
        "refusals:",
        len(refusals),
    )
    print(
        "plan legs:",
        plan["distinct_legs"],
        "shared:",
        plan["shared_legs"],
        "capped:",
        plan["capped_legs"],
    )
    print(
        "specimens:",
        len(specimens),
        "canonical fires:",
        sum(1 for s in specimens if s["checks"]["canonical_path_fires"]),
    )


if __name__ == "__main__":
    main()
