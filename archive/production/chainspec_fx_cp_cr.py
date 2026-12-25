"""FX, CP, CR Pure ChainSpec Compiler & Evaluator (modular ClassSpec,
OrderedJoin, multi-TargetState forms over the standard TargetStates,
local Difference fences only, one evaluation per document.
"""
from __future__ import annotations

import time

from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Difference,
    NearJoin,
    OrderedJoin,
    SlotRef,
    TargetState,
    Union,
)
from derivative_user.engine.families.eftsleaf import (
    EFTSLeafIR,
    LockBasis,
    LockState,
    NearLeg,
    PhraseLeg,
    PhraseLock,
    TokenLeg,
    validate_leaf,
)
from production.chainspec_ast_utils import (
    local_near_fence,
    build_custom_multi_state_forms,
    build_fenced_root,
    dedup_slot_sets,
    phrase_slot,
    word_slot,
)
from production.class_compiler import (
    ClassSpec,
    DerivedClassForm,
    build_standard_class_forms,
    local_near_fence,
)
from production.efts_token_matcher import compile_phrase




_CP_COMMODITIES = (
    "commodity",
    "commodities",
    "natural gas",
    "crude oil",
    "heating oil",
    "jet fuel",
    "diesel",
    "diesel fuel",
    "fuel",
    "gasoline",
    "petroleum",
    "energy",
    "electricity",
    "power",
    "ethanol",
    "biodiesel",
    "biomass",
    "propane",
    "lng",
    "coal",
    "aluminum",
    "copper",
    "steel",
    "gold",
    "silver",
    "platinum",
    "iron ore",
    "nickel",
    "zinc",
    "precious metals",
    "base metals",
    "corn",
    "soybean",
    "soybeans",
    "wheat",
    "sugar",
    "coffee",
    "cocoa",
    "cotton",
    "grain",
    "livestock",
    "cattle",
    "hogs",
    "lumber",
    "timber",
    "pulp",
    "resin",
    "petrochemicals",
    "feedstock",
    "raw material",
    "raw materials",
)
_CP_DERIV_HEADS = (
    "swap",
    "forward",
    "futures",
    "option",
    "collar",
    "cap",
    "floor",
    "derivative",
)
_CP_COMPOUND_APS = frozenset(
    [f"{c} {h}" for c in _CP_COMMODITIES for h in _CP_DERIV_HEADS]
    + ["commodity hedge", "commodities hedge", "natural gas hedge", "crude oil hedge"]
    + [
        f"{p} {h}"
        for p in ("commodity price", "fixed commodity")
        for h in _CP_DERIV_HEADS
    ]
    + [
        "contracts for differences",
        "equity and commodity derivative",
        "commodity and equity derivative",
        "currency and commodity derivative",
        "commodity and currency derivative",
        "interest rate and commodity derivative",
        "commodity and interest rate derivative",
        "commodity and credit derivative",
        "credit and commodity derivative",
        "equity and commodity swap",
        "commodity and equity swap",
        "natural gas and crude oil futures",
        "oil and natural gas futures",
        "natural gas and crude oil swap",
        "oil and natural gas swap",
        "derivative commodity instrument",
        "derivative commodity contract",
        "commodity derivative instrument",
        "commodity derivative contract",
    ]
)

_FX_PREFIXES = (
    "foreign currency",
    "foreign exchange",
    "currency",
    "cross currency",
    "foreign currency exchange",
)
_FX_DERIV_HEADS = (
    "forward",
    "swap",
    "option",
    "collar",
    "futures",
    "derivative",
    "hedge",
)
_FX_COMPOUND_APS = frozenset(
    [f"{p} {h}" for p in _FX_PREFIXES for h in _FX_DERIV_HEADS]
    + [
        "cross currency interest rate swap",
        "non deliverable forward",
        "participating forward",
        "forward exchange",
        "forward currency",
        "forward foreign exchange",
        "forward foreign currency",
        "forward foreign currency exchange",
        "futures and foreign exchange",
        "euro forward",
        "yen forward",
        "pound forward",
        "sterling forward",
    ]
)

