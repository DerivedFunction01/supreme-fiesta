"""Step 5's adapter: stage-a's emitted firing-plan artifact joined
to stage-b's FiringPlan contract. The artifact's dependents edges
invert to the steps' depends_on; the adapter proves the inversion,
derives cap-split parts from the counts master, refuses form legs."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from derivative_user.engine.families.stageb import CapSplit, FiringPlan, FiringStep

FORM_LEG_PREFIX = "form("
CAP_SPLIT_KEY = "year x form"


class AdapterRefusal(ValueError):
    """The artifact does not join to the contract as stated."""


@dataclass(frozen=True, slots=True)
class InversionProof:
    """The dependents inversion, checked in both directions."""

    consumers: int
    legs: int
    dependents_resolved: int
    mismatches: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.mismatches


@dataclass(frozen=True, slots=True)
class AdaptedPlan:
    plan: FiringPlan
    inversion: InversionProof
    form_leg_refusals: tuple[str, ...]
    cap_split_refusals: tuple[str, ...]


def load_compiled(path: str | Path) -> dict:
    return json.loads(Path(path).read_text())


def consumer_legs(compiled: dict) -> dict[str, tuple[str, ...]]:
    """Each consumer's leg list as the compiled set states it: a
    leaf's legs plus its or-series terms as or(<term>) legs, and
    a named set's legs. Compositions stand outside the graph."""
    out: dict[str, tuple[str, ...]] = {}
    for leaf in compiled["leaves"]:
        legs = list(leaf["legs"])
        legs.extend(f"or({term.lower()})" for term in leaf["or_series"])
        out[leaf["source"]] = tuple(sorted(set(legs)))
    for named in compiled["sets"]:
        out[named["name"]] = tuple(sorted(set(named["legs"])))
    return out


def invert_dependents(compiled: dict) -> dict[str, tuple[str, ...]]:
    """The plan entries' dependents, inverted: consumer -> legs."""
    out: dict[str, list[str]] = {}
    for entry in compiled["plan"]["entries"]:
        for dependent in entry["dependents"]:
            out.setdefault(dependent, []).append(entry["leg"])
    return {name: tuple(sorted(set(legs))) for name, legs in out.items()}


def prove_inversion(compiled: dict) -> InversionProof:
    """The inversion is exact iff the dependents rebuilt from the
    plan reproduce every consumer's stated leg list, every plan leg
    is consumed, and every dependent name resolves to a consumer."""
    stated = consumer_legs(compiled)
    inverted = invert_dependents(compiled)
    mismatches: list[str] = []
    dependents = {
        dep for entry in compiled["plan"]["entries"] for dep in entry["dependents"]
    }
    unresolved = sorted(dependents - set(stated))
    for name in unresolved:
        mismatches.append(f"dependent {name!r} resolves to no consumer")
    for name in sorted(set(stated) | set(inverted)):
        if stated.get(name) != inverted.get(name):
            mismatches.append(
                f"consumer {name!r}: stated legs {stated.get(name)} "
                f"!= inverted legs {inverted.get(name)}"
            )
    plan_legs = {entry["leg"] for entry in compiled["plan"]["entries"]}
    consumed = {leg for legs in inverted.values() for leg in legs}
    for leg in sorted(plan_legs - consumed):
        mismatches.append(f"plan leg {leg!r} is consumed by nothing")
    for leg in sorted(consumed - plan_legs):
        mismatches.append(f"consumer leg {leg!r} stands in no plan entry")
    return InversionProof(
        consumers=len(stated),
        legs=len(plan_legs),
        dependents_resolved=len(dependents) - len(unresolved),
        mismatches=tuple(mismatches),
    )


def leg_query_text(leg: str) -> str:
    """The EFTS query text of one fireable leg, in the standing
    harvest form: a phrase leg fires quoted, a NEAR leg in the
    `a NEAR(w) b` form, a token or or-series leg bare."""
    if leg.startswith("phrase(") and leg.endswith(")"):
        return f'"{leg[len("phrase(") : -1]}"'
    if leg.startswith("near(") and leg.endswith(")"):
        left, right, width = leg[len("near(") : -1].rsplit(",", 2)
        return f"{left} NEAR({width}) {right}"
    if leg.startswith("token(") and leg.endswith(")"):
        return leg[len("token(") : -1]
    if leg.startswith("or(") and leg.endswith(")"):
        return leg[len("or(") : -1]
    raise AdapterRefusal(f"leg {leg!r} carries no query text")


def is_form_leg(leg: str) -> bool:
    return leg.startswith(FORM_LEG_PREFIX)


def derive_cap_split(entry: dict, counts: dict) -> tuple[CapSplit | None, str | None]:
    """The priced note's partition values from the counts master:
    the distinct (form, year) cells of the entry's dependents.
    Returns (split, None), (None, None) if uncapped, or a refusal."""
    if "cap_split" not in entry:
        return None, None
    cells: set[str] = set()
    for dependent in entry["dependents"]:
        row = counts.get(dependent)
        if not row:
            continue
        for form, years in row.items():
            if form == "splits":
                continue
            for year in years:
                cells.add(f"{form}|{year}")
    if not cells:
        return None, (
            f"capped leg {entry['leg']!r}: no dependent stands in the "
            "counts master, so no partition values can be derived"
        )
    return CapSplit(key=CAP_SPLIT_KEY, parts=tuple(sorted(cells))), None


def adapt(
    compiled: dict,
    counts: dict,
    *,
    snapshot_id: str,
    allow_form_refusals: bool = False,
) -> AdaptedPlan:
    """The artifact joined to the contract. Raises AdapterRefusal
    on a failed inversion, an underivable cap split, or — unless
    allow_form_refusals — on the form legs."""
    inversion = prove_inversion(compiled)
    if not inversion.ok:
        raise AdapterRefusal(
            "dependents inversion is not exact: " + "; ".join(inversion.mismatches)
        )
    steps: list[FiringStep] = []
    form_refusals: list[str] = []
    cap_refusals: list[str] = []
    for entry in compiled["plan"]["entries"]:
        leg = entry["leg"]
        if is_form_leg(leg):
            form_refusals.append(leg)
            continue
        split, refusal = derive_cap_split(entry, counts)
        if refusal is not None:
            cap_refusals.append(refusal)
            continue
        steps.append(
            FiringStep(
                name=leg,
                leaf_id=leg,
                expression=leg_query_text(leg),
                source="efts",
                depends_on=(),
                split=split,
            )
        )
    if cap_refusals:
        raise AdapterRefusal("; ".join(cap_refusals))
    if form_refusals and not allow_form_refusals:
        raise AdapterRefusal(
            "form legs carry no query text as emitted: "
            + ", ".join(sorted(form_refusals))
        )
    plan = FiringPlan(steps=tuple(steps), snapshot_id=snapshot_id)
    return AdaptedPlan(
        plan=plan,
        inversion=inversion,
        form_leg_refusals=tuple(sorted(form_refusals)),
        cap_split_refusals=tuple(cap_refusals),
    )
