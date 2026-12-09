"""Stage A over TemplateIR: node lowering, the governed
product, and the firing plan.

The TemplateIR side of the lowering compiler (the battery side
lives in `families.stagea`): a TemplateNode lowers to leaves
plus compositions, evaluation-only forms (NOT, COUNT, REL) and
the obligations flat leaves cannot carry (year comparisons,
record-priced chain reads) riding the composition they belong
to, named. The governed product construction and the
dependency-ordered firing plan stand here as the step's two
output forms.
"""

from __future__ import annotations

from dataclasses import dataclass

from derivative_user.engine.families.eftsleaf import (
    EFTSLeafIR,
    NearLeg,
    PhraseLeg,
    TokenLeg,
)
from derivative_user.engine.families.stagea import (
    ERAS,
    LOOSE_HEADS,
    STRICT_CORES,
    UNMEASURED_HEADS,
    CompiledLeaf,
    Composition,
    LoweringError,
    NamedSet,
    NearPart,
    Refusal,
    _compile,
    leg_key,
    refusal_facts,
    register_pattern_legs,
    tokenize_phrase,
)
from derivative_user.engine.families.twostage import NodeKind, TemplateNode

# -- TemplateIR lowering --------------------------------------------
# A TemplateNode lowers to leaves plus compositions; evaluation-
# only forms (NOT, COUNT, REL) and obligations the flat leaves
# cannot carry (year comparisons, proximity the record prices
# as a chain read) ride the composition they belong to, named.


@dataclass(frozen=True, slots=True)
class NodeResult:
    leaves: tuple[CompiledLeaf, ...] = ()
    compositions: tuple[Composition, ...] = ()
    refusals: tuple[Refusal, ...] = ()


def _year_obligation(node: TemplateNode) -> str:
    operand = (
        f"the literal year {node.year}"
        if node.year is not None
        else "the bound year anchor"
    )
    relation = node.relation.value if node.relation is not None else "?"
    return (
        f"year comparison ({relation} {operand}): the year-token "
        "set rides as the terminal hop of this compound's sentence "
        "path at Stage B, bound to the class, the verb, and the "
        "derivative core — all three (inventory section 7); the "
        "comparison never reads document metadata"
    )