RC_STRICT_CONFIGS = {
    "fx": {
        "default_anchor": "foreign currency forward",
        "default_core": "forward",
        "aps": _FX_COMPOUND_APS,
        "cores": (
            "forward",
            "swap",
            "option",
            "derivative",
            "hedge",
            "hedging",
            "futures",
            "collar",
        ),
        "hedge_purpose": compile_phrase(
            r"\b(?:to\s+(?:hedge|mitigate|manage|reduce|protect|limit|offset|minimize)|"
            r"hedging|as\s+(?:a\s+)?hedges?|for\s+hedging|cash\s+flow\s+hedg|fair\s+value\s+hedg|net\s+investment\s+hedg|economic\s+hedge|"
            r"risk\s+management|foreign\s+(?:currency|exchange)\s+(?:risk|exposure|fluctuations?)|"
            r"exchange\s+rate\s+(?:risk|exposure|fluctuations?))\b",
        ),
        "class_fence": compile_phrase(
            r"\b(?:foreign\s+currency\s+translation\s+adjustment|cumulative\s+translation\s+adjustment|"
            r"translated\s+at\s+(?:the\s+)?(?:exchange\s+rates?|period\s+end|year\s+end)|"
            r"remeasurement\s+of\s+monetary\s+(?:assets|liabilities)|functional\s+currency\s+is|"
            r"insider\s+trading\s+policy|stock[\s-]+based\s+compensation|discontinued\s+operations|"
            r"reclassified\s+from\s+aoci|amortization\s+of\s+(?:loss|gain)|"
            r"consolidated\s+statements?\s+of\s+cash\s+flows|foreign\s+currency\s+transaction\s+(?:gains?|losses?)|"
            r"on\s+a\s+spot\s+basis|statements?\s+of\s+comprehensive\s+(?:income|loss)|"
            r"periodically|at\s+times|level\s+2\s+instruments|income\s+enhancement\s+transactions|accommodate\s+the\s+needs\s+of\s+customers|"
            r"significant\s+transactions\s+denominated\s+in\s+foreign\s+currencies|purchase\s+or\s+sell\s+goods\s+in\s+foreign\s+currencies|depreciation\s+(?:and\s+)?amortization|cash\s+(?:provided\s+by|used\s+in)\s+operating\s+activities)\b",
        ),
    },
    "cp": {
        "default_anchor": "commodity swap",
        "default_core": "swap",
        "aps": _CP_COMPOUND_APS,
        "cores": (
            "swap",
            "forward",
            "futures",
            "option",
            "collar",
            "cap",
            "floor",
            "swaption",
            "derivative",
            "hedge",
            "hedging",
        ),
        "hedge_purpose": compile_phrase(
            r"\b(?:to\s+(?:hedge|mitigate|manage|reduce|protect|limit|offset|lock\s+in)|"
            r"hedging|cash\s+flow\s+hedg|fair\s+value\s+hedg|economic\s+hedge|risk\s+management|"
            r"as\s+(?:a\s+)?hedges?|for\s+hedging|"
            r"commodity\s+price\s+(?:risk|exposure|fluctuations?|volatility)|"
            r"(?:natural\s+gas|crude\s+oil|oil|fuel|energy|electricity|power|metal|agricultural|raw\s+material)\s+price\s+(?:risk|exposure|fluctuations?|volatility))\b",
        ),
        "class_fence": compile_phrase(
            r"\b(?:normal\s+purchases?\s+(?:and\s+)?normal\s+sales|npns\s+scope\s+exception|"
            r"fuel\s+adjustment\s+(?:clause|surcharge|factor)|purchased\s+power\s+adjustment|"
            r"insider\s+trading\s+policy|stock[\s-]+based\s+compensation|discontinued\s+operations|"
            r"u\s*s\s+treasury\s+futures|"
            r"impairment\s+review|ceiling\s+test|proved\s+reserves|"
            r"commodity\s+futures\s+trading\s+commission|commodity\s+brokers?|commodity\s+dealers?|"
            r"pricing\s+options?|forward\s+purchase\s+contracts?|energy\s+consumption|end[\s-]+user\s+exception|commodity\s+exchange\s+act|employee\s+initiative|"
            r"foreign\s+currency\s+(?:risk|fluctuations?)\s+on\s+(?:certain\s+|sales,?\s+)?raw\s+materials?|"
            r"vice\s+president|to\s+manage\s+(?:market|financial|well-defined|certain)\s+(?:and\s+financial\s+)?risks?|exist\s+as\s+part\s+of\s+ongoing\s+business\s+operations|asset\s+retirement\s+obligations?)\b",
        ),
    },
    "cr": {
        "default_anchor": "credit default swap",
        "default_core": "swap",
        "aps": (
            "credit default swap",
            "credit derivative",
            "credit protection swap",
            "credit protection derivative",
            "first to default swap",
            "first to default credit swap",
            "risk participation agreement",
            "credit risk transfer",
            "swap participation",
        ),
        "cores": ("swap", "derivative", "derivatives", "participation", "transfer"),
        "hedge_purpose": compile_phrase(
            r"\b(?:to\s+(?:hedge|mitigate|manage|reduce|protect|limit|offset)|"
            r"hedging|credit\s+(?:risk|exposure|protection)|protection\s+(?:bought|sold)|"
            r"economic\s+hedge|risk\s+management|default\s+risk)\b",
        ),
        "class_fence": compile_phrase(
            r"\b(?:standby\s+letters?\s+of\s+credit|commercial\s+letters?\s+of\s+credit|"
            r"financial\s+guarantee\s+insurance|allowance\s+for\s+credit\s+losses|"
            r"insider\s+trading\s+policy|stock[\s-]+based\s+compensation|discontinued\s+operations|"
            r"non[\s-]+performance\s+risk|credit\s+valuation\s+adjustment|"
            r"guarantees\s+within\s+the\s+scope\s+of\s+fin\s+45|cftc|"
            r"certificates?\s+of\s+deposit|time\s+deposits|nonbank\s+financial\s+company|commitments?\s+to\s+extend\s+credit|letters?\s+of\s+credit|embedded\s+credit\s+derivatives?|credit\s+default\s+swap\s+(?:rates?|spreads?|curves?|quotes?|indices)|prices?\s+of\s+credit\s+default\s+swaps?|reported\s+in\s+basis\s+points|credit\s+default\s+swap\s+market|insured\s+portfolio|fsp\s+fas\s+133-1|lawsuit|litigation|plaintiffs?|cdib|"
            r"supplemental\s+retirement|deferred\s+compensation|"
            r"level\s+3\s+inputs|beginning\s+and\s+ending\s+balances)\b",
        ),
    },
}



def _wrap_active_with_local_fences(
    form: DerivedClassForm, extra_fences: tuple[str, ...]
) -> DerivedClassForm:
    root, fsets = build_fenced_root(
        form.chain.root, extra_fence_slots=extra_fences, fence_window=15
    )
    return DerivedClassForm(
        form_id=form.form_id,
        risk_class=form.risk_class,
        eras=form.eras,
        prose_type=form.prose_type,
        leaf=form.leaf,
        chain=ChainSpec(
            target_state=form.chain.target_state,
            slot_sets=dedup_slot_sets(list(form.chain.slot_sets) + list(fsets)),
            root=root,
        ),
    )


