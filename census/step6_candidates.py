"""Step 6 candidate attribution: which compiled forms price in
which (state x class) cell, and what each candidate costs.

The attribution rules are the census detection matrix's own
reads, encoded: battery leaf families carry their office in
their source names (nu_ = the nonuse forms, nd_/ndv_ = the
not-designated forms, the zero sets = the none-at-anchor
material), the probe compositions are the tag templates the
matrix prices per class through a class leg, and the span
detectors carry their target state on their face. A candidate
may serve several cells; it is scored in each cell against that
cell's register verdict.

Costs are firing-plan legs: a leaf or set costs its legs, a
composition the union of its members' legs, an intersection
variant the union of both sides' legs, a fence variant the base
candidate's legs plus the fence source's. Span chains cost
their distinct slot sets (the harvested leaf sets their slots
read); the chains' local evaluation is free, per the plan.
"""

from __future__ import annotations

CLASSES = ("ir", "fx", "cp", "cr", "eq")

FAMILIES = {
    "position": ("active_ye", "holding"),
    "transaction": ("initiation", "increase", "decrease"),
    "termination": (
        "exited_ye",
        "termination_closure",
        "termination_completion",
        "termination_causation",
        "termination_s3",
        "none_at_anchor",
    ),
    "dedesignation": (
        "dedesignated",
        "dedesignation_event_prior",
        "dedesignation_event_in_year",
    ),
    "nonuse": (
        "inactive",
        "nonuse_absence",
        "nonuse_did_not_hold",
        "nonuse_denial",
    ),
    "permission": (
        "nonuse_permission",
        "nonuse_programme",
        "nonuse_potential_only",
    ),
    "policy": ("nonuse_policy_mechanics",),
    "designation": ("not_designated",),
    "aoci": ("aoci_live", "aoci_residue"),
    "issuer": ("issuer_side",),
    "embedded": ("embedded_bifurcated",),
    "stance": ("futures_stance",),
    "npns": ("npns_election",),
    "mention": ("mention_only",),
}
STATE_FAMILY = {state: fam for fam, states in FAMILIES.items() for state in states}

# The register verdict each state's candidates score against.
# Component states score against the verdict they serve (the
# matrix's own pricing form: term legs at 12/15 EXITED, NU forms
# as INACTIVE members). none_at_anchor carries a second read
# against inactive, named in the record.
VERDICT_HOME = {
    "active_ye": "active_ye",
    "holding": "active_ye",
    "initiation": "active_ye",
    "exited_ye": "exited_ye",
    "termination_closure": "exited_ye",
    "termination_completion": "exited_ye",
    "termination_causation": "exited_ye",
    "termination_s3": "exited_ye",
    "none_at_anchor": "exited_ye",
    "inactive": "inactive",
    "nonuse_absence": "inactive",
    "nonuse_did_not_hold": "inactive",
    "nonuse_denial": "inactive",
    "nonuse_permission": "inactive",
    "nonuse_programme": "inactive",
    "nonuse_potential_only": "inactive",
    "dedesignated": "dedesignated",
    "dedesignation_event_prior": "dedesignated",
    "dedesignation_event_in_year": "dedesignated",
    "aoci_live": "active_ye",
    "aoci_residue": "exited_ye",
    "issuer_side": "active_ye",
    "embedded_bifurcated": "active_ye",
    "futures_stance": "active_ye",
    "npns_election": "inactive",
    "not_designated": "active_ye",  # feature read; see the record
    "nonuse_policy_mechanics": "inactive",  # burden mass read
    "mention_only": "inactive",  # negative read; see the record
    "increase": "active_ye",
    "decrease": "active_ye",
}

# Axis-limited cells (the matrix's n/a): the state does not
# apply to the class.
AXIS_LIMITED = {("issuer_side", cls) for cls in CLASSES if cls != "eq"} | {
    ("futures_stance", cls) for cls in CLASSES if cls != "cp"
}


def _leaf_family(source: str) -> str:
    """The office a battery leaf's source name carries."""
    if ".nu_" in source or source.startswith("gen.nu_"):
        return "nonuse"
    if ".nd_" in source or ".ndv_" in source:
        return "not_designated"
    if "specimen" in source:
        return "specimen"
    return "position"


def _set_family(name: str) -> str:
    if name.startswith("gen.zero_") or "_outstanding" in name:
        return "none_at_anchor"
    if name.startswith("gen.nu_") or ".nu_" in name:
        return "nonuse"
    if "dedesig" in name:
        return "dedesignated"
    if "reclass" in name or "aoci" in name or name == "gen.oci":
        return "aoci"
    return "shared"