class _Lowerer:
    def __init__(self, *, cls: str) -> None:
        self.cls = cls
        self.leaves: list[CompiledLeaf] = []
        self.compositions: list[Composition] = []
        self.refusals: list[Refusal] = []
        self.counter = 0
        # While lowering a compound's children, a child leaf
        # that refuses on anchor-missing alone is operand
        # material of the compound (its priced use is as the
        # compound's operand), not a refusal: it joins the
        # composition as a material member. Standalone entries
        # and NEAR pairs keep their refusals.
        self.material_mode = False

    def _name(self, base: str) -> str:
        self.counter += 1
        return f"{base}#{self.counter}"

    def _leaf(
        self,
        leaf: EFTSLeafIR,
        *,
        provenance: str,
        disposition: str,
        obligations: tuple[str, ...] = (),
        width_basis: dict[int, str] | None = None,
    ) -> str | None:
        facts = refusal_facts(leaf, width_basis=width_basis)
        if facts:
            if self.material_mode and facts == ("anchor-missing",):
                if leaf.legs:
                    return leg_key(leaf.legs[0])
                return f"or({leaf.or_series[0].lower()})"
            self.refusals.append(
                Refusal(provenance, facts, f"leaf refuses: {', '.join(facts)}")
            )
            return None
        compiled = _compile(
            leaf,
            provenance=provenance,
            source_id=provenance,
            cls=self.cls,
            disposition=disposition,
            obligations=obligations,
            width_basis=width_basis,
        )
        self.leaves.append(compiled)
        return compiled.key

    def lower(self, node: TemplateNode, name: str) -> tuple[str, ...]:
        """Lower a node; returns the member names it contributes
        to an enclosing composition (leaf keys and composition
        names), recording obligations on that composition."""
        kind = node.kind
        if kind is NodeKind.TERM:
            if len(node.terms) == 1 and " " not in node.terms[0]:
                leaf = EFTSLeafIR(legs=(TokenLeg(node.terms[0]),))
            elif len(node.terms) == 1:
                leaf = EFTSLeafIR(legs=(PhraseLeg(node.terms[0]),))
            else:
                leaf = EFTSLeafIR(or_series=tuple(node.terms))
            key = self._leaf(leaf, provenance=name, disposition="lowers-clean")
            return (key,) if key else ()
        if kind is NodeKind.PHRASE:
            leaf = EFTSLeafIR(legs=(PhraseLeg(node.text),))
            key = self._leaf(leaf, provenance=name, disposition="lowers-clean")
            return (key,) if key else ()
        if kind is NodeKind.NEAR:
            return self._near(node, name)
        if kind is NodeKind.YEAR_COMPARE:
            self.refusals.append(
                Refusal(
                    name,
                    ("temporal-subset-bound",),
                    "a year comparison lowered on its own is bound "
                    "to nothing: a temporal leg anchors only as a "
                    "compound element, bound to the risk class, "
                    "the verb, and the derivative core — all three "
                    "(inventory section 7)",
                )
            )
            return ()
        if kind is NodeKind.SLOT:
            self.refusals.append(
                Refusal(
                    name,
                    ("unsubstituted-slot",),
                    "a slot is drawn by substitution before "
                    "lowering; an unsubstituted slot has no form "
                    "to lower",
                )
            )
            return ()
        if kind is NodeKind.SEQUENCE:
            members = tuple(
                child.slot.name if child.slot is not None else "?"
                for child in node.children
            )
            self.compositions.append(
                Composition(
                    name=name,
                    kind="path",
                    members=members,
                    cls=self.cls,
                    eras=ERAS,
                    obligations=(
                        "the sentence lowers to one token path: an "
                        "OrderedJoin over the slot sets at their "
                        "path positions at Stage B, each hop within "
                        "its own width; negation slots are links in "
                        "the path, not a fence outside it; a slot "
                        "is a set-valued link at its position and "
                        "is never distributed over another slot "
                        "(the product of group sizes is a refused "
                        "expansion, not a path)",
                    ),
                )
            )
            return (name,)
        if kind in (NodeKind.AND, NodeKind.OR):
            return self._compound(node, name)
        if kind is NodeKind.NOT:
            members = self.lower(node.children[0], self._name(f"{name}/not"))
            self.compositions.append(
                Composition(
                    name=name,
                    kind="difference",
                    members=members,
                    cls=self.cls,
                    eras=ERAS,
                    obligations=(
                        "NOT is evaluation-only, never a leaf: a "
                        "document-level Difference (or a fence "
                        "difference over a NearJoin) at Stage B",
                    ),
                )
            )
            return (name,)
        if kind is NodeKind.COUNT:
            return self._count(node, name)
        if kind is NodeKind.REL:
            members = self.lower(node.children[0], self._name(f"{name}/rel"))
            self.compositions.append(
                Composition(
                    name=name,
                    kind="rel",
                    members=members,
                    cls=self.cls,
                    eras=ERAS,
                    obligations=(
                        "REL accumulates at the tree layer over "
                        "document sets (share of the max sibling); "
                        "no ChainSpec home (census lane C)",
                    ),
                )
            )
            return (name,)
        self.refusals.append(
            Refusal(
                name, ("unlowered-kind",), f"node kind {kind.value} has no lowering"
            )
        )
        return ()

    def _compound(self, node: TemplateNode, name: str) -> tuple[str, ...]:
        members: list[str] = []
        obligations: list[str] = []
        outer_mode = self.material_mode
        self.material_mode = True
        try:
            for index, child in enumerate(node.children):
                child_name = self._name(f"{name}/{index}")
                if child.kind is NodeKind.YEAR_COMPARE:
                    obligations.append(_year_obligation(child))
                    continue
                if child.kind is NodeKind.NOT:
                    inner = self.lower(child.children[0], self._name(f"{name}/fence"))
                    obligations.append(
                        "fence: the NOT child enters as a Difference "
                        f"over ({', '.join(inner)}) at evaluation, "
                        "never as a leaf"
                    )
                    continue
                members.extend(self.lower(child, child_name))
        finally:
            self.material_mode = outer_mode
        if node.children and all(
            child.kind is NodeKind.YEAR_COMPARE for child in node.children
        ):
            self.refusals.append(
                Refusal(
                    name,
                    ("temporal-subset-bound",),
                    "a compound of year comparisons alone binds "
                    "the temporal leg to no class, verb, or core",
                )
            )
            return ()
        composition = Composition(
            name=name,
            kind="and" if node.kind is NodeKind.AND else "or",
            members=tuple(members),
            cls=self.cls,
            eras=ERAS,
            obligations=tuple(obligations),
        )
        self.compositions.append(composition)
        return (name,)

    def _count(self, node: TemplateNode, name: str) -> tuple[str, ...]:
        members: list[str] = []
        outer_mode = self.material_mode
        self.material_mode = True
        try:
            for index, child in enumerate(node.children):
                members.extend(self.lower(child, self._name(f"{name}/{index}")))
        finally:
            self.material_mode = outer_mode
        if node.distinct:
            obligations = (
                "the distinct-probe accumulation: >= threshold "
                "DISTINCT member sets satisfied, two hits on the "
                "same anchor set counting once — the evaluator "
                "arm is chainspec.CountDistinct over document "
                "sets, its contracts twin the twostage distinct "
                "COUNT form (F2)",
            )
            kind = "count-distinct"
        else:
            obligations = (
                "COUNT accumulates at the tree layer over "
                "document sets; no ChainSpec home (census lane C)",
            )
            kind = "count"
        self.compositions.append(
            Composition(
                name=name,
                kind=kind,
                members=tuple(members),
                cls=self.cls,
                eras=ERAS,
                obligations=obligations,
                threshold=node.threshold,
            )
        )
        return (name,)

    def _near(self, node: TemplateNode, name: str) -> tuple[str, ...]:
        outer_mode = self.material_mode
        self.material_mode = False
        try:
            return self._near_inner(node, name)
        finally:
            self.material_mode = outer_mode

    def _near_inner(self, node: TemplateNode, name: str) -> tuple[str, ...]:
        left, right = node.children
        for side in (left, right):
            if side.kind is NodeKind.OR:
                self.refusals.append(
                    Refusal(
                        name,
                        ("product-form",),
                        "a NEAR over an OR group is a group-NEAR "
                        "over a token set — the Cartesian product "
                        "form, refused as a lowering shape "
                        "(inventory section 5); the chain form is "
                        "the identity-preserving selection",
                    )
                )
                return ()
            if side.kind not in (NodeKind.TERM, NodeKind.PHRASE):
                self.refusals.append(
                    Refusal(
                        name,
                        ("near-operand-not-a-form",),
                        f"a NEAR operand is a {side.kind.value} "
                        "node; NEAR composes two surface forms",
                    )
                )
                return ()
        left_forms = left.terms if left.kind is NodeKind.TERM else (left.text,)
        right_forms = right.terms if right.kind is NodeKind.TERM else (right.text,)
        keys: list[str] = []
        for lform in left_forms:
            for rform in right_forms:
                part = NearPart(
                    left=tokenize_phrase(lform) if " " in lform else (lform.lower(),),
                    right=tokenize_phrase(rform) if " " in rform else (rform.lower(),),
                    width=node.width or 0,
                    left_phrase=lform if " " in lform else None,
                    right_phrase=rform if " " in rform else None,
                )
                pair_name = f"{name}[{lform}~{rform}]"
                if not part.quoted:
                    key = self._leaf(
                        EFTSLeafIR(
                            legs=(NearLeg(part.left[0], part.right[0], part.width),)
                        ),
                        provenance=pair_name,
                        disposition="lowers-clean",
                    )
                else:
                    try:
                        legs = register_pattern_legs(part)
                        obligations = (
                            "phrase position unbound at document "
                            "level (Stage B sentence-scope binding)",
                        )
                    except LoweringError as error:
                        if error.fact != "phrase-head-is-a-function-word":
                            self.refusals.append(
                                Refusal(pair_name, (error.fact,), str(error))
                            )
                            continue
                        phrase = part.left_phrase or part.right_phrase
                        other = (
                            part.right[0]
                            if part.left_phrase is not None
                            else part.left[0]
                        )
                        assert phrase is not None
                        legs = (PhraseLeg(phrase), TokenLeg(other))
                        obligations = (
                            f"NearJoin({part.width}) over the "
                            "phrase and instrument span sets at "
                            "Stage B: the phrase's head is a "
                            "function word, so no head-token NEAR "
                            "form exists (the prefixed verb "
                            "family's priced form)",
                        )
                    key = self._leaf(
                        EFTSLeafIR(legs=tuple(legs)),
                        provenance=pair_name,
                        disposition="lowers-with-loss",
                        obligations=obligations,
                    )
                    if key is None and self._pair_form_applies(pair_name, part):
                        key = pair_name
                if key:
                    keys.append(key)
        return tuple(keys)

    def _pair_form_applies(self, pair_name: str, part: NearPart) -> bool:
        """The anchor set's fair-value form: when the register-
        pattern leaf refuses on anchor-missing alone (its NEAR
        leg pairs an anchor token with a fragment/value token),
        the priced form is the bare pair plus the phrase leg —
        the pair rides as a Stage B NearJoin over the phrase-
        bound spans, the phrase leg under AND. The refusal is
        popped and the composition stands in its place."""
        if not self.refusals:
            return False
        last = self.refusals[-1]
        if last.source_id != pair_name or last.facts != ("anchor-missing",):
            return False
        phrase = part.left_phrase or part.right_phrase
        if phrase is None:
            return False
        self.refusals.pop()
        tokens = part.left if part.left_phrase is not None else part.right
        bare_pair = (tokens[0], tokens[-1])
        self.compositions.append(
            Composition(
                name=pair_name,
                kind="pair-form",
                members=(
                    leg_key(PhraseLeg(phrase)),
                    f"nearjoin({bare_pair[0]},{bare_pair[1]},{part.width})",
                ),
                cls=self.cls,
                eras=ERAS,
                obligations=(
                    "the bare pair (the phrase's first and last "
                    "tokens) rides as a Stage B NearJoin over "
                    "the phrase-bound spans, the phrase leg "
                    "under AND at filing level — the anchor "
                    "set's fair-value form; the leaf form "
                    "refuses because the pair's NEAR leg pairs "
                    "an anchor token with a fragment/value token",
                ),
            )
        )
        return True