def build_rc_forms(rc: str) -> tuple[DerivedClassForm, ...]:
    cfg = RC_STRICT_CONFIGS[rc]
    anchor = str(cfg["default_anchor"])
    core = str(cfg["default_core"])
    spec = ClassSpec(
        rc, anchor, core, para_year_slot="para_yr_strict" if rc == "cr" else "para_yr"
    )
    fence_name = f"{rc}_class_fence"
    forms: list[DerivedClassForm] = []

    for f in build_standard_class_forms(spec):
        if f.chain.target_state == TargetState.ACTIVE_YE:
            forms.append(_wrap_active_with_local_fences(f, (fence_name,)))
        else:
            forms.append(f)

    leaf_sv = EFTSLeafIR(
        legs=(PhraseLeg(anchor), NearLeg(core, "hedge", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_sv)
    if rc == "fx":
        leaf_fx_out = EFTSLeafIR(
            legs=(PhraseLeg(anchor), NearLeg(core, "outstanding", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.FILING_YEAR_IN_DATE_POSITION),
        )
        validate_leaf(leaf_fx_out)
        base_fx_out = Union(
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("class_anchor"),
                    SlotRef("anchor_state"),
                    SlotRef("nonzero_cell"),
                ),
                (15, 10, 12),
            ),
            OrderedJoin(
                (
                    SlotRef("class_anchor"),
                    SlotRef("anchor_state"),
                    SlotRef("nonzero_cell"),
                    SlotRef("year_anchor"),
                ),
                (10, 12, 15),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_outstanding_year",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="year_anchored_position",
                leaf=leaf_fx_out,
                base_expr=base_fx_out,
                base_slots=[
                    word_slot("year_anchor"),
                    phrase_slot("class_anchor"),
                    word_slot("anchor_state"),
                    word_slot("nonzero_cell"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_fx_os = EFTSLeafIR(
            legs=(
                PhraseLeg("foreign currency option"),
                NearLeg("currency", "contracts", 6),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_os)
        base_fx_os = Union(
            Union(
                OrderedJoin(
                    (
                        SlotRef("fx_opt_swap_phrase"),
                        SlotRef("concrete_verb"),
                        SlotRef("year_anchor"),
                    ),
                    (15, 20),
                ),
                OrderedJoin(
                    (
                        SlotRef("year_anchor"),
                        SlotRef("fx_opt_swap_phrase"),
                        SlotRef("concrete_verb"),
                    ),
                    (20, 15),
                ),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("concrete_verb"),
                        SlotRef("fx_opt_swap_phrase"),
                        SlotRef("year_anchor"),
                    ),
                    (15, 20),
                ),
                OrderedJoin(
                    (
                        SlotRef("year_anchor"),
                        SlotRef("concrete_verb"),
                        SlotRef("fx_opt_swap_phrase"),
                    ),
                    (20, 15),
                ),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_opt_swap_yr_verb",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="opt_swap_yr_verb",
                leaf=leaf_fx_os,
                base_expr=base_fx_os,
                base_slots=[
                    phrase_slot("fx_opt_swap_phrase"),
                    word_slot("concrete_verb"),
                    word_slot("year_anchor"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_fx_pres = EFTSLeafIR(
            legs=(),
            or_series=(
                "foreign currency forward",
                "foreign exchange forward",
                "forward exchange contract",
                "foreign currency option",
                "foreign currency swap",
                "currency swap",
                "foreign currency derivative",
                "foreign exchange derivative",
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_pres)
        base_fx_pres = Union(
            OrderedJoin(
                (
                    SlotRef("use_pres"),
                    SlotRef("class_anchor"),
                    SlotRef("hedge_purpose"),
                ),
                (10, 15),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("hedge_purpose"),
                        SlotRef("use_pres"),
                        SlotRef("fx_cont"),
                    ),
                    (20, 12),
                ),
                OrderedJoin(
                    (
                        SlotRef("hedge_purpose"),
                        SlotRef("use_pres"),
                        SlotRef("class_anchor"),
                    ),
                    (20, 12),
                ),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_uses_utilizes_hedge",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="uses_utilizes_hedge",
                leaf=leaf_fx_pres,
                base_expr=base_fx_pres,
                base_slots=[
                    word_slot("use_pres"),
                    phrase_slot("class_anchor"),
                    phrase_slot("hedge_purpose"),
                    phrase_slot("fx_cont"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        base_fx_ent = Union(
            Union(
                OrderedJoin(
                    (
                        SlotRef("fx_enter_use"),
                        SlotRef("class_anchor"),
                        SlotRef("hedge_purpose"),
                    ),
                    (12, 18),
                ),
                OrderedJoin(
                    (
                        SlotRef("fx_enter_use"),
                        SlotRef("fx_cont"),
                        SlotRef("hedge_purpose"),
                    ),
                    (12, 18),
                ),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("hedge_purpose"),
                        SlotRef("fx_enter_use"),
                        SlotRef("class_anchor"),
                    ),
                    (18, 12),
                ),
                OrderedJoin(
                    (
                        SlotRef("hedge_purpose"),
                        SlotRef("fx_enter_use"),
                        SlotRef("fx_cont"),
                    ),
                    (18, 12),
                ),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_enters_into_hedge",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="enters_into_hedge",
                leaf=leaf_fx_pres,
                base_expr=base_fx_ent,
                base_slots=[
                    phrase_slot("fx_enter_use"),
                    phrase_slot("class_anchor"),
                    phrase_slot("fx_cont"),
                    phrase_slot("hedge_purpose"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_fx_trd = EFTSLeafIR(
            legs=(PhraseLeg("foreign currency"), NearLeg("trading", "currency", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_trd)
        base_fx_trd = Union(
            OrderedJoin(
                (
                    SlotRef("fx_trading_ctx"),
                    SlotRef("class_anchor"),
                    SlotRef("year_anchor"),
                ),
                (20, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("fx_trading_ctx"),
                    SlotRef("class_anchor"),
                ),
                (20, 20),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_trading_yr",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="trading_yr",
                leaf=leaf_fx_trd,
                base_expr=base_fx_trd,
                base_slots=[
                    phrase_slot("fx_trading_ctx"),
                    phrase_slot("class_anchor"),
                    word_slot("year_anchor"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_fx_ir = EFTSLeafIR(
            legs=(PhraseLeg("currency swaps"), NearLeg("rate", "currency", 6)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_ir)
        base_fx_ir = Union(
            OrderedJoin(
                (SlotRef("fx_ir_and_fx_phrase"), SlotRef("year_anchor")), (25,)
            ),
            OrderedJoin(
                (SlotRef("year_anchor"), SlotRef("fx_ir_and_fx_phrase")), (25,)
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_ir_and_fx_yr",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="ir_and_fx_yr",
                leaf=leaf_fx_ir,
                base_expr=base_fx_ir,
                base_slots=[
                    phrase_slot("fx_ir_and_fx_phrase"),
                    word_slot("year_anchor"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_fx_tp = EFTSLeafIR(
            legs=(PhraseLeg("foreign currency"), NearLeg("currency", "contracts", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_tp)
        base_fx_tp = Union(
            OrderedJoin(
                (
                    SlotRef("fx_strict_inst"),
                    SlotRef("fx_notional_strict"),
                    SlotRef("year_anchor"),
                ),
                (20, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("fx_strict_inst"),
                    SlotRef("fx_notional_strict"),
                ),
                (20, 20),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_tbl_prose_same_fy",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="tbl_prose_same_fy",
                leaf=leaf_fx_tp,
                base_expr=base_fx_tp,
                base_slots=[
                    phrase_slot("fx_strict_inst"),
                    phrase_slot("fx_notional_strict"),
                    word_slot("year_anchor"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
            )
        )

        leaf_fx_pm2 = EFTSLeafIR(
            legs=(
                PhraseLeg("foreign currency forward"),
                NearLeg("forward", "contracts", 8),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_pm2)
        base_fx_pm2 = Union(
            OrderedJoin(
                (SlotRef("fx_strict_inst"), SlotRef("fx_notional_strict")), (25,)
            ),
            OrderedJoin(
                (SlotRef("fx_notional_strict"), SlotRef("fx_strict_inst")), (25,)
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_notional_pm2_yr",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="notional_pm2_yr",
                leaf=leaf_fx_pm2,
                base_expr=base_fx_pm2,
                base_slots=[
                    phrase_slot("fx_strict_inst"),
                    phrase_slot("fx_notional_strict"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

    if rc == "cp":
        base_sv = Union(
            OrderedJoin(
                (
                    SlotRef("subject"),
                    SlotRef("verb"),
                    SlotRef("class_anchor"),
                    SlotRef("hedge_purpose"),
                ),
                (6, 15, 25),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("hedge_purpose"),
                        SlotRef("subject"),
                        SlotRef("verb"),
                        SlotRef("class_anchor"),
                    ),
                    (15, 6, 15),
                ),
                OrderedJoin(
                    (
                        SlotRef("subject"),
                        SlotRef("verb"),
                        SlotRef("hedge_purpose"),
                        SlotRef("class_anchor"),
                    ),
                    (6, 15, 20),
                ),
            ),
        )
    else:
        base_sv = Union(
            OrderedJoin(
                (
                    SlotRef("subject"),
                    SlotRef("verb"),
                    SlotRef("class_anchor"),
                    SlotRef("hedge_purpose"),
                ),
                (6, 15, 25),
            ),
            OrderedJoin(
                (
                    SlotRef("hedge_purpose"),
                    SlotRef("subject"),
                    SlotRef("verb"),
                    SlotRef("class_anchor"),
                ),
                (15, 6, 15),
            ),
        )
    forms.extend(
        build_custom_multi_state_forms(
            form_id=f"{rc}_subj_verb_hedge",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="subj_verb_hedge",
            leaf=leaf_sv,
            base_expr=base_sv,
            base_slots=[
                word_slot("subject"),
                word_slot("verb"),
                phrase_slot("class_anchor"),
                phrase_slot("hedge_purpose"),
            ],
            extra_fence_slots=(fence_name,),
        )
    )

    leaf_fy = EFTSLeafIR(
        legs=(PhraseLeg(anchor), NearLeg(core, "maturing", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_fy)
    base_fy = OrderedJoin((SlotRef("class_anchor"), SlotRef("fut_yr")), (25,))
    forms.extend(
        build_custom_multi_state_forms(
            form_id=f"{rc}_fut_yr_maturity",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="fut_yr_maturity",
            leaf=leaf_fy,
            base_expr=base_fy,
            base_slots=[phrase_slot("class_anchor"), word_slot("fut_yr")],
            extra_fence_slots=(fence_name,),
        )
    )

    leaf_pv = EFTSLeafIR(
        legs=(PhraseLeg(anchor), NearLeg(core, "used", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_pv)
    base_pv = NearJoin(
        OrderedJoin(
            (SlotRef("class_anchor"), SlotRef("verb"), SlotRef("hedge_purpose")),
            (12, 20),
        ),
        SlotRef("core_head"),
        0,
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id=f"{rc}_passive_verb_hedge",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="passive_verb_hedge",
            leaf=leaf_pv,
            base_expr=base_pv,
            base_slots=[
                phrase_slot("class_anchor"),
                word_slot("verb"),
                phrase_slot("hedge_purpose"),
                word_slot("core_head"),
            ],
            extra_fence_slots=(fence_name,),
        )
    )

    leaf_fv = EFTSLeafIR(
        legs=(PhraseLeg(anchor), NearLeg(core, "carrying", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_fv)
    base_fv = Union(
        Union(
            OrderedJoin(
                (
                    SlotRef("class_anchor"),
                    SlotRef("fair_value_pos"),
                    SlotRef("nonzero_cell"),
                ),
                (15, 15),
            ),
            OrderedJoin(
                (
                    SlotRef("fair_value_pos"),
                    SlotRef("class_anchor"),
                    SlotRef("year_anchor"),
                ),
                (12, 25),
            ),
        ),
        Union(
            OrderedJoin(
                (
                    SlotRef("class_anchor"),
                    SlotRef("year_anchor"),
                    SlotRef("fair_value_pos"),
                ),
                (15, 20),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("class_anchor"),
                        SlotRef("fair_value_pos"),
                        SlotRef("year_anchor"),
                    ),
                    (15, 20),
                ),
                Union(
                    OrderedJoin(
                        (
                            SlotRef("fair_value_pos"),
                            SlotRef("class_anchor"),
                            SlotRef("dollar_scale"),
                        ),
                        (10, 20),
                    ),
                    Union(
                        OrderedJoin(
                            (
                                SlotRef("year_anchor"),
                                SlotRef("fair_value_pos"),
                                SlotRef("class_anchor"),
                            ),
                            (12, 12),
                        ),
                        OrderedJoin(
                            (
                                SlotRef("fair_value_pos"),
                                SlotRef("year_anchor"),
                                SlotRef("class_anchor"),
                            ),
                            (15, 20),
                        ),
                    ),
                ),
            ),
        ),
    )
    fv_extra = (fence_name, "fx_fv_flow_fence") if rc == "fx" else (fence_name,)
    forms.extend(
        build_custom_multi_state_forms(
            form_id=f"{rc}_fair_value_position",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="fair_value_position",
            leaf=leaf_fv,
            base_expr=base_fv,
            base_slots=[
                phrase_slot("class_anchor"),
                phrase_slot("fair_value_pos"),
                word_slot("nonzero_cell"),
                word_slot("year_anchor"),
                word_slot("dollar_scale"),
            ],
            extra_fence_slots=fv_extra,
        )
    )

    if rc != "cr":
        leaf_cv = EFTSLeafIR(
            legs=(PhraseLeg(anchor), NearLeg(core, "entered", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cv)
        base_cv = Union(
            OrderedJoin(
                (
                    SlotRef("concrete_verb"),
                    SlotRef("class_anchor"),
                    SlotRef("hedge_purpose"),
                ),
                (15, 25),
            ),
            OrderedJoin(
                (
                    SlotRef("hedge_purpose"),
                    SlotRef("concrete_verb"),
                    SlotRef("class_anchor"),
                ),
                (15, 15),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id=f"{rc}_concrete_verb_hedge",
                risk_class=rc,
                eras=spec.default_eras,
                prose_type="concrete_verb_hedge",
                leaf=leaf_cv,
                base_expr=base_cv,
                base_slots=[
                    word_slot("concrete_verb"),
                    phrase_slot("class_anchor"),
                    phrase_slot("hedge_purpose"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

    leaf_des = EFTSLeafIR(
        legs=(PhraseLeg(anchor), NearLeg(core, "designated", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_des)
    fenced_des_anchor = Difference(
        SlotRef("class_anchor"),
        local_near_fence(SlotRef("class_anchor"), SlotRef("neg_op"), 8),
    )
    base_des = OrderedJoin(
        (fenced_des_anchor, SlotRef("designate_verb"), SlotRef("hedge_purpose")),
        (10, 12),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id=f"{rc}_designated_hedge",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="designated_hedge",
            leaf=leaf_des,
            base_expr=base_des,
            base_slots=[
                phrase_slot("class_anchor"),
                word_slot("designate_verb"),
                phrase_slot("hedge_purpose"),
                word_slot("neg_op"),
            ],
            extra_fence_slots=(fence_name,),
        )
    )

    if rc == "cr":
        leaf_trs = EFTSLeafIR(
            legs=(PhraseLeg("total return swap"), NearLeg("swap", "credit", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_trs)
        base_trs = Union(
            OrderedJoin(
                (SlotRef("verb"), SlotRef("ap_cr_trs"), SlotRef("cr_trs_ctx")), (15, 20)
            ),
            Union(
                OrderedJoin(
                    (SlotRef("verb"), SlotRef("cr_trs_ctx"), SlotRef("ap_cr_trs")),
                    (15, 20),
                ),
                Union(
                    OrderedJoin(
                        (SlotRef("ap_cr_trs"), SlotRef("verb"), SlotRef("cr_trs_ctx")),
                        (10, 20),
                    ),
                    OrderedJoin(
                        (SlotRef("ap_cr_trs"), SlotRef("cr_trs_ctx"), SlotRef("verb")),
                        (20, 15),
                    ),
                ),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_total_return_swap_ctx",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="cr_trs",
                leaf=leaf_trs,
                base_expr=base_trs,
                base_slots=[
                    phrase_slot("ap_cr_trs"),
                    phrase_slot("cr_trs_ctx"),
                    word_slot("verb"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )
        leaf_cr_yr = EFTSLeafIR(
            legs=(PhraseLeg("credit default swap"), NearLeg("credit", "swap", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_yr)
        base_cr_yr = Union(
            OrderedJoin(
                (SlotRef("year_anchor"), SlotRef("class_anchor"), SlotRef("core_head")),
                (20, 0),
            ),
            OrderedJoin(
                (
                    SlotRef("class_anchor"),
                    SlotRef("nonzero_cell"),
                    SlotRef("year_anchor"),
                ),
                (25, 15),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_year_anchor_position",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="year_anchor_position",
                leaf=leaf_cr_yr,
                base_expr=base_cr_yr,
                base_slots=[
                    word_slot("year_anchor"),
                    phrase_slot("class_anchor"),
                    word_slot("core_head"),
                    word_slot("nonzero_cell"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cr_cds = EFTSLeafIR(
            legs=(PhraseLeg("credit default swap"), NearLeg("credit", "swap", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_cds)
        base_cr_cds = Union(
            OrderedJoin(
                (
                    SlotRef("cr_cds_verb"),
                    SlotRef("cr_cds_phrase"),
                    SlotRef("year_anchor"),
                ),
                (12, 25),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("cr_cds_verb"),
                    SlotRef("cr_cds_phrase"),
                ),
                (20, 12),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_cds_concrete",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="cds_concrete",
                leaf=leaf_cr_cds,
                base_expr=base_cr_cds,
                base_slots=[
                    phrase_slot("cr_cds_verb"),
                    phrase_slot("cr_cds_phrase"),
                    word_slot("year_anchor"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        base_cr_cds_writes = OrderedJoin(
            (SlotRef("cr_cds_writes_verb"), SlotRef("cr_cds_phrase")), (3,)
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_cds_writes_active",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="cds_writes_active",
                leaf=leaf_cr_cds,
                base_expr=base_cr_cds_writes,
                base_slots=[
                    phrase_slot("cr_cds_writes_verb"),
                    phrase_slot("cr_cds_phrase"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cr_trs_ent = EFTSLeafIR(
            legs=(PhraseLeg("total return swap"), PhraseLeg("entered into")),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_trs_ent)
        base_cr_trs_ent = OrderedJoin(
            (
                SlotRef("ap_cr_trs"),
                SlotRef("year_anchor"),
                SlotRef("cr_cds_writes_verb"),
                SlotRef("cr_trs_abbr"),
            ),
            (8, 20, 8),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_trs_entered_active",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="trs_entered_active",
                leaf=leaf_cr_trs_ent,
                base_expr=base_cr_trs_ent,
                base_slots=[
                    phrase_slot("ap_cr_trs"),
                    word_slot("year_anchor"),
                    phrase_slot("cr_cds_writes_verb"),
                    word_slot("cr_trs_abbr"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cr_acct = EFTSLeafIR(
            legs=(PhraseLeg("credit derivatives"), NearLeg("credit", "derivatives", 6)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_acct)
        base_cr_acct = SlotRef("cr_acct_combo_phrase")
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_acct_or_combo",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="acct_or_combo",
                leaf=leaf_cr_acct,
                base_expr=base_cr_acct,
                base_slots=[phrase_slot("cr_acct_combo_phrase")],
                extra_fence_slots=(fence_name,),
            )
        )

        base_cr_crt = OrderedJoin(
            (SlotRef("cr_crt_phrase"), SlotRef("cr_cds_phrase")), (20,)
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_crt_cds",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="crt_cds",
                leaf=leaf_cr_cds,
                base_expr=base_cr_crt,
                base_slots=[phrase_slot("cr_crt_phrase"), phrase_slot("cr_cds_phrase")],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cr_rpa = EFTSLeafIR(
            legs=(
                PhraseLeg("risk participation agreements"),
                NearLeg("risk", "participation", 6),
                TokenLeg("derivatives"),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_rpa)
        base_cr_rpa = OrderedJoin(
            (SlotRef("cr_rpa_verb_word"), SlotRef("cr_rpa_phrase")), (6,)
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_rpa_verb",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="rpa_verb",
                leaf=leaf_cr_rpa,
                base_expr=base_cr_rpa,
                base_slots=[
                    word_slot("cr_rpa_verb_word"),
                    phrase_slot("cr_rpa_phrase"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cr_cds_att = EFTSLeafIR(
            legs=(PhraseLeg("credit default swap"), NearLeg("credit", "swap", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_cds_att)
        base_cr_cds_att = OrderedJoin((SlotRef("cr_cds_att_mod"), SlotRef("cr_cds_phrase")), (6,))
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_cds_attached",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="cds_attached",
                leaf=leaf_cr_cds_att,
                base_expr=base_cr_cds_att,
                base_slots=[
                    phrase_slot("cr_cds_att_mod"),
                    phrase_slot("cr_cds_phrase"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

    if rc == "cp":
        leaf_cp_vh = EFTSLeafIR(
            legs=(PhraseLeg("commodity swap"), NearLeg("futures", "electricity", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_vh)
        base_cp_vh = Difference(
            Union(
                OrderedJoin(
                    (
                        SlotRef("verb"),
                        SlotRef("strict_core"),
                        SlotRef("hedge_purpose"),
                        SlotRef("cp_commodity_term"),
                    ),
                    (12, 20, 20),
                ),
                OrderedJoin(
                    (
                        SlotRef("hedge_purpose"),
                        SlotRef("cp_commodity_term"),
                        SlotRef("verb"),
                        SlotRef("strict_core"),
                    ),
                    (12, 15, 12),
                ),
            ),
            local_near_fence(SlotRef("strict_core"), SlotRef("other_rc_fence"), 8),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_core_verb_commodity_hedge",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="core_verb_commodity_hedge",
                leaf=leaf_cp_vh,
                base_expr=base_cp_vh,
                base_slots=[
                    word_slot("verb"),
                    word_slot("strict_core"),
                    phrase_slot("hedge_purpose"),
                    phrase_slot("cp_commodity_term"),
                    phrase_slot("other_rc_fence"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cp_qty = EFTSLeafIR(
            legs=(PhraseLeg("commodity swap"), NearLeg("swap", "amounted", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_qty)
        base_cp_qty = OrderedJoin(
            (
                SlotRef("class_anchor"),
                SlotRef("year_anchor"),
                SlotRef("quantity_verb"),
                SlotRef("dollar_scale"),
            ),
            (15, 10, 10),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_quantity_position",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="quantity_position",
                leaf=leaf_cp_qty,
                base_expr=base_cp_qty,
                base_slots=[
                    phrase_slot("class_anchor"),
                    word_slot("year_anchor"),
                    phrase_slot("quantity_verb"),
                    word_slot("dollar_scale"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cp_yh = EFTSLeafIR(
            legs=(PhraseLeg("commodity swap"), NearLeg("swap", "commodity", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_yh)
        base_cp_yh = OrderedJoin(
            (
                SlotRef("strict_core"),
                SlotRef("year_anchor"),
                SlotRef("hedge_purpose"),
                SlotRef("cp_commodity_term"),
            ),
            (15, 15, 15),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_core_year_commodity_hedge",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="core_year_commodity_hedge",
                leaf=leaf_cp_yh,
                base_expr=base_cp_yh,
                base_slots=[
                    word_slot("strict_core"),
                    word_slot("year_anchor"),
                    phrase_slot("hedge_purpose"),
                    phrase_slot("cp_commodity_term"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cp_fut = EFTSLeafIR(
            legs=(PhraseLeg("commodity futures"), NearLeg("commodity", "hedge", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_fut)
        base_cp_fut = Union(
            OrderedJoin(
                (
                    SlotRef("cp_fut_opt_swap"),
                    SlotRef("cp_to_hedge"),
                    SlotRef("cp_price_risk"),
                ),
                (15, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("cp_price_risk"),
                    SlotRef("cp_fut_opt_swap"),
                    SlotRef("cp_to_hedge"),
                ),
                (20, 15),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_comm_fut_to_hedge",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="comm_fut_to_hedge",
                leaf=leaf_cp_fut,
                base_expr=base_cp_fut,
                base_slots=[
                    phrase_slot("cp_fut_opt_swap"),
                    phrase_slot("cp_to_hedge"),
                    phrase_slot("cp_price_risk"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

    leaf_ls = EFTSLeafIR(
        legs=(PhraseLeg(anchor), NearLeg(core, "positions", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_ls)
    base_ls = Union(
        OrderedJoin(
            (SlotRef("pos_dir"), SlotRef("pos_noun"), SlotRef("class_anchor")), (4, 10)
        ),
        OrderedJoin(
            (SlotRef("pos_dir"), SlotRef("class_anchor"), SlotRef("pos_noun")), (10, 4)
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id=f"{rc}_long_short_position",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="long_short_position",
            leaf=leaf_ls,
            base_expr=base_ls,
            base_slots=[
                word_slot("pos_dir"),
                word_slot("pos_noun"),
                phrase_slot("class_anchor"),
            ],
            extra_fence_slots=(fence_name,),
        )
    )

    if rc == "cp":
        leaf_nm = EFTSLeafIR(
            legs=(
                PhraseLeg("commodity contracts"),
                NearLeg("outstanding", "material", 8),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_nm)
        base_nm = Union(
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("cp_outst_word"),
                    SlotRef("class_anchor"),
                    SlotRef("cp_not_mat_phrase"),
                ),
                (20, 15, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("class_anchor"),
                    SlotRef("cp_outst_word"),
                    SlotRef("cp_not_mat_phrase"),
                ),
                (20, 15, 20),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_outstanding_not_material",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="outstanding_not_material",
                leaf=leaf_nm,
                base_expr=base_nm,
                base_slots=[
                    word_slot("year_anchor"),
                    word_slot("cp_outst_word"),
                    phrase_slot("class_anchor"),
                    phrase_slot("cp_not_mat_phrase"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cp_fos = EFTSLeafIR(
            legs=(PhraseLeg("commodity swap"), NearLeg("commodity", "contracts", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_fos)
        base_cp_fos = Union(
            OrderedJoin((SlotRef("year_anchor"), SlotRef("cp_fwd_opt_swap")), (25,)),
            OrderedJoin((SlotRef("cp_fwd_opt_swap"), SlotRef("year_anchor")), (25,)),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_comm_fwd_opt_swap",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="comm_fwd_opt_swap",
                leaf=leaf_cp_fos,
                base_expr=base_cp_fos,
                base_slots=[word_slot("year_anchor"), phrase_slot("cp_fwd_opt_swap")],
                extra_fence_slots=(fence_name,),
            )
        )

        leaf_cp_util = EFTSLeafIR(
            legs=(PhraseLeg("commodity swap"), NearLeg("commodity", "hedge", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_util)
        base_cp_util = OrderedJoin(
            (
                SlotRef("cp_use_pres"),
                SlotRef("cp_comm_phrase"),
                SlotRef("hedge_purpose"),
            ),
            (12, 18),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_util_purpose_pm2",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="util_purpose_pm2",
                leaf=leaf_cp_util,
                base_expr=base_cp_util,
                base_slots=[
                    word_slot("cp_use_pres"),
                    phrase_slot("cp_comm_phrase"),
                    phrase_slot("hedge_purpose"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
            )
        )

        leaf_cp_oi = EFTSLeafIR(
            legs=(
                PhraseLeg("commodity contracts"),
                NearLeg("commodity", "contracts", 8),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_oi)
        base_cp_oi = Union(
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("pm2_pos"),
                    SlotRef("cp_comm_cont_any"),
                    SlotRef("cp_not_mat_phrase"),
                ),
                (20, 15, 15),
            ),
            OrderedJoin(
                (
                    SlotRef("cp_comm_cont_any"),
                    SlotRef("pm2_pos"),
                    SlotRef("cp_not_mat_phrase"),
                    SlotRef("year_anchor"),
                ),
                (15, 15, 20),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_outst_immat",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="outst_immat",
                leaf=leaf_cp_oi,
                base_expr=base_cp_oi,
                base_slots=[
                    word_slot("year_anchor"),
                    phrase_slot("pm2_pos"),
                    phrase_slot("cp_comm_cont_any"),
                    phrase_slot("cp_not_mat_phrase"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
            )
        )

        base_cp_cpos = Union(
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("pm2_pos"),
                    SlotRef("cp_comm_cont_any"),
                    SlotRef("anchor_state"),
                ),
                (20, 15, 10),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("anchor_state"),
                    SlotRef("cp_comm_cont_any"),
                    SlotRef("pm2_pos"),
                ),
                (15, 10, 15),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_comm_cont_pos_yr",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="comm_cont_pos_yr",
                leaf=leaf_cp_oi,
                base_expr=base_cp_cpos,
                base_slots=[
                    word_slot("year_anchor"),
                    phrase_slot("pm2_pos"),
                    phrase_slot("cp_comm_cont_any"),
                    word_slot("anchor_state"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
            )
        )

    if rc == "fx":
        leaf_fx_pm2_pos = EFTSLeafIR(
            legs=(
                PhraseLeg("foreign currency forward"),
                NearLeg("contracts", "fair", 8),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_pm2_pos)
        base_fx_pm2_pos = Union(
            OrderedJoin((SlotRef("class_anchor"), SlotRef("pm2_pos")), (20,)),
            OrderedJoin((SlotRef("pm2_pos"), SlotRef("class_anchor")), (20,)),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_pm2_pos_noscale",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="pm2_pos_noscale",
                leaf=leaf_fx_pm2_pos,
                base_expr=base_fx_pm2_pos,
                base_slots=[
                    phrase_slot("class_anchor"),
                    phrase_slot("pm2_pos"),
                ],
                extra_fence_slots=(fence_name, "fx_fv_flow_fence"),
            )
        )

        leaf_fx_so = EFTSLeafIR(
            legs=(PhraseLeg("foreign currency"), NearLeg("forward", "outstanding", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_so)
        base_fx_so = Union(
            OrderedJoin(
                (
                    SlotRef("class_anchor"),
                    SlotRef("dollar_scale"),
                    SlotRef("anchor_state"),
                ),
                (15, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("anchor_state"),
                    SlotRef("class_anchor"),
                    SlotRef("dollar_scale"),
                ),
                (15, 15),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_scale_outst_pm2",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="scale_outst_pm2",
                leaf=leaf_fx_so,
                base_expr=base_fx_so,
                base_slots=[
                    phrase_slot("class_anchor"),
                    word_slot("dollar_scale"),
                    word_slot("anchor_state"),
                ],
                extra_fence_slots=(fence_name, "fx_fv_flow_fence"),
            )
        )

    if rc == "cp":
        leaf_cp_pm2_pos = EFTSLeafIR(
            legs=(PhraseLeg("commodity swap"), NearLeg("contracts", "fair", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_pm2_pos)
        base_cp_pm2_pos = Union(
            OrderedJoin((SlotRef("class_anchor"), SlotRef("pm2_pos")), (20,)),
            OrderedJoin((SlotRef("pm2_pos"), SlotRef("class_anchor")), (20,)),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_pm2_pos_noscale",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="pm2_pos_noscale",
                leaf=leaf_cp_pm2_pos,
                base_expr=base_cp_pm2_pos,
                base_slots=[
                    phrase_slot("class_anchor"),
                    phrase_slot("pm2_pos"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
            )
        )

    if rc == "fx":
        leaf_fx_cp2 = EFTSLeafIR(
            legs=(
                PhraseLeg("foreign exchange contracts"),
                NearLeg("contracts", "fair", 8),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_cp2)
        base_fx_cp2 = Union(
            OrderedJoin((SlotRef("fx_cont"), SlotRef("pm2_pos")), (20,)),
            OrderedJoin((SlotRef("pm2_pos"), SlotRef("fx_cont")), (20,)),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_cont_pm2_pos",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="cont_pm2_pos",
                leaf=leaf_fx_cp2,
                base_expr=base_fx_cp2,
                base_slots=[
                    phrase_slot("fx_cont"),
                    phrase_slot("pm2_pos"),
                ],
                extra_fence_slots=(fence_name, "fx_fv_flow_fence"),
            )
        )

        leaf_fx_cso = EFTSLeafIR(
            legs=(
                PhraseLeg("foreign exchange contracts"),
                NearLeg("contracts", "outstanding", 8),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_cso)
        base_fx_cso = Union(
            OrderedJoin(
                (
                    SlotRef("fx_cont"),
                    SlotRef("dollar_scale"),
                    SlotRef("anchor_state"),
                ),
                (15, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("anchor_state"),
                    SlotRef("fx_cont"),
                    SlotRef("dollar_scale"),
                ),
                (15, 15),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_cont_scale_outst",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="cont_scale_outst",
                leaf=leaf_fx_cso,
                base_expr=base_fx_cso,
                base_slots=[
                    phrase_slot("fx_cont"),
                    word_slot("dollar_scale"),
                    word_slot("anchor_state"),
                ],
                extra_fence_slots=(fence_name, "fx_fv_flow_fence"),
            )
        )

        leaf_fx_chy = EFTSLeafIR(
            legs=(
                PhraseLeg("foreign exchange contracts"),
                NearLeg("contracts", "hedge", 8),
            ),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_chy)
        base_fx_chy = Union(
            OrderedJoin(
                (
                    SlotRef("concrete_verb"),
                    SlotRef("fx_cont"),
                    SlotRef("hedge_purpose"),
                    SlotRef("year_anchor"),
                ),
                (15, 20, 25),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("concrete_verb"),
                    SlotRef("fx_cont"),
                    SlotRef("hedge_purpose"),
                ),
                (25, 15, 20),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="fx_cont_hedge_yr",
                risk_class="fx",
                eras=spec.default_eras,
                prose_type="cont_hedge_yr",
                leaf=leaf_fx_chy,
                base_expr=base_fx_chy,
                base_slots=[
                    word_slot("concrete_verb"),
                    phrase_slot("fx_cont"),
                    phrase_slot("hedge_purpose"),
                    word_slot("year_anchor"),
                ],
                extra_fence_slots=(fence_name,),
            )
        )

    if rc == "cp":
        leaf_cp_cc = EFTSLeafIR(
            legs=(PhraseLeg("commodity swap"), NearLeg("contracts", "derivative", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_cc)
        base_cp_cc = Union(
            OrderedJoin(
                (
                    SlotRef("cp_comm_cont"),
                    SlotRef("cp_deriv_ctx"),
                    SlotRef("year_anchor"),
                ),
                (20, 25),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("cp_comm_cont"),
                    SlotRef("cp_deriv_ctx"),
                ),
                (25, 20),
            ),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cp_comm_cont_yr",
                risk_class="cp",
                eras=spec.default_eras,
                prose_type="comm_cont_yr",
                leaf=leaf_cp_cc,
                base_expr=base_cp_cc,
                base_slots=[
                    phrase_slot("cp_comm_cont"),
                    word_slot("cp_deriv_ctx"),
                    word_slot("year_anchor"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
            )
        )

    if rc == "cr":
        leaf_cr_pm2 = EFTSLeafIR(
            legs=(PhraseLeg("credit default swap"), NearLeg("credit", "swap", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_pm2)
        base_cr_pm2 = OrderedJoin(
            (
                SlotRef("cr_cds_verb"),
                SlotRef("cr_cds_phrase"),
                SlotRef("hedge_purpose"),
            ),
            (12, 20),
        )
        forms.extend(
            build_custom_multi_state_forms(
                form_id="cr_cds_pm2",
                risk_class="cr",
                eras=spec.default_eras,
                prose_type="cds_pm2",
                leaf=leaf_cr_pm2,
                base_expr=base_cr_pm2,
                base_slots=[
                    phrase_slot("cr_cds_verb"),
                    phrase_slot("cr_cds_phrase"),
                    phrase_slot("hedge_purpose"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
            )
        )

    return tuple(forms)


FORMS_BY_RC: dict[str, tuple[DerivedClassForm, ...]] = {
    rc: build_rc_forms(rc) for rc in ("fx", "cp", "cr")
}

RC_REGEX: dict[str, dict[str, object]] = {}
for _rc, _cfg in RC_STRICT_CONFIGS.items():
    _aps = _cfg["aps"]  # type: ignore[index]
    _cores = _cfg["cores"]  # type: ignore[index]
    RC_REGEX[_rc] = {
        "ap": compile_phrase(
            r"\b(?:"
            + "|".join(r"[\s-]+".join(w for w in ap.split()) + r"s?" for ap in _aps)
            + r")\b",  # type: ignore[union-attr]
        ),
        "core": compile_phrase(
            r"\b(?:"
            + "|".join(
                f"{c}s?" if c not in ("futures", "derivatives") else c for c in _cores
            )
            + r")\b",  # type: ignore[union-attr]
        ),
        "hedge_purpose": _cfg["hedge_purpose"],  # type: ignore[dict-item]
        "class_fence": _cfg["class_fence"],  # type: ignore[dict-item]
    }

RE_OTHER_RC_FENCE = compile_phrase(
    r"\b(?:interest[\s-]+rates?|foreign\s+(?:currency|exchange)|currency\s+(?:swap|forward|exchange)|forward\s+exchange|exchange\s+rate)\b"
)
RE_POS_DIR = compile_phrase(r"\b(?:long|short)\b")