# Probe compositions and their state office (the matrix's tag
# templates); view-kind compositions are not document verdicts.
PROBE_STATES = {
    "AS_YEAR": "holding",
    "ASAIY": "holding",
    "ACT_YEAR": "initiation",
    "ACT_NV_YEAR": "initiation",
    "ACT_FV_YEAR": "initiation",
    "ACT_V_YEAR": "initiation",
    "ACT_AMB_YEAR": "initiation",
    "ACT_GEN": "initiation",
    "ACT_AMB_GEN": "initiation",
    "CONT_USE": "initiation",
    "REM_TERM": "exited_ye",
    "ZERO": "none_at_anchor",
    "MAT_FUT": "holding",
    "MAT_FUT_NV": "holding",
    "MAT_FUT_FV": "holding",
    "MAT_FUT_V": "holding",
    "MAT_AMB_FUT": "holding",
    "NVY": "active_ye",
    "FVY": "active_ye",
    "VY": "active_ye",
    "NVNY": "active_ye",
    "FVNY": "active_ye",
    "VNY": "active_ye",
    "VAL_MODEL": "active_ye",
    "BS_LOC": "active_ye",
    "FVAIY": "active_ye",
    "FVAINY": "active_ye",
}


class Candidates:
    """Candidate doc sets with attribution and cost, built from
    the campaign's merged fires over the compiled artifact."""

    def __init__(self, compiled: dict, fires: dict[str, frozenset | None]):
        self.compiled = compiled
        self.fires = dict(fires)
        self.legs: dict[str, frozenset] = {}
        self.kind: dict[str, str] = {}
        self.leaves = {leaf["key"]: leaf for leaf in compiled["leaves"]}
        self.sets = {s["name"]: s for s in compiled["sets"]}
        self.comps = {c["name"]: c for c in compiled["compositions"]}
        for key, leaf in self.leaves.items():
            name = f"leaf:{key}"
            self.kind[name] = "leaf"
            self.legs[name] = frozenset(leaf["legs"])
        for sname, named in self.sets.items():
            name = f"set:{sname}"
            self.kind[name] = "set"
            self.legs[name] = frozenset(named["legs"])
        for cname in self.comps:
            name = f"comp:{cname}"
            self.kind[name] = "composition"
            self.legs[name] = self._comp_legs(cname, seen=set())
        self._build_unions()
        self._build_derived()

    def _comp_legs(self, name: str, seen: set) -> frozenset:
        if name in seen:
            return frozenset()
        seen.add(name)
        comp = self.comps.get(name)
        if comp is None:
            return frozenset()
        out: set = set()
        for member in comp["members"]:
            if member in self.leaves:
                out.update(self.leaves[member]["legs"])
            elif member in self.sets:
                out.update(self.sets[member]["legs"])
            elif member in self.comps:
                out.update(self._comp_legs(member, seen))
            elif member.startswith(("phrase(", "token(", "near(", "or(", "nearjoin(")):
                out.add(member)
        return frozenset(out)

    def _union(self, names) -> frozenset:
        out: frozenset = frozenset()
        for name in names:
            docs = self.fires.get(name)
            if docs:
                out = out | docs
        return out

    def _union_legs(self, names) -> frozenset:
        out: frozenset = frozenset()
        for name in names:
            out = out | self.legs.get(name, frozenset())
        return out

    def _build_unions(self):
        """Per-class carrier / nonuse / mention unions: the
        intersection and fence material of the derived forms."""
        self.carrier: dict[str, frozenset] = {}
        self.carrier_legs: dict[str, frozenset] = {}
        self.nonuse_union: dict[str, frozenset] = {}
        self.nonuse_legs: dict[str, frozenset] = {}
        for cls in CLASSES:
            names = [
                f"leaf:{key}"
                for key, leaf in self.leaves.items()
                if leaf["class"] == cls and _leaf_family(leaf["source"]) == "position"
            ]
            names += [
                f"comp:{c['name']}"
                for c in self.compiled["compositions"]
                if c.get("class") == cls and c["kind"] != "view"
            ]
            self.carrier[cls] = self._union(names)
            self.carrier_legs[cls] = self._union_legs(names)
            nu = [
                f"leaf:{key}"
                for key, leaf in self.leaves.items()
                if leaf["class"] == cls and _leaf_family(leaf["source"]) == "nonuse"
            ]
            nu += [
                f"leaf:{key}"
                for key, leaf in self.leaves.items()
                if leaf["class"] == "gen" and _leaf_family(leaf["source"]) == "nonuse"
            ]
            nu += [
                f"set:{s['name']}"
                for s in self.compiled["sets"]
                if _set_family(s["name"]) in ("nonuse", "none_at_anchor")
            ]
            self.nonuse_union[cls] = self._union(
                [n for n in nu if not n.startswith("leaf:") or True]
            )
            self.nonuse_legs[cls] = self._union_legs(nu)
        mention = [
            f"leaf:{key}"
            for key, leaf in self.leaves.items()
            if leaf["class"] == "gen"
            and _leaf_family(leaf["source"]) == "position"
            and not any(
                part in leaf["source"]
                for part in ("near_", "tail_", "x_", "cash_flow", "designated")
            )
        ]
        self.mention_union = self._union(mention)
        self.mention_legs = self._union_legs(mention)

    def _derive(self, name: str, docs, legs, kind: str):
        if docs is None:
            return
        self.fires[name] = docs
        self.legs[name] = legs
        self.kind[name] = kind

    def _build_derived(self):
        """Intersection variants (gen material and probe tags
        count toward a class only through the class leg) and
        fence-difference variants, per cell family."""
        for key, leaf in self.leaves.items():
            if leaf["class"] != "gen":
                continue
            base = f"leaf:{key}"
            if self.fires.get(base) is None:
                continue
            for cls in CLASSES:
                self._derive(
                    f"{base}@{cls}",
                    self.fires[base] & self.carrier[cls],
                    self.legs[base] | self.carrier_legs[cls],
                    "leaf@class",
                )
        for cname, _state in PROBE_STATES.items():
            base = f"comp:{cname}"
            if self.fires.get(base) is None:
                continue
            for cls in CLASSES:
                self._derive(
                    f"{base}@{cls}",
                    self.fires[base] & self.carrier[cls],
                    self.legs[base] | self.carrier_legs[cls],
                    "probe@class",
                )

    def fence(self, name: str, cls: str, fence: str) -> str | None:
        """The fence-difference variant of a candidate, built on
        demand: position-side cells fence the nonuse and mention
        unions; nonuse/termination cells fence the carrier."""
        if fence == "nonuse":
            fdocs, flegs = self.nonuse_union[cls], self.nonuse_legs[cls]
        elif fence == "mention":
            fdocs, flegs = self.mention_union, self.mention_legs
        elif fence == "position":
            fdocs, flegs = self.carrier[cls], self.carrier_legs[cls]
        else:
            return None
        variant = f"{name}\\f:{fence}"
        if variant not in self.fires:
            base = self.fires.get(name)
            if base is None:
                return None
            self._derive(
                variant, base - fdocs, self.legs[name] | flegs, "fence-variant"
            )
        return variant

    # -- cell attribution --------------------------------------

    def cell_candidates(self, state: str, cls: str) -> list[str]:
        """The candidate names pricing in one cell, by the
        matrix's attribution rules."""
        out: list[str] = []
        fam = STATE_FAMILY[state]
        if state in ("active_ye", "holding", "initiation"):
            for key, leaf in self.leaves.items():
                if _leaf_family(leaf["source"]) != "position":
                    continue
                if leaf["class"] == cls:
                    out.append(f"leaf:{key}")
                elif leaf["class"] == "gen":
                    out.append(f"leaf:{key}@{cls}")
            for comp in self.compiled["compositions"]:
                if comp.get("class") == cls and comp["kind"] != "view":
                    if state == "active_ye" or comp["name"] in PROBE_STATES:
                        out.append(f"comp:{comp['name']}")
            for pname, pstate in PROBE_STATES.items():
                if pstate == state:
                    out.append(f"comp:{pname}@{cls}")
            if state == "active_ye" and cls == "ir":
                out += ["span:mc1_ir", "span:mc1_ir@cap20", "span:mc1_ir@cap15"]
        elif state == "exited_ye" or state.startswith("termination_"):
            out += [
                "span:termination_combination",
                "span:termination_combination@cap20",
                "span:termination_combination@cap15",
            ]
            comp_name = {
                "termination_closure": "span:termination_closure",
                "termination_completion": "span:termination_completion",
                "termination_causation": "span:termination_causation",
                "termination_s3": "span:termination_s3",
            }.get(state)
            if comp_name:
                out += [comp_name, f"{comp_name}@cap20", f"{comp_name}@cap15"]
            if state == "exited_ye":
                out.append(f"comp:REM_TERM@{cls}")
                for key, leaf in self.leaves.items():
                    if leaf["source"] == "gen.discontinued_hedge_acct":
                        out.append(f"leaf:{key}@{cls}")
        elif state == "none_at_anchor":
            out += [
                "span:none_at_anchor",
                "span:none_at_anchor@cap20",
                "span:none_at_anchor@cap15",
                "comp:ZERO",
            ]
            for sname in self.sets:
                if _set_family(sname) == "none_at_anchor":
                    out.append(f"set:{sname}")
            for key, leaf in self.leaves.items():
                if _leaf_family(leaf["source"]) == "nonuse" and (
                    leaf["class"] == cls or leaf["class"] == "gen"
                ):
                    suffix = f"@{cls}" if leaf["class"] == "gen" else ""
                    out.append(f"leaf:{key}{suffix}")
        elif fam in ("nonuse", "permission"):
            span = {
                "inactive": None,
                "nonuse_absence": "span:nu_absence",
                "nonuse_did_not_hold": "span:none_at_anchor",
                "nonuse_denial": "span:nu_absence",
                "nonuse_permission": "span:nu_permission",
                "nonuse_programme": "span:nu_programme",
                "nonuse_potential_only": "span:nu_potential",
            }[state]
            if span:
                out += [span, f"{span}@cap20", f"{span}@cap15"]
            if state in ("inactive", "nonuse_absence", "nonuse_denial"):
                for key, leaf in self.leaves.items():
                    if _leaf_family(leaf["source"]) != "nonuse":
                        continue
                    if leaf["class"] == cls:
                        out.append(f"leaf:{key}")
                    elif leaf["class"] == "gen":
                        out.append(f"leaf:{key}@{cls}")
            if state in ("inactive", "nonuse_did_not_hold"):
                for sname in self.sets:
                    if _set_family(sname) in ("nonuse", "none_at_anchor"):
                        out.append(f"set:{sname}")
        elif fam == "dedesignation":
            for key, leaf in self.leaves.items():
                if leaf["source"] == "gen.near_dedesig_hedge":
                    out.append(f"leaf:{key}")
            for sname in self.sets:
                if _set_family(sname) == "dedesignated":
                    out.append(f"set:{sname}")
        elif state == "aoci_live":
            out += ["span:aoci_live", "span:aoci_live@cap20", "span:aoci_live@cap15"]
            for sname in self.sets:
                if _set_family(sname) == "aoci":
                    out.append(f"set:{sname}")
        elif state == "aoci_residue":
            if cls == "ir":
                out += [
                    "span:aoci_residue",
                    "span:aoci_residue@cap20",
                    "span:aoci_residue@cap15",
                ]
                for sname in self.sets:
                    if _set_family(sname) == "aoci":
                        out.append(f"set:{sname}")
        elif state == "issuer_side":
            out += [
                "span:issuer_side",
                "span:issuer_side@cap20",
                "span:issuer_side@cap15",
            ]
            for key, leaf in self.leaves.items():
                if leaf["class"] == "eq" and (
                    "warrant" in leaf["source"] or "gq_" in leaf["source"]
                ):
                    out.append(f"leaf:{key}")
        elif state == "embedded_bifurcated":
            if cls == "eq":
                for key, leaf in self.leaves.items():
                    if leaf["class"] == "eq" and (
                        "bifurcated" in leaf["source"] or "embedded" in leaf["source"]
                    ):
                        out.append(f"leaf:{key}")
        elif state == "futures_stance":
            out += [
                "span:futures_stance",
                "span:futures_stance@cap20",
                "span:futures_stance@cap15",
            ]
            for key, leaf in self.leaves.items():
                if leaf["class"] == "cp" and "futures" in leaf["source"]:
                    out.append(f"leaf:{key}")
        elif state == "npns_election":
            if cls == "cp":
                out += [
                    "span:npns_election",
                    "span:npns_election@cap20",
                    "span:npns_election@cap15",
                ]
        elif state == "not_designated":
            for key, leaf in self.leaves.items():
                if _leaf_family(leaf["source"]) == "not_designated" and (
                    leaf["class"] == cls or leaf["class"] == "gen"
                ):
                    suffix = f"@{cls}" if leaf["class"] == "gen" else ""
                    out.append(f"leaf:{key}{suffix}")
            for comp in self.compiled["compositions"]:
                if comp["kind"] == "list-bridge" and comp.get("class") == cls:
                    out.append(f"comp:{comp['name']}")
        elif state == "mention_only":
            for key, leaf in self.leaves.items():
                if (
                    leaf["class"] == "gen"
                    and _leaf_family(leaf["source"]) == "position"
                ):
                    out.append(f"leaf:{key}")
                elif leaf["class"] == "crypto" and cls == "cp":
                    out.append(f"leaf:{key}")
        # Dedupe, keep only candidates the campaign resolved.
        seen: set[str] = set()
        resolved: list[str] = []
        for name in out:
            if name not in seen:
                seen.add(name)
                resolved.append(name)
        return resolved