def lower_node(node: TemplateNode, *, name: str, cls: str) -> NodeResult:
    """Lower one TemplateIR form (a template, an anchor set, a
    matrix cell, a view probe) to its leaves and compositions."""
    lowerer = _Lowerer(cls=cls)
    lowerer.lower(node, name)
    return NodeResult(
        leaves=tuple(lowerer.leaves),
        compositions=tuple(lowerer.compositions),
        refusals=tuple(lowerer.refusals),
    )


# -- The governed product construction -------------------------------


def governed_product(
    core_heads: tuple[str, ...],
    build_legs,
    *,
    cls: str,
    provenance: str,
) -> tuple[tuple[Composition, ...], tuple[Refusal, ...]]:
    """The section-5 refusal's one scoped exception: a product
    over STRICT cores only, each cell a full compound carrying
    every leg and inheriting compound binding entire. `build_legs`
    maps a core head token to the compound's legs with the head
    at its core position. A cell is a chain compound: its legs
    are links of one token path, so it compiles as a path
    composition (the flat leaf form refuses — no single leg of
    a chain anchors under the loose-anchor rule), its links
    carried entire. A loose head refuses (it takes path forms,
    fences, or individual pricing); an unmeasured head refuses
    (no product cell is built on an unmeasured head)."""
    cells: list[Composition] = []
    refusals: list[Refusal] = []
    for head in core_heads:
        cell = f"{provenance}[core={head}]"
        if head in LOOSE_HEADS:
            refusals.append(
                Refusal(
                    cell,
                    ("product-loose-core",),
                    f"core {head!r} is a loose head in the glue "
                    "census; loose cores take path forms, fences, "
                    "or individual pricing — no product cell",
                )
            )
            continue
        if head in UNMEASURED_HEADS or head not in STRICT_CORES:
            refusals.append(
                Refusal(
                    cell,
                    ("product-unmeasured-core",),
                    f"core {head!r} is unmeasured in the glue "
                    "census; it takes path forms until a census "
                    "extension measures it",
                )
            )
            continue
        legs = tuple(build_legs(head))
        cells.append(
            Composition(
                name=cell,
                kind="product-cell",
                members=tuple(leg_key(leg) for leg in legs),
                cls=cls,
                eras=ERAS,
                obligations=(
                    "compound binding entire: every cell carries "
                    "every leg of the compound, the core head at "
                    "its core position; the cell fires as the "
                    "Stage B OrderedJoin path over its links "
                    "(the flat leaf form refuses — no single "
                    "link of a chain anchors)",
                    "the tolerated hop carries the list-boundary "
                    "discipline: no list-boundary crossing — a "
                    "fire-time segmentation act at Stage B (the "
                    "T12 table specimen is its convicting case)",
                ),
            )
        )
    return tuple(cells), tuple(refusals)


