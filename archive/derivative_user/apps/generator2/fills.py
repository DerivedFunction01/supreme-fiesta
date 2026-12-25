"""The composer's proof fills: the proof-carrier and classification
fields grounded from render traces (§3.4/§3.5), and the designation
record sets that ground them."""

from __future__ import annotations

import re
from dataclasses import replace
from typing import TYPE_CHECKING

from generator2 import engine
from generator2.contracts import ActionLeg
from generator2.state import DesignationStatus, StateRecord, classification_map

if TYPE_CHECKING:
    from generator2.composer import DataBundle

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def _proof_fill(
    state: StateRecord, renders: tuple[engine.RenderResult, ...]
) -> StateRecord:
    """Fill proof-carrier fields from the render traces (§3.4: proved, not asserted) and
    rebuild the proof obligations over them. Instrument fills attach to the positions
    they name; state-slot fills to every position the leg placed."""
    by_pair = {(p.risk_class.value, p.instrument): p for p in state.positions}
    for render in renders:
        named = {
            f.detail
            for f in render.fills
            if f.kind == "entity" and f.source == "instruments"
        }
        targets = [pos for pair, pos in by_pair.items() if pair[1] in named]
        if not targets:
            continue
        for fill in render.fills:
            for pos in targets:
                if fill.kind == "array" and fill.source == "locations":
                    if pos.bs_location is None:
                        pos.bs_location = fill.value
                elif fill.kind == "array" and fill.source == "rem_term":
                    if pos.remaining_term is None:
                        pos.remaining_term = fill.value
                elif fill.kind == "array" and fill.source == "fv_terms":
                    pos.valuation_terms = True
                elif fill.kind == "array" and fill.detail == "amount:fair_value":
                    pos.fv_present = True
                elif fill.kind == "state" and fill.detail == "position":
                    if fill.source == "notional":
                        pos.notional_present = True
                    elif fill.source == "maturity_date":
                        pos.maturity_present = True
                        pos.stated_maturity_year = int(fill.value[-4:])
    if state.proofs is not None:
        proofs = replace(
            state.proofs,
            bs_location={p.id: p.bs_location for p in state.positions},
            remaining_term={p.id: p.remaining_term for p in state.positions},
            valuation_context={p.id: p.valuation_terms for p in state.positions},
            quantitative_evidence={
                p.id: p.quantitative_shape() for p in state.positions
            },
            future_maturity_consistent=all(
                p.stated_maturity_year is None
                or p.stated_maturity_year >= state.fiscal_year
                or p.terminated
                for p in state.positions
            ),
        )
        state = replace(state, proofs=proofs)
    return state


# The designation family's grounding records (shared/designation): the hedge-form
# records ground DESIGNATED, the not-designated record grounds NOT_DESIGNATED. Neither
# is the DEDESIGNATED event flag (R-B6) — that stands from the DEDESIGNATE leg alone.
_DESIGNATED_RECORDS = frozenset(
    {
        "sh_des_cash_flow_hedge",
        "sh_des_fair_value_hedge",
        "sh_des_net_investment_hedge",
        "sh_des_elect_hedge_accounting",
        # G-17 pool growth: fixture-extracted designation frames
        # (census/g17-pool-census.md) ground DESIGNATED identically.
        "sh_des_g17_acct_purposes",
        "sh_des_g17_hedging_instruments",
        "sh_des_g17_cf_acct_purposes",
        "sh_des_g17_fv_acct_purposes",
        "sh_des_g17_cf_method",
        "sh_des_g17_fv_of_debt",
        "sh_des_g17_cf_forecasted",
        "sh_des_g17_ni_foreign_op",
        "sh_des_g17_at_inception",
        "sh_des_g17_upon_entering",
        "sh_des_g17_elect_designate",
        "sh_des_g17_passive_inception",
    }
)
_NOT_DESIGNATED_RECORDS = frozenset(
    {
        "sh_des_not_designated",
        # G-17 pool growth: fixture-extracted not-designated frames.
        "sh_notdes_g17_no_designate_any",
        "sh_notdes_g17_not_designated_gaap",
        "sh_notdes_g17_not_designated_earnings",
        "sh_notdes_g17_economic_hedges",
        "sh_notdes_g17_no_designate_instruments",
    }
)


def _classification_fill(
    state: StateRecord,
    data: DataBundle,
    leg_renders: list[tuple[ActionLeg, engine.RenderResult]],
) -> StateRecord:
    """Ground classification fields the trace proves (§3.4), each only where a render
    over its own leg grounds it: designation, protection, stance (R-B11), bifurcation
    (R-B7). Others stay ungrounded; the classification map is rebuilt."""
    by_pair = {(p.risk_class, p.instrument): p for p in state.positions}
    for leg, render in leg_renders:
        if leg.instrument is None:
            continue
        pos = by_pair.get((leg.risk_class, leg.instrument))
        if pos is None:
            continue
        record = data.templates.get(render.record_key)
        if record is None:
            continue
        if record.id in _DESIGNATED_RECORDS:
            pos.designation = DesignationStatus.DESIGNATED
        elif record.id in _NOT_DESIGNATED_RECORDS:
            pos.designation = DesignationStatus.NOT_DESIGNATED
        if record.family == "protection":
            if "bought" in record.id:
                pos.protection_side = "bought"
            elif "sold" in record.id or "seller" in record.id:
                pos.protection_side = "sold"
        if record.family == "stance" and "future" in pos.instrument:
            if record.id.startswith("sta-party"):
                pos.futures_stance = "party"
            elif record.id.startswith("sta-frame"):
                pos.futures_stance = "cftc"
        if "bifurc" in record.id or "bifurc" in record.skeleton.lower():
            pos.bifurcated = True
    if state.proofs is not None:
        state = replace(
            state,
            proofs=replace(
                state.proofs, classification=classification_map(state.positions)
            ),
        )
    return state


def _near_pair_failures(
    spec: object, renders: tuple[engine.RenderResult, ...]
) -> tuple[str, ...]:
    """NearPairs are proved against the render trace (§3.5): both
    forms in one rendered sentence, within the priced width."""
    failures: list[str] = []
    sentences: list[list[str]] = []
    for render in renders:
        for sentence in _SENTENCE_SPLIT_RE.split(render.text):
            sentences.append(sentence.replace(",", " ").lower().split())
    for pair in getattr(spec, "near_pairs", ()):
        ok = False
        for tokens in sentences:
            if pair.a in tokens and pair.b in tokens:
                if abs(tokens.index(pair.a) - tokens.index(pair.b)) <= pair.width:
                    ok = True
                    break
            joined = " ".join(tokens)
            if pair.a in joined and pair.b in joined:
                a_at = joined.index(pair.a)
                b_at = joined.index(pair.b)
                if (
                    abs(len(joined[:a_at].split()) - len(joined[:b_at].split()))
                    <= pair.width
                ):
                    ok = True
                    break
        if not ok:
            failures.append(
                f"near pair ({pair.a!r}, {pair.b!r}) does not realize "
                f"within width {pair.width} in one sentence"
            )
    return tuple(failures)
