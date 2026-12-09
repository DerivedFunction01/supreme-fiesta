"""Step 5's adapter: stage-a's emitted firing-plan artifact joined
to stage-b's FiringPlan contract.

The seam, as the steps fan-in record states it field by field:
stage-a's plan entry carries `dependents` — the consumers reading a
leg — where stage-b's FiringStep carries `depends_on` — the steps a
step reads. The two are the same edges inverted, and the artifact's
graph is strictly two-level: legs feed leaves and named sets, and
compositions stand after the leaves and sets they consume
(build_firing_plan's docstring of record: "Compositions never fire:
they intersect from the store"). No leg reads another leg, so the
adapter emits one FiringStep per plan entry, in the entry order the
artifact prices (shared legs first, then class legs by selectivity),
with `depends_on` empty for every step: the dependency order is the
step sequence itself, which FiringPlan's construction (every
dependency an earlier step) and execute_plan's sequential fire honor
by construction. The inversion is not asserted but proved:
`prove_inversion` rebuilds each consumer's leg list from the
entries' dependents and requires it to equal the consumer's leg list
as the compiled set itself states it, in both directions, before
any step is emitted.

The artifact's cap split is a priced note — basis, partitions
("year x form"), priced_into — where the contract carries partition
values (CapSplit parts). The adapter derives the parts from the
counts master, the note's stated basis: the distinct (form, year)
cells standing in the master for the entry's dependents. A capped
entry no dependent of which stands in the master is a named
adapter refusal, never an invented partition.

Legs of the form `form(<name>)` are references into the template
forms the stage-a templates compilation read; the emitted artifact
carries no query text for them (their only consumers are the seven
template sets). The adapter refuses them by name rather than
inventing a fire: `form_leg_refusals` carries each one with its
consumers, and `adapt` raises AdapterRefusal unless the caller
carries the refusals explicitly (adapt(..., allow_form_refusals=
True) emits the plan over the fireable legs only and reports the
refused legs on the returned plan record).
"""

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
    """Each consumer's leg list as the compiled set states it:
    a leaf's legs plus its or-series terms as or(<term>) legs, and
    a named set's legs. Compositions consume members, not legs,
    and stand outside the plan's two-level graph."""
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
    Returns (split, None), (None, None) for an uncapped entry, or
    (None, refusal) for a capped entry no dependent of which stands
    in the master."""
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
    on a failed inversion, on a capped entry with no derivable
    partition values, or — unless allow_form_refusals — on the
    form legs, which carry no query text as emitted."""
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