# -- The firing plan ---------------------------------------------------


def build_firing_plan(
    leaves: tuple[CompiledLeaf, ...],
    sets: tuple[NamedSet, ...],
    compositions: tuple[Composition, ...],
    counts: dict,
) -> dict:
    """The dependency-ordered firing plan: every distinct leg
    fires once, shared legs first (the legs every dependent
    family reuses), then class legs by priced selectivity (the
    leg whose dependent leaves' recorded counts are smallest —
    the candidate set shrinks most per fire — runs earliest;
    uncounted legs run last in their class). A leg feeding a
    capped leaf prices its year x form cap-split into its fire,
    once. Compositions never fire: they intersect from the
    store, and stand after the legs they consume."""
    dependents: dict[str, list[str]] = {}
    leg_class: dict[str, str] = {}
    for compiled in leaves:
        for leg in compiled.leaf.legs:
            key = leg_key(leg)
            dependents.setdefault(key, []).append(compiled.source_id)
            leg_class.setdefault(key, compiled.cls)
        for term in compiled.leaf.or_series:
            key = f"or({term.lower()})"
            dependents.setdefault(key, []).append(compiled.source_id)
            leg_class.setdefault(key, compiled.cls)
    for named in sets:
        for leg in named.legs:
            dependents.setdefault(leg, []).append(named.name)
            leg_class.setdefault(leg, "shared")

    def recorded(source_id: str) -> int | None:
        row = counts.get(source_id)
        return None if row is None else row["total"]

    def is_capped(source_id: str) -> bool:
        row = counts.get(source_id)
        return bool(row and row["capped"])

    entries: list[dict] = []
    for leg, deps in dependents.items():
        total = sum(recorded(dep) or 0 for dep in deps)
        capped = any(is_capped(dep) for dep in deps)
        entry = {
            "leg": leg,
            "dependents": sorted(set(deps)),
            "shared": len(set(deps)) >= 2,
            "class": leg_class[leg],
            "recorded_total": total,
        }
        if capped:
            entry["cap_split"] = {
                "basis": (
                    "a dependent leaf carries a cell at the "
                    "10,000 cap (relation gte) in the counts master"
                ),
                "partitions": "year x form",
                "priced_into": "this leg's fire, once",
            }
        entries.append(entry)

    def tier(entry: dict) -> int:
        return 0 if entry["shared"] else 1

    def sort_key(entry: dict):
        if tier(entry) == 0:
            return (
                0,
                -len(entry["dependents"]),
                -entry["recorded_total"],
                entry["leg"],
            )
        total = entry["recorded_total"]
        return (1, entry["class"], total if total else 1 << 62, entry["leg"])

    entries.sort(key=sort_key)
    for index, entry in enumerate(entries):
        entry["order"] = index
    return {
        "entries": entries,
        "distinct_legs": len(entries),
        "shared_legs": sum(1 for entry in entries if entry["shared"]),
        "capped_legs": sum(1 for entry in entries if "cap_split" in entry),
        "compositions": [composition.name for composition in compositions],
    }


