"""Step 6 aggregate: merge the pricing campaign's fires, score
every candidate in its cells against the register, and choose
each cell's portfolio under the fire budget.

The bar (named, the program's detection bar as the records
price it): a cell is at the bar when its chosen portfolio
reaches precision >= 0.90 and recall >= 0.90 on gold. The
greedy choice maximizes recall subject to the precision floor;
shared legs count once in every cost. Below-bar cells carry
their binding constraint: precision floor, recall floor, or a
missing leaf family routed back to step 3 or the census.

Runs in the campaign tree (imports the campaign's own scoring
home for era and precision/recall semantics).
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from step6_candidates import (  # noqa: E402
    AXIS_LIMITED,
    CLASSES,
    STATE_FAMILY,
    VERDICT_HOME,
    Candidates,
)

from derivative_user.engine.families.chainspec import Difference  # noqa: E402
from derivative_user.engine.families.proof import proof, proofchains  # noqa: E402

BAR = 0.90
MIN_GAIN = 0.001

# Owner ruling, 2026-12-09: a NEAR leg whose operand is the
# quantity noun notional, paired with an instrument operand,
# carries no class or position anchor and remains a false-
# positive cause unless filtered out (the named forms: swaption
# NEAR(20) notional; rate lock NEAR(20) commitment -- the
# commitment form stands nowhere in the compiled population).
# A candidate built only of such legs prices fenced, the fence
# priced both signs, and never enters a portfolio unfenced.
LOOSE_RULING = (
    "owner ruling 2026-12-09: instrument x notional NEAR carries "
    "no class or position anchor; priced fenced both signs, "
    "never a clean positive leaf"
)
_ANCHOR_OPERANDS = {"none", "nil", "0", "zero", "respectively", "notional"}


def _near_operands(leg: str) -> tuple[str, str] | None:
    if not (leg.startswith("near(") or leg.startswith("nearjoin(")):
        return None
    inner = leg[leg.index("(") + 1 : -1]
    parts = inner.rsplit(",", 2)
    if len(parts) != 3:
        return None
    return parts[0].strip(), parts[1].strip()


def is_loose_anchor(legs) -> bool:
    """Every leg a NEAR pairing an instrument operand with the
    quantity noun notional (the zero-anchored sets pair notional
    with none/nil/0 and are not this form)."""
    if not legs:
        return False
    for leg in legs:
        operands = _near_operands(leg)
        if operands is None:
            return False
        a, b = operands
        if "notional" not in (a, b):
            return False
        other = b if a == "notional" else a
        if other in _ANCHOR_OPERANDS:
            return False
    return True


ERAS = ("pre2001", "fas133", "fas161", "offsetting_asu")
ADJUDICATED = {
    "ACTIVE_YE": "active_ye",
    "EXITED_YE": "exited_ye",
    "INACTIVE": "inactive",
}


def load_fires(paths) -> dict[str, frozenset | None]:
    fires: dict[str, set] = {}
    refused: set[str] = set()
    batches = 0
    for path in paths:
        for line in Path(path).read_text().splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            batches += 1
            for name, docs in record["doc_fires"].items():
                if docs is None:
                    refused.add(name)
                else:
                    fires.setdefault(name, set()).update(docs)
            for name, docs in record["span_fires"].items():
                fires.setdefault(f"span:{name}", set()).update(docs)
    out: dict[str, frozenset | None] = {
        name: frozenset(docs) for name, docs in fires.items()
    }
    for name in refused:
        if name not in out:
            out[name] = None
    print(f"merged {batches} batch records, {len(out)} candidates")
    return out


def load_truth(knowns_path: str):
    rows = json.loads(Path(knowns_path).read_text())
    truth: dict[str, dict[str, str]] = {}
    flagged: dict[str, set] = {}
    eras: dict[str, str] = {}
    for row in rows:
        doc = f"{row['cik']}_{row['fiscal_year']}"
        eras[doc] = proof.era_of(int(row["fiscal_year"]))
        state = ADJUDICATED.get(row["state"])
        if state is not None:
            truth.setdefault(row["risk_class"], {})[doc] = state
        if row.get("dedesignated") == "True":
            flagged.setdefault(row["risk_class"], set()).add(doc)
    return truth, flagged, eras


def cell_truth(truth, flagged, cls: str, verdict: str):
    """The precision_recall truth map for one cell: doc -> state
    over the class's adjudicated universe; the dedesignated
    verdict reads the flag over the same universe."""
    base = truth.get(cls, {})
    if verdict != "dedesignated":
        return base, verdict
    marks = flagged.get(cls, set())
    return {doc: ("dedesignated" if doc in marks else "other") for doc in base}, (
        "dedesignated"
    )


def score(fires_docs, truth_map, target):
    if fires_docs is None:
        return None
    return proof.precision_recall({"c": set(fires_docs)}, truth_map, target)["c"]


def chain_links(spec) -> tuple[list[str], list[str]]:
    """Required links = every slot the chain reads; forbidden
    links = the slots under a Difference's right side."""
    required: set[str] = set()
    forbidden: set[str] = set()

    def walk(expr, under_fence: bool):
        if type(expr).__name__ == "SlotRef":
            (forbidden if under_fence else required).add(expr.name)
            return
        if not dataclasses.is_dataclass(expr):
            return
        for field in dataclasses.fields(expr):
            value = getattr(expr, field.name)
            items = value if isinstance(value, tuple) else (value,)
            for item in items:
                if dataclasses.is_dataclass(item):
                    walk(item, under_fence or isinstance(expr, Difference))

    walk(spec.root, False)
    return sorted(required - forbidden), sorted(forbidden)


