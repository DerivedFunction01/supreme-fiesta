"""Docset assembly (M8/M9): pattern-driven specimens on demand
(§5.3) and the merged population specimen over a request's
document set."""

from __future__ import annotations

import random
from dataclasses import replace

from generator2.composer import Specimen, assemble, bundle, expand_persona
from generator2.contracts import (
    ActionPlan,
    NonuseSemantics,
    PlanOrigin,
    Request,
    RiskClass,
)
from generator2.records import UnresolvedReference
from generator2.state import Corroboration, ProofObligations, classification_map
from generator2.stock import names


def render_pattern_specimen(pattern_id: str, request: Request, seed: int) -> Specimen:
    """A pattern-driven assembly (§5.3: a pattern in the stock must
    be realizable on demand): the named pattern governs the list
    draw of the specimen assembled from the request."""
    data = bundle()
    if pattern_id not in data.intents.patterns:
        raise UnresolvedReference(
            f"pattern {pattern_id!r} is not an intents/patterns record"
        )
    return assemble(request, seed, list_pattern_override=pattern_id)


def assemble_docset(request: Request, seed: int) -> Specimen:
    """The docsets surface (M8/M9): a SET of documents, one per registrant, merged as a
    population record; positions carry document/registrant. First: the request's
    persona; the rest, distinct seeded registrant draws."""
    if request.documents < 2:
        return assemble(request, seed)
    data = bundle()
    rng = random.Random(f"docset:{seed}")
    first = expand_persona(request, rng, data)
    personas = [first]
    seen = {first.name}
    while len(personas) < request.documents:
        company = names.draw(rng)
        if company.name in seen:
            continue
        seen.add(company.name)
        personas.append(
            replace(
                first,
                name=company.name,
                ticker=company.ticker,
                pinned=frozenset(),
            )
        )
    specimens = [
        assemble(
            replace(request, persona=doc_persona, documents=1),
            seed + 7919 * i,
            document=f"doc-{i + 1}",
        )
        for i, doc_persona in enumerate(personas)
    ]
    return _merge_docset(specimens, seed)


def _merge_docset(specimens: list[Specimen], seed: int) -> Specimen:
    """Merge per-document specimens into the population specimen: positions re-keyed,
    obligations merged over new keys, (document, registrant) attribution throughout.
    A carried class is not non-use; corroborations only for carried classes."""
    first = specimens[0]
    positions = []
    id_maps: list[dict[str, str]] = []
    for spec in specimens:
        mapping: dict[str, str] = {}
        for pos in spec.state.positions:
            new_id = f"p{len(positions) + 1}"
            mapping[pos.id] = new_id
            positions.append(replace(pos, id=new_id))
        id_maps.append(mapping)

    def merged_map(attr: str) -> dict:
        out: dict = {}
        for spec, mapping in zip(specimens, id_maps, strict=True):
            if spec.state.proofs is None:
                continue
            for old, value in getattr(spec.state.proofs, attr).items():
                out[mapping[old]] = value
        return out

    proofs = ProofObligations(
        anchor_year=first.state.fiscal_year,
        derivative_present=any(
            spec.state.proofs is not None and spec.state.proofs.derivative_present
            for spec in specimens
        ),
        bs_location=merged_map("bs_location"),
        remaining_term=merged_map("remaining_term"),
        valuation_context=merged_map("valuation_context"),
        quantitative_evidence=merged_map("quantitative_evidence"),
        transaction_actions=merged_map("transaction_actions"),
        realization=tuple(
            item
            for spec in specimens
            if spec.state.proofs is not None
            for item in spec.state.proofs.realization
        ),
        future_maturity_consistent=all(
            spec.state.proofs is None or spec.state.proofs.future_maturity_consistent
            for spec in specimens
        ),
        corroborated_classes=frozenset(
            cls
            for spec in specimens
            if spec.state.proofs is not None
            for cls in spec.state.proofs.corroborated_classes
        ),
        list_slot_proofs=tuple(
            proof
            for spec in specimens
            if spec.state.proofs is not None
            for proof in spec.state.proofs.list_slot_proofs
        ),
        classification=classification_map(tuple(positions)),
    )
    placed_classes = {p.risk_class for p in positions}
    nonuse: dict[RiskClass, NonuseSemantics] = {}
    for spec in specimens:
        for risk_class, semantics in spec.state.nonuse.items():
            if risk_class not in placed_classes:
                nonuse.setdefault(risk_class, semantics)
    corroborations: list[Corroboration] = []
    for spec in specimens:
        for corr in spec.state.corroborations:
            if corr not in corroborations and corr.risk_class in placed_classes:
                corroborations.append(corr)
    all_derived = all(spec.plan.origin is PlanOrigin.DERIVED for spec in specimens)
    derived_from: list = []
    if all_derived:
        for spec in specimens:
            for fact in spec.plan.derived_from:
                if fact not in derived_from:
                    derived_from.append(fact)
    plan = ActionPlan(
        legs=tuple(leg for spec in specimens for leg in spec.plan.legs),
        none_at_anchor=frozenset(
            cls for spec in specimens for cls in spec.plan.none_at_anchor
        ),
        origin=PlanOrigin.DERIVED if all_derived else PlanOrigin.DRAWN,
        derived_from=tuple(derived_from),
    )
    gen_truth = any(spec.state.gen_truth for spec in specimens)
    state = replace(
        first.state,
        positions=tuple(positions),
        nonuse=nonuse,
        mention_classes=frozenset(
            cls for spec in specimens for cls in spec.state.mention_classes
        ),
        documents=tuple(f"doc-{i + 1}" for i in range(len(specimens))),
        gen_truth=gen_truth,
        gen_resolved_to=next(
            (spec.state.gen_resolved_to for spec in specimens if spec.state.gen_truth),
            None,
        )
        if gen_truth
        else None,
        cp_crypto=any(spec.state.cp_crypto for spec in specimens),
        ccirs_notes=tuple(
            note for spec in specimens for note in spec.state.ccirs_notes
        ),
        corroborations=tuple(corroborations),
        proofs=proofs,
    )
    return Specimen(
        text="\n\n".join(spec.text for spec in specimens),
        state=state,
        persona=first.persona,
        plan=plan,
        renders=tuple(render for spec in specimens for render in spec.renders),
        seed=seed,
    )