# -- Structure lowering ----------------------------------------------
# A sentence structure lowers to a probe composition over its
# operand sets (its probe's widths are the sentence window, the
# mining parameter — never a leaf width), a view composition
# over member tags, or a refusal in the census's three classes.

_CONTINGENT_FACTS = {
    "TABLE": "syntax:table-structure-invisible",
    "PNL_REC": "no-source-form",
    "UNCAT": "residue-by-definition",
}


def _walk(node: TemplateNode):
    yield node
    for child in node.children:
        yield from _walk(child)


def _operand_descriptors(node: TemplateNode) -> tuple[str, ...]:
    out: list[str] = []
    for part in _walk(node):
        if part.kind is NodeKind.SLOT and part.slot is not None:
            out.append(f"slot:{part.slot.name}")
        elif part.kind is NodeKind.TERM:
            out.extend(f"term:{term}" for term in part.terms)
        elif part.kind is NodeKind.PHRASE:
            out.append(f"phrase:{part.text}")
    return tuple(dict.fromkeys(out))


def lower_structure(template, *, obligations: tuple[str, ...] = ()) -> NodeResult:
    """Lower one StructureTemplate: contingent tags refuse with
    their named facts; views compose over member tags; direct
    and composite probes compose over their operand sets, the
    year obligation read off the probe's YEAR_COMPARE node (the
    F1 form carries it inside the tree — a probe lowered from
    its node alone no longer drops its year component)."""
    from derivative_user.engine.families.twostage import StructureForm

    tag = template.tag
    if template.form is StructureForm.CONTINGENT:
        fact = _CONTINGENT_FACTS.get(tag, "contingent")
        return NodeResult(refusals=(Refusal(tag, (fact,), template.contingent_reason),))
    assert template.probe is not None
    if template.form is StructureForm.VIEW:
        members = tuple(
            dict.fromkeys(
                term
                for part in _walk(template.probe)
                if part.kind is NodeKind.TERM
                for term in part.terms
            )
        )
        return NodeResult(
            compositions=(
                Composition(
                    name=tag,
                    kind="view",
                    members=members,
                    cls="gen",
                    eras=ERAS,
                    obligations=(
                        "a set-algebra rollup over the member "
                        "tags' probe sets — no leaves of its own; "
                        "it inherits the survival of the member "
                        "evidence that produced it",
                        *obligations,
                    ),
                ),
            )
        )
    probe = template.probe
    comp_obligations: list[str] = list(obligations)
    for part in _walk(probe):
        if part.kind is NodeKind.YEAR_COMPARE:
            comp_obligations.append(_year_obligation(part))
    if template.form is StructureForm.COMPOSITE:
        comp_obligations.append(
            "the three ends are not bound to one sentence in "
            "the leaf sets: Stage B obligation is an OrderedJoin "
            "over the sentence's token path (verb set -> "
            "instrument set -> value-anchor set, each hop a "
            "binary NEAR link at the mining-priced gap, all hops "
            "inside one sentence partition set, the year set as "
            "terminal hop)"
        )
    if any(
        part.kind is NodeKind.TERM and part.terms == ("derivative",)
        for part in _walk(probe)
    ):
        comp_obligations.append(
            "anchor leg, named: the filing-level derivative-"
            "subject hit — the probe's own legs are unanchored "
            "without it, and the AND is document-set algebra in "
            "the compiled output, not a Stage B obligation"
        )
    comp_obligations.append(
        "the tag's killer sets ride as document-level "
        "Difference compositions (evaluation-only), uniformly "
        "for the population; a negation inside the template's "
        "own sentence is a hop in its path, not this fence"
    )
    kind = "probe" if template.form is StructureForm.DIRECT else "probe-composite"
    return NodeResult(
        compositions=(
            Composition(
                name=tag,
                kind=kind,
                members=_operand_descriptors(probe),
                cls="gen",
                eras=ERAS,
                obligations=tuple(comp_obligations),
            ),
        )
    )