def register_span(cands: Candidates, compiled) -> dict[str, dict]:
    """Span candidates enter the cost/link tables: legs are the
    chain's slot sets; links from the chain's own expression."""
    info: dict[str, dict] = {}
    for detector in proofchains.span_detectors(compiled):
        links = chain_links(detector.chain)
        for cap in (None, 20, 15):
            name = f"span:{detector.name}" + ("" if cap is None else f"@cap{cap}")
            cands.kind[name] = "span"
            cands.legs[name] = frozenset(
                f"slot:{slot.name}" for slot in detector.chain.slot_sets
            )
            info[name] = {
                "required_links": links[0],
                "forbidden_links": links[1],
                "cap": cap,
            }
    return info


def member_entry(cands: Candidates, span_info, name: str) -> dict:
    if name in span_info:
        return {
            "name": name,
            "kind": "span",
            "required_links": span_info[name]["required_links"],
            "forbidden_links": span_info[name]["forbidden_links"],
            "span_cap": span_info[name]["cap"],
            "fire_cost": len(cands.legs.get(name, ())),
        }
    forbidden = []
    base = name
    if "\\f:" in name:
        base, fence = name.split("\\f:", 1)
        forbidden = [f"fence:{fence}"]
    return {
        "name": name,
        "kind": cands.kind.get(base, cands.kind.get(name, "derived")),
        "required_links": sorted(cands.legs.get(name, ())),
        "forbidden_links": forbidden,
        "fire_cost": len(cands.legs.get(name, ())),
        **(
            {"loose_anchor_ruling": LOOSE_RULING}
            if is_loose_anchor(cands.legs.get(base, ()))
            else {}
        ),
    }


def greedy(cands: Candidates, pool: list[str], truth_map, target):
    """Maximize union recall subject to the precision floor.
    Loose-anchor candidates (the 2026-12-09 ruling) are scored
    and reported but never selected unfenced; their fence
    variants are the selectable forms. Returns (members,
    scored) with scored over the union."""
    scored = {}
    for name in pool:
        result = score(cands.fires.get(name), truth_map, target)
        if result is not None and (result["tp"] + result["fp"]) > 0:
            scored[name] = result
    if not scored:
        return [], None, {}
    selectable = {
        name: result
        for name, result in scored.items()
        if "\\f:" in name or not is_loose_anchor(cands.legs.get(name, ()))
    }
    if not selectable:
        return [], None, scored
    order = sorted(
        selectable,
        key=lambda n: (
            -(selectable[n]["precision"] or 0.0),
            -(selectable[n]["recall"] or 0.0),
            n,
        ),
    )
    population = sum(1 for state in truth_map.values() if state == target)
    members: list[str] = []
    union: set = set()
    best_union_score = None
    for _pass in range(2):
        for name in order:
            if name in members:
                continue
            trial = union | set(cands.fires[name])
            result = score(trial, truth_map, target)
            if result is None:
                continue
            if (result["precision"] or 0.0) < BAR:
                continue
            current_recall = (
                (len(union & {d for d, s in truth_map.items() if s == target}))
                / population
                if population
                else 0.0
            )
            if (result["recall"] or 0.0) - current_recall < MIN_GAIN:
                continue
            members.append(name)
            union = trial
            best_union_score = result
    if not members:
        top = order[0]
        return [top], scored[top], scored
    return members, best_union_score, scored


def era_splits(cands, names, truth_map, target, eras):
    docs: set = set()
    for name in names:
        docs |= set(cands.fires.get(name) or ())
    out = {}
    for era in ERAS:
        era_truth = {d: s for d, s in truth_map.items() if eras.get(d) == era}
        if era_truth:
            out[era] = score(docs, era_truth, target)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verdicts", nargs="+", required=True)
    parser.add_argument("--compiled", required=True)
    parser.add_argument("--knowns", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    compiled = proofplan_load(args.compiled)
    fires = load_fires(args.verdicts)
    truth, flagged, eras = load_truth(args.knowns)
    cands = Candidates(compiled, fires)
    span_info = register_span(cands, compiled)

    plan_legs: set = set()
    for leaf in compiled["leaves"]:
        plan_legs.update(leaf["legs"])
    for named in compiled["sets"]:
        plan_legs.update(named["legs"])

    cells: dict[str, dict] = {}
    chosen_legs: set = set()
    chosen_slots: set = set()
    for state, family in sorted(STATE_FAMILY.items()):
        for cls in CLASSES:
            cell_key = f"{state}|{cls}"
            verdict = VERDICT_HOME[state]
            truth_map, target = cell_truth(truth, flagged, cls, verdict)
            population = sum(1 for s in truth_map.values() if s == target)
            cell: dict = {
                "state": state,
                "family": family,
                "class": cls,
                "verdict_home": verdict,
                "positives": population,
                "universe": len(truth_map),
            }
            if (state, cls) in AXIS_LIMITED:
                cell["disposition"] = "axis-limited (n/a)"
                cells[cell_key] = cell
                continue
            base_names = cands.cell_candidates(state, cls)
            pool = [n for n in base_names if cands.fires.get(n) is not None]
            fence_kind = {
                "position": ("nonuse", "mention"),
                "transaction": ("nonuse", "mention"),
                "termination": ("nonuse",),
                "nonuse": ("position",),
                "permission": ("position",),
                "aoci": ("nonuse",),
            }.get(family, ())
            for name in list(pool):
                for fence in fence_kind:
                    variant = cands.fence(name, cls, fence)
                    if variant is not None:
                        pool.append(variant)
            cell["candidates_scored"] = len(pool)
            if state == "mention_only":
                union = cands._union(pool)
                credited = [d for d in union if d in truth_map]
                cell["disposition"] = "priced-as-negative"
                cell["mention_credited"] = len(credited)
                cell["mention_share_of_universe"] = (
                    len(credited) / len(truth_map) if truth_map else None
                )
                cells[cell_key] = cell
                continue
            if not pool:
                cell["disposition"] = "below-bar"
                cell["at_bar"] = False
                cell["constraint"] = missing_constraint(state, cls)
                cells[cell_key] = cell
                continue
            members, union_score, scored = greedy(cands, pool, truth_map, target)
            if not scored:
                cell["disposition"] = "below-bar"
                cell["at_bar"] = False
                cell["constraint"] = (
                    "no candidate fires on the gold population for this cell"
                )
                cells[cell_key] = cell
                continue
            top = sorted(
                scored.items(),
                key=lambda kv: (
                    -((kv[1]["precision"] or 0.0) * (kv[1]["recall"] or 0.0))
                ),
            )[:10]
            cell["top_candidates"] = [
                {
                    "name": name,
                    **{k: result[k] for k in ("tp", "fp", "fn", "precision", "recall")},
                    "fire_cost": len(cands.legs.get(name, ())),
                    **(
                        {"loose_anchor_ruling": LOOSE_RULING}
                        if is_loose_anchor(cands.legs.get(name, ()))
                        else {}
                    ),
                }
                for name, result in top
            ]
            if not members and union_score is None:
                cell["disposition"] = "below-bar"
                cell["at_bar"] = False
                cell["constraint"] = (
                    "loose-anchor ruling (2026-12-09): the cell's firing "
                    "candidates are unanchored instrument x notional "
                    "forms; no unfenced portfolio is chosen and the "
                    "fenced prices stand in top_candidates"
                )
                cells[cell_key] = cell
                continue
            if state == "not_designated":
                cell["disposition"] = "feature read; no portfolio chosen"
                cell["at_bar"] = False
                cell["constraint"] = (
                    "no doc-tier gold truth: not-designated is a register "
                    "feature priced per specimen, not a per-doc verdict"
                )
                best = top[0] if top else None
                cell["feature_read"] = {"name": best[0], **best[1]} if best else None
                cells[cell_key] = cell
                continue
            entries = [member_entry(cands, span_info, n) for n in members]
            cost_legs: set = set()
            for entry in entries:
                legs = cands.legs.get(entry["name"], frozenset())
                if entry["kind"] == "span":
                    chosen_slots.update(legs)
                else:
                    cost_legs.update(legs)
            chosen_legs.update(cost_legs)
            cell["portfolio"] = {
                "members": entries,
                "precision": union_score["precision"] if union_score else None,
                "recall": union_score["recall"] if union_score else None,
                "tp": union_score["tp"] if union_score else None,
                "fp": union_score["fp"] if union_score else None,
                "fire_cost_legs": len(cost_legs),
            }
            at_bar = bool(
                union_score
                and (union_score["precision"] or 0.0) >= BAR
                and (union_score["recall"] or 0.0) >= BAR
            )
            cell["at_bar"] = at_bar
            if not at_bar:
                best_precision = max(
                    (r["precision"] or 0.0)
                    for n, r in scored.items()
                    if "\\f:" in n or not is_loose_anchor(cands.legs.get(n, ()))
                )
                cell["constraint"] = (
                    "precision floor" if best_precision < BAR else "recall floor"
                )
            if state in ("active_ye", "holding", "initiation"):
                cell["portfolio_era_splits"] = era_splits(
                    cands, members, truth_map, target, eras
                )
            cells[cell_key] = cell

    totals = {
        "plan_distinct_legs": len(plan_legs),
        "chosen_distinct_legs": len(chosen_legs),
        "chosen_legs_within_plan": chosen_legs <= plan_legs,
        "chosen_span_slots": len(chosen_slots),
        "cells_at_bar": sum(1 for c in cells.values() if c.get("at_bar")),
        "cells_below_bar": sum(1 for c in cells.values() if c.get("at_bar") is False),
    }
    out = {
        "basis": {
            "bar": {"precision": BAR, "recall": BAR},
            "truth": "register rows over the held packet (adjudicated states; "
            "dedesignated verdict reads the register flag)",
            "cost": "distinct firing-plan legs, shared legs counted once",
            "loose_anchor_ruling": LOOSE_RULING + "; the rate lock "
            "NEAR(20) commitment form stands nowhere in the compiled "
            "population (zero commitment legs)",
        },
        "cells": cells,
        "totals": totals,
    }
    Path(args.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(totals, indent=1))


def missing_constraint(state: str, cls: str) -> str:
    if state in ("increase", "decrease"):
        return (
            "missing leaf family: generator action with no detector "
            "mirror in any record; routed to the census"
        )
    if state == "nonuse_policy_mechanics":
        return (
            "missing leaf family (GAP-A): only unanchored context forms "
            "exist and none stands in the compiled population; routed "
            "to the census"
        )
    if state in ("dedesignation_event_prior", "dedesignation_event_in_year"):
        return (
            "missing leaf family: the dedesignation language form is "
            "eliminated on price and no event form is compiled; routed "
            "to the census"
        )
    return (
        f"missing leaf family: no compiled candidate prices for "
        f"{state} x {cls}; routed to the census"
    )


def proofplan_load(path: str):
    from derivative_user.engine.families.proof import proofplan

    return proofplan.load_compiled(path)


if __name__ == "__main__":
    main()
