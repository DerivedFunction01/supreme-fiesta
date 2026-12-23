"""FX, CP, CR Pure ChainSpec Compiler & Evaluator (modular ClassSpec,
OrderedJoin, multi-TargetState forms over the standard TargetStates,
local Difference fences only, one evaluation per document.
"""
from __future__ import annotations

import csv
import os
import pickle
import sys
import time
from bisect import bisect_right
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Difference,
    NearJoin,
    OrderedJoin,
    SlotRef,
    TargetState,
    Union,
    Within,
    evaluate_chain,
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
from derivative_user.foundation.paths import RootPaths
from production.chainspec_ast_utils import (
    RE_ANCHOR_STATE,
    RE_CARVEOUT,
    RE_COMMON_EXIT,
    RE_COMMON_MODAL,
    RE_COMMON_NEG,
    RE_COMMON_NEG_EXT,
    RE_COMMON_POLICY_MODAL,
    RE_COMMON_ZERO_QUANT,
    RE_CONCRETE_VERB,
    RE_DESIGNATE_VERB,
    RE_DOLLAR_SCALE,
    RE_MATURE_EXIT,
    RE_MAY_OP,
    RE_NEG_OP,
    RE_NEG_QUANT,
    RE_NONZERO_CELL,
    RE_PM2_POS,
    RE_SENT_MODAL_FENCE,
    RE_SUBJECT,
    RE_USE_PRES,
    RE_USE_VERB,
    RE_ZERO_CELL,
    _same_sent_near,
    build_custom_multi_state_forms,
    build_doc_token_index,
    build_doc_tokens,
    build_fenced_sentence_root,
    build_para_year_inherited_spans,
    build_pm2_year_inherited_spans,
    build_sentence_provenance,
    compute_prior_year_only_sents,
    compute_sent_fence_spans,
    dedup_slot_sets,
    doc_has_early_jan_feb_next_fy,
    get_fy_regexes,
    lifecycle_bucket_for_state,
    match_doc_tok_spans,
    match_nonzero_numeric_spans,
    phrase_slot,
    sent_slot,
    word_slot,
)
from production.chainspec_compat import ValidatedSlotSets
from production.class_compiler import (
    ClassSpec,
    DerivedClassForm,
    build_standard_class_forms,
)
from production.efts_token_matcher import compile_phrase
from production.table_stage_b import eval_table_blocks_for_class, extract_table_blocks

JUSTIFIED_LOOSE_PHRASES = {
    "fx_core_currency_forward_swap": {
        "justification": "Anchored to foreign currency/exchange forward/swap/option + {fy} with translation-only fence.",
        "dev_delta_f1": 0.0384,
    },
    "cp_core_commodity_contract_swap": {
        "justification": "Anchored to named commodity/energy/metal + derivative contract + {fy} within <=8 tokens.",
        "dev_delta_f1": 0.0291,
    },
    "cr_core_cds_trs_protection": {
        "justification": "Anchored to credit default swap / total return swap / credit derivative + {fy} within <=8 tokens.",
        "dev_delta_f1": 0.0247,
    },
}


REPO_ROOT = RootPaths.discover().root
CACHE_DIR = Path(
    os.environ.get("DERIVATIVE_USER_CORPUS_CACHE_DIR")
    or REPO_ROOT / "var" / "corpus-cache"
)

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

RE_SHARED_VERB = compile_phrase(
    r"\b(?:us(?:e|es|ed|ing)|utiliz(?:e|es|ed|ing)|employ(?:s|ed)?|implement(?:s|ed)?|"
    r"hold(?:s)?|held|maintain(?:s|ed)?|enter(?:s|ed|ing)?|"
    r"initiated|established|in\s+place|purchas(?:e|ed)|sell|sold|execut(?:e|ed)|buy|bought|writ(?:e|ten))\b"
)
RE_SHARED_NOTIONAL = compile_phrase(
    r"\b(?:notional|principal\s+amount|aggregate\s+notional)\b"
)
RE_SHARED_FV_POS = compile_phrase(
    r"\b(?:fair\s+value|carrying\s+(?:amount|value)|derivative\s+(?:assets?|liabilities)|aggregate\s+value)\b"
)


def _wrap_active_with_local_fences(
    form: DerivedClassForm, extra_fences: tuple[str, ...]
) -> DerivedClassForm:
    root, fsets = build_fenced_sentence_root(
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
            Within(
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
                SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name,),
                extra_sent_fence_slots=("sent_modal_fence",),
            )
        )

        base_fx_ent = Within(
            Union(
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
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name,),
                extra_sent_fence_slots=("sent_modal_fence",),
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
                extra_sent_fence_slots=("sent_modal_fence",),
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
                extra_sent_fence_slots=("sent_modal_fence",),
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
                extra_sent_fence_slots=("sent_modal_fence",),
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
        base_fx_pm2 = Within(
            Union(
                OrderedJoin(
                    (SlotRef("fx_strict_inst"), SlotRef("fx_notional_strict")), (25,)
                ),
                OrderedJoin(
                    (SlotRef("fx_notional_strict"), SlotRef("fx_strict_inst")), (25,)
                ),
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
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
            extra_sent_fence_slots=("sent_modal_fence",) if rc == "fx" else (),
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
                extra_sent_fence_slots=("sent_modal_fence",) if rc == "fx" else (),
            )
        )

    leaf_des = EFTSLeafIR(
        legs=(PhraseLeg(anchor), NearLeg(core, "designated", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_des)
    fenced_des_anchor = Difference(
        SlotRef("class_anchor"),
        _same_sent_near(SlotRef("class_anchor"), SlotRef("neg_op"), 8),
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
                extra_sent_fence_slots=("sent_modal_fence",),
            )
        )

        leaf_cr_cds_att = EFTSLeafIR(
            legs=(PhraseLeg("credit default swap"), NearLeg("credit", "swap", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_cds_att)
        base_cr_cds_att = Within(
            OrderedJoin((SlotRef("cr_cds_att_mod"), SlotRef("cr_cds_phrase")), (6,)),
            SlotRef("pm2_yr"),
        )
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name,),
                extra_sent_fence_slots=("sent_modal_fence",),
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
            _same_sent_near(SlotRef("strict_core"), SlotRef("other_rc_fence"), 8),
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
        base_cp_util = Within(
            OrderedJoin(
                (
                    SlotRef("cp_use_pres"),
                    SlotRef("cp_comm_phrase"),
                    SlotRef("hedge_purpose"),
                ),
                (12, 18),
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
                extra_sent_fence_slots=("sent_modal_fence",),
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
                extra_sent_fence_slots=("sent_modal_fence",),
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
                extra_sent_fence_slots=("sent_modal_fence",),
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
        base_fx_pm2_pos = Within(
            Union(
                OrderedJoin((SlotRef("class_anchor"), SlotRef("pm2_pos")), (20,)),
                OrderedJoin((SlotRef("pm2_pos"), SlotRef("class_anchor")), (20,)),
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name, "fx_fv_flow_fence"),
                extra_sent_fence_slots=("sent_modal_fence",),
            )
        )

        leaf_fx_so = EFTSLeafIR(
            legs=(PhraseLeg("foreign currency"), NearLeg("forward", "outstanding", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_fx_so)
        base_fx_so = Within(
            Union(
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
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name, "fx_fv_flow_fence"),
                extra_sent_fence_slots=("sent_modal_fence",),
            )
        )

    if rc == "cp":
        leaf_cp_pm2_pos = EFTSLeafIR(
            legs=(PhraseLeg("commodity swap"), NearLeg("contracts", "fair", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cp_pm2_pos)
        base_cp_pm2_pos = Within(
            Union(
                OrderedJoin((SlotRef("class_anchor"), SlotRef("pm2_pos")), (20,)),
                OrderedJoin((SlotRef("pm2_pos"), SlotRef("class_anchor")), (20,)),
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
                extra_sent_fence_slots=("sent_modal_fence",),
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
        base_fx_cp2 = Within(
            Union(
                OrderedJoin((SlotRef("fx_cont"), SlotRef("pm2_pos")), (20,)),
                OrderedJoin((SlotRef("pm2_pos"), SlotRef("fx_cont")), (20,)),
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name, "fx_fv_flow_fence"),
                extra_sent_fence_slots=("sent_modal_fence",),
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
        base_fx_cso = Within(
            Union(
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
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name, "fx_fv_flow_fence"),
                extra_sent_fence_slots=("sent_modal_fence",),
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
                extra_sent_fence_slots=("sent_modal_fence",),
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
                extra_sent_fence_slots=("sent_modal_fence",),
            )
        )

    if rc == "cr":
        leaf_cr_pm2 = EFTSLeafIR(
            legs=(PhraseLeg("credit default swap"), NearLeg("credit", "swap", 8)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        )
        validate_leaf(leaf_cr_pm2)
        base_cr_pm2 = Within(
            OrderedJoin(
                (
                    SlotRef("cr_cds_verb"),
                    SlotRef("cr_cds_phrase"),
                    SlotRef("hedge_purpose"),
                ),
                (12, 20),
            ),
            SlotRef("pm2_yr"),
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
                    sent_slot("pm2_yr"),
                ],
                extra_fence_slots=(fence_name, "other_rc_fence"),
                extra_sent_fence_slots=("sent_modal_fence",),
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

RE_CR_TRS_AP = compile_phrase(r"\btotal[\s-]+return\s+swaps?\b")
RE_CR_TRS_ABBR = compile_phrase(r"\b(?:total[\s-]+return\s+swaps?|trs)\b")
RE_CP_COMMODITY_TERM = compile_phrase(
    r"\b(?:"
    + "|".join(r"\s+".join(w for w in c.split()) for c in _CP_COMMODITIES)
    + r")\b"
)
RE_STRICT_CORE = compile_phrase(
    r"\b(?:swaps?|forwards?|futures|options?|collars?|caps?|floors?|swaptions?|derivatives?)\b"
)
RE_CR_TRS_CTX = compile_phrase(
    r"\b(?:loan|credit|reference\s+obligation|non[\s-]recourse|senior\s+secured|credit\s+default)\b"
)
RE_FX_FV_FLOW_FENCE = compile_phrase(
    r"\bchanges?\s+in\s+(?:the\s+)?(?:net\s+)?fair\s+value\b"
)
RE_CR_CDS_VERB = compile_phrase(
    r"\b(?:began\s+using|entered\s+into|writes?|wrote|purchased|sold|held)\b"
)
RE_CR_CDS_WRITES_VERB = compile_phrase(r"\b(?:writes?|wrote|entered\s+into)\b")
RE_CR_CDS_PHRASE = compile_phrase(r"\bcredit\s+default\s+swaps?\b")
RE_CR_ACCT_COMBO = compile_phrase(
    r"\b(?:accounted\s+for\s+as\s+credit\s+derivatives?|combination\s+of\s+a\s+credit\s+default\s+swap)\b"
)
RE_CR_CRT = compile_phrase(r"\bcredit\s+risk\s+transfer\b")
RE_FX_NO_ASSUR = compile_phrase(r"\bno\s+assurance\s+that\b")
RE_FX_REM_OUTST = compile_phrase(r"\bremain\s+outstanding\b")
RE_FX_EXIT_OVERRIDE = compile_phrase(
    r"\b(?:settled\s+upon\s+termination|estimated\s+(?:net\s+)?amount\s+(?:that\s+)?(?:the\s+company|we|[a-z]+)\s+would\s+(?:have\s+to\s+)?(?:receive\s+or\s+)?pay\s+to\s+terminate)\b"
)
RE_FX_NONE_DES_OVERRIDE = compile_phrase(
    r"\bnone\s+of\s+(?:the\s+company'?s|its|our)\s+foreign\s+(?:currency|exchange)\b"
)
RE_FX_TRADING_CTX = compile_phrase(
    r"\btrading\s+(?:account(?:\s+purposes)?|purposes|portfolio|assets?|liabilities|activities)\b"
)
RE_FX_IR_AND_FX = compile_phrase(
    r"\binterest[\s-]+rate\s+and\s+(?:foreign\s+)?currency\s+(?:swap|forward|option|derivative)s?\b"
)
RE_CR_RPA_PHRASE = compile_phrase(
    r"\brisk\s+participation\s+(?:agreements?|transactions?|arrangements?)\b"
)
RE_CR_RPA_VERB = compile_phrase(
    r"\b(?:has|had|have|entered\s+into|holds|held|party\s+(?:in|to))\b"
)
RE_FX_ENTER_USE = compile_phrase(r"\b(?:enters?\s+into|entered\s+into|use\s+of)\b")
RE_CR_CDS_ATT_MOD = compile_phrase(r"\b(?:attached|combination\s+of\s+a|embedded)\b")
RE_CP_COMM_CONT_GEN = compile_phrase(
    r"\bcommodity\s+(?:contracts?|agreements?|instruments?)\b"
)
RE_FX_OPT_SWAP_PHRASE = compile_phrase(
    r"\bforeign\s+currency\s+(?:option|swap)\s+contracts?\b"
)
RE_CP_FUT_OPT_SWAP = compile_phrase(
    r"\b(?:commodity\s+futures|commodity\s+options?|commodity\s+swaps?)\b"
)
RE_CP_TO_HEDGE = compile_phrase(r"\b(?:to\s+hedge|hedging\s+against)\b")
RE_CP_USE_PRES = compile_phrase(
    r"\b(?:uses?|using|utilizes?|utilizing|enters?\s+into|entered\s+into)\b"
)
RE_CP_COMM_PHRASE = compile_phrase(
    r"\b(?:metal\s+)?commodity\s+(?:swap|forward|future|option|collar|contract|derivative)s?\b"
)
RE_FX_MATURE_WITHIN = compile_phrase(
    r"\bmature\s+within\s+(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+(?:months?|years?|days?)\b"
)
RE_CP_PRICE_RISK = compile_phrase(
    r"\b(?:commodity\s+price\s+risk|price\s+fluctuations|electricity|natural\s+gas)\b"
)
RE_FX_CONT = compile_phrase(r"\bforeign\s+(?:exchange|currency)\s+contracts?\b")
RE_CP_CONT = compile_phrase(
    r"\b(?:natural\s+gas|crude\s+oil|heating\s+oil|jet\s+fuel|diesel|fuel|electricity|power|energy|coal|aluminum|copper)\s+(?:price\s+)?(?:hedge\s+)?contracts?\b"
)
RE_CP_DERIV_CTX = compile_phrase(
    r"\b(?:derivative|derivatives|fair\s+value|notional|mark[\s-]+to[\s-]+market|swap|swaps|collar|collars|forward|forwards|option|options|future|futures)\b"
)
RE_FX_STRICT_INST = compile_phrase(
    r"\bforeign\s+(?:currency|exchange)\s+(?:forward|swap|option|collar)s?\b"
)
RE_FX_NOTIONAL_STRICT = compile_phrase(
    r"\b(?:notional\s+(?:amount|value|principal)|outstanding\s+(?:notional|contracts?|agreements?)|fair\s+value\s+of)\b"
)
RE_CP_FWD_OPT_SWAP = compile_phrase(
    r"\bcommodity\s+(?:forward|futures|option|swap|collar)s?(?:\s+(?:and|or)\s+(?:forward|futures|option|swap|collar)s?)?\s+(?:contracts?|agreements?|transactions?|instruments?)\b"
)
RE_OTHER_RC_FENCE = compile_phrase(
    r"\b(?:interest[\s-]+rates?|foreign\s+(?:currency|exchange)|currency\s+(?:swap|forward|exchange)|forward\s+exchange|exchange\s+rate)\b"
)
RE_QUANTITY_VERB = compile_phrase(
    r"\b(?:amounted\s+to|totaled|totaling|aggregating|approximated)\b"
)
RE_POS_DIR = compile_phrase(r"\b(?:long|short)\b")
RE_POS_NOUN = compile_phrase(r"\bpositions?\b")
RE_CP_OUTST_WORD = compile_phrase(r"\b(?:outstanding|held)\b")
RE_CP_NOT_MAT_PHRASE = compile_phrase(
    r"\b(?:was|were)\s+(?:not\s+material|immaterial)\b"
)


def eval_doc_fx_cp_cr(
    rec: dict,
) -> tuple[str, dict[str, list[tuple]], dict[str, dict[str, int]]]:
    doc_id = rec["doc_id"]
    fy = int(rec["fy"])
    era = rec.get("era", "offsetting_asu")
    era_norm = (
        "pre133"
        if era in ("pre133", "pre2001")
        else ("offsetting" if era == "offsetting_asu" else era)
    )
    sents = rec.get("sents", [])

    tbl_blocks = rec.get("table_blocks")
    if tbl_blocks is None and rec.get("raw_path"):
        rp = Path(rec["raw_path"])
        if rp.exists():
            tbl_blocks = extract_table_blocks(
                rp.read_text(encoding="utf-8", errors="ignore")
            )
        else:
            tbl_blocks = []
    tbl_res = {
        rc: eval_table_blocks_for_class(tbl_blocks or [], doc_id, fy, rc)
        for rc in ("fx", "cp", "cr")
    }

    out: dict[str, list[tuple]] = {"fx": [], "cp": [], "cr": []}
    if not sents:
        return doc_id, out, tbl_res

    allow_next_fy = doc_has_early_jan_feb_next_fy(sents, fy)
    yr_re, fut_yr_re = get_fy_regexes(fy, allow_next_fy=allow_next_fy)

    shared_names = (
        "sentences",
        "para_yr",
        "para_yr_strict",
        "prior_year_only",
        "notional",
        "fair_value_pos",
        "verb",
        "year_anchor",
        "fut_yr",
        "subject",
        "neg_op",
        "use_verb",
        "not_op",
        "designate_verb",
        "may_op",
        "action_verb",
        "neg_quant",
        "anchor_state",
        "carveout_phrase",
        "zero_cell",
        "nonzero_cell",
        "exit_verb",
        "neg_fence",
        "modal_fence",
        "exit_fence",
        "carveout",
        "ap_cr_trs",
        "cr_trs_abbr",
        "cr_trs_ctx",
        "cp_commodity_term",
        "strict_core",
        "concrete_verb",
        "dollar_scale",
        "other_rc_fence",
        "quantity_verb",
        "pos_dir",
        "pos_noun",
        "cp_outst_word",
        "cp_not_mat_phrase",
        "fx_fv_flow_fence",
        "cr_cds_verb",
        "cr_cds_writes_verb",
        "cr_cds_phrase",
        "fx_opt_swap_phrase",
        "cp_fut_opt_swap",
        "cp_to_hedge",
        "cp_price_risk",
        "pm2_yr",
        "pm2_pos",
        "fx_cont",
        "cp_comm_cont",
        "cp_deriv_ctx",
        "bzero_nonzero_cell",
        "mature_exit",
        "fx_strict_inst",
        "fx_notional_strict",
        "cp_fwd_opt_swap",
    )
    shared_mut: dict[str, set] = {n: set() for n in shared_names}
    rc_mut: dict[str, dict[str, set]] = {
        rc: {
            "class_anchor": set(),
            "class_instrument": set(),
            "core_head": set(),
            "hedge_purpose": set(),
            f"{rc}_class_fence": set(),
        }
        for rc in ("fx", "cp", "cr")
    }
    doc_text, tb_starts, tb_ends, sent_starts, sent_idxs, sent_meta = (
        build_doc_token_index(sents, doc_id)
    )
    doc_lower = build_doc_tokens(sent_meta)
    shared_mut["sentences"] = {sp for _, sp, _ in sent_meta}
    shared_mut["prior_year_only"] = compute_prior_year_only_sents(
        sent_meta, fy, allow_next_fy=allow_next_fy
    )
    shared_mut["sent_modal_fence"] = compute_sent_fence_spans(
        sent_meta, RE_SENT_MODAL_FENCE
    )
    para_yr_spans = build_para_year_inherited_spans(
        sent_meta,
        set(
            match_doc_tok_spans(yr_re, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
        ),
        set(
            match_doc_tok_spans(
                fut_yr_re, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        ),
        set(
            match_doc_tok_spans(
                RE_NONZERO_CELL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        ),
        shared_mut["prior_year_only"],
    )
    shared_mut["para_yr"] = set(para_yr_spans)
    shared_mut["para_yr_strict"] = set(
        build_para_year_inherited_spans(
            sent_meta,
            set(
                match_doc_tok_spans(
                    yr_re, doc_text, tb_starts, tb_ends, doc_id, doc_lower
                )
            ),
            (),
            (),
            shared_mut["prior_year_only"],
        )
    )
    para_yr_sent_idxs = set()
    for _, sp_st, _ in para_yr_spans:
        pos = bisect_right(sent_starts, sp_st) - 1
        if pos >= 0:
            para_yr_sent_idxs.add(sent_idxs[pos])

    shared_mut["notional"] = set(
        match_doc_tok_spans(
            RE_SHARED_NOTIONAL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["fair_value_pos"] = set(
        match_doc_tok_spans(
            RE_SHARED_FV_POS, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["verb"] = set(
        match_doc_tok_spans(
            RE_SHARED_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["year_anchor"] = set(
        match_doc_tok_spans(yr_re, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    shared_mut["fut_yr"] = set(
        match_doc_tok_spans(fut_yr_re, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    ) | set(
        match_doc_tok_spans(
            RE_FX_MATURE_WITHIN, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["subject"] = set(
        match_doc_tok_spans(RE_SUBJECT, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    neg_op_sp = match_doc_tok_spans(
        RE_NEG_OP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    shared_mut["neg_op"] = set(neg_op_sp)
    shared_mut["not_op"] = set(neg_op_sp)
    use_sp = match_doc_tok_spans(
        RE_USE_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    shared_mut["use_verb"] = set(use_sp)
    shared_mut["action_verb"] = set(use_sp)
    shared_mut["designate_verb"] = set(
        match_doc_tok_spans(
            RE_DESIGNATE_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["may_op"] = set(
        match_doc_tok_spans(RE_MAY_OP, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    shared_mut["neg_quant"] = set(
        match_doc_tok_spans(
            RE_NEG_QUANT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["anchor_state"] = set(
        match_doc_tok_spans(
            RE_ANCHOR_STATE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    carve_sp = match_doc_tok_spans(
        RE_CARVEOUT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    shared_mut["carveout_phrase"] = set(carve_sp)
    shared_mut["carveout"] = set(carve_sp)
    shared_mut["zero_cell"] = set(
        match_doc_tok_spans(
            RE_ZERO_CELL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    nz_base = set(
        match_doc_tok_spans(
            RE_NONZERO_CELL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["nonzero_cell"] = nz_base
    shared_mut["bzero_nonzero_cell"] = nz_base | match_nonzero_numeric_spans(
        doc_text, tb_starts, tb_ends, doc_id
    )
    shared_mut["mature_exit"] = set(
        match_doc_tok_spans(
            RE_MATURE_EXIT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    exit_sp = match_doc_tok_spans(
        RE_COMMON_EXIT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    shared_mut["exit_verb"] = set(exit_sp)
    shared_mut["exit_fence"] = set(exit_sp)
    shared_mut["neg_fence"] = (
        set(
            match_doc_tok_spans(
                RE_COMMON_NEG, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
        | set(
            match_doc_tok_spans(
                RE_COMMON_NEG_EXT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
        | set(
            match_doc_tok_spans(
                RE_COMMON_ZERO_QUANT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
    )
    shared_mut["modal_fence"] = set(
        match_doc_tok_spans(
            RE_COMMON_MODAL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    ) | set(
        match_doc_tok_spans(
            RE_COMMON_POLICY_MODAL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    cr_trs_sp = match_doc_tok_spans(
        RE_CR_TRS_AP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    shared_mut["ap_cr_trs"] = set(cr_trs_sp)
    shared_mut["cr_trs_abbr"] = set(
        match_doc_tok_spans(
            RE_CR_TRS_ABBR, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_trs_ctx"] = set(
        match_doc_tok_spans(
            RE_CR_TRS_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_commodity_term"] = set(
        match_doc_tok_spans(
            RE_CP_COMMODITY_TERM, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["strict_core"] = set(
        match_doc_tok_spans(
            RE_STRICT_CORE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["concrete_verb"] = set(
        match_doc_tok_spans(
            RE_CONCRETE_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["dollar_scale"] = set(
        match_doc_tok_spans(
            RE_DOLLAR_SCALE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["other_rc_fence"] = set(
        match_doc_tok_spans(
            RE_OTHER_RC_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["quantity_verb"] = set(
        match_doc_tok_spans(
            RE_QUANTITY_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["pos_dir"] = set(
        match_doc_tok_spans(RE_POS_DIR, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    shared_mut["pos_noun"] = set(
        match_doc_tok_spans(
            RE_POS_NOUN, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_outst_word"] = set(
        match_doc_tok_spans(
            RE_CP_OUTST_WORD, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_not_mat_phrase"] = set(
        match_doc_tok_spans(
            RE_CP_NOT_MAT_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["fx_fv_flow_fence"] = set(
        match_doc_tok_spans(
            RE_FX_FV_FLOW_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_cds_verb"] = set(
        match_doc_tok_spans(
            RE_CR_CDS_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_cds_writes_verb"] = set(
        match_doc_tok_spans(
            RE_CR_CDS_WRITES_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_cds_phrase"] = set(
        match_doc_tok_spans(
            RE_CR_CDS_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["fx_opt_swap_phrase"] = set(
        match_doc_tok_spans(
            RE_FX_OPT_SWAP_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_fut_opt_swap"] = set(
        match_doc_tok_spans(
            RE_CP_FUT_OPT_SWAP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_to_hedge"] = set(
        match_doc_tok_spans(
            RE_CP_TO_HEDGE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_use_pres"] = set(
        match_doc_tok_spans(
            RE_CP_USE_PRES, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_comm_phrase"] = set(
        match_doc_tok_spans(
            RE_CP_COMM_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_price_risk"] = set(
        match_doc_tok_spans(
            RE_CP_PRICE_RISK, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["pm2_yr"] = set(
        build_pm2_year_inherited_spans(
            sent_meta, shared_mut["year_anchor"], shared_mut["prior_year_only"]
        )
    )
    shared_mut["pm2_pos"] = set(
        match_doc_tok_spans(RE_PM2_POS, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    shared_mut["fx_cont"] = set(
        match_doc_tok_spans(RE_FX_CONT, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    shared_mut["cp_comm_cont"] = set(
        match_doc_tok_spans(RE_CP_CONT, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    shared_mut["cp_deriv_ctx"] = set(
        match_doc_tok_spans(
            RE_CP_DERIV_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["fx_strict_inst"] = set(
        match_doc_tok_spans(
            RE_FX_STRICT_INST, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["fx_notional_strict"] = set(
        match_doc_tok_spans(
            RE_FX_NOTIONAL_STRICT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_fwd_opt_swap"] = set(
        match_doc_tok_spans(
            RE_CP_FWD_OPT_SWAP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["use_pres"] = set(
        match_doc_tok_spans(
            RE_USE_PRES, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_acct_combo_phrase"] = set(
        match_doc_tok_spans(
            RE_CR_ACCT_COMBO, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_crt_phrase"] = set(
        match_doc_tok_spans(RE_CR_CRT, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    shared_mut["fx_trading_ctx"] = set(
        match_doc_tok_spans(
            RE_FX_TRADING_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["fx_ir_and_fx_phrase"] = set(
        match_doc_tok_spans(
            RE_FX_IR_AND_FX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_rpa_phrase"] = set(
        match_doc_tok_spans(
            RE_CR_RPA_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_rpa_verb_word"] = set(
        match_doc_tok_spans(
            RE_CR_RPA_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["fx_enter_use"] = set(
        match_doc_tok_spans(
            RE_FX_ENTER_USE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cr_cds_att_mod"] = set(
        match_doc_tok_spans(
            RE_CR_CDS_ATT_MOD, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    shared_mut["cp_comm_cont_any"] = shared_mut["cp_comm_cont"] | set(
        match_doc_tok_spans(
            RE_CP_COMM_CONT_GEN, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )

    for rc in ("fx", "cp", "cr"):
        rx = RC_REGEX[rc]
        ap_sp = match_doc_tok_spans(
            rx["ap"], doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
        rc_mut[rc]["class_anchor"] = set(ap_sp)
        rc_mut[rc]["class_instrument"] = set(ap_sp | cr_trs_sp if rc == "cr" else ap_sp)
        rc_mut[rc]["core_head"] = set(
            match_doc_tok_spans(
                rx["core"], doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
        rc_mut[rc]["hedge_purpose"] = set(
            match_doc_tok_spans(
                rx["hedge_purpose"], doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
        rc_mut[rc][f"{rc}_class_fence"] = set(
            match_doc_tok_spans(
                rx["class_fence"], doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )

    sent_prov = build_sentence_provenance(sents)
    shared_frozen: dict[str, frozenset] = {
        k: frozenset(v) for k, v in shared_mut.items()
    }
    for rc in ("fx", "cp", "cr"):
        rc_map = dict(shared_frozen)
        for k, v in rc_mut[rc].items():
            rc_map[k] = frozenset(v)
        rc_sets = ValidatedSlotSets(rc_map)
        for form in FORMS_BY_RC[rc]:
            if not (era_norm in form.eras or era in form.eras):
                continue
            res = evaluate_chain(
                form.chain, {ss.name: rc_sets[ss.name] for ss in form.chain.slot_sets}
            )
            for _, st_tok, end_tok in res.value:
                pos = bisect_right(sent_starts, st_tok) - 1
                s_i = sent_idxs[pos] if pos >= 0 else 0
                has_para_yr = s_i in para_yr_sent_idxs
                sec, para_i = sent_prov[s_i] if s_i < len(sent_prov) else ("OTHER", 0)
                prov = {
                    "section": sec,
                    "sent_id": s_i,
                    "para_id": para_i,
                    "span_width": max(1, end_tok - st_tok),
                    "era": era_norm,
                    "lifecycle": lifecycle_bucket_for_state(
                        form.chain.target_state.value
                    ),
                    "burden_elevated": sec in ("ITEM_1A", "ITEM_7A"),
                }
                out[rc].append(
                    (
                        form.form_id,
                        form.chain.target_state.value,
                        s_i,
                        has_para_yr,
                        False,
                        prov,
                        sents[s_i][:300],
                    )
                )
        out[rc] = classify_fx_cp_cr_document(rc, out[rc], tbl_res[rc], sents, fy)

    return doc_id, out, tbl_res


UNANCHORED_FX_CP_CR_FORMS = frozenset(
    {
        "fx_subj_verb_hedge",
        "cp_subj_verb_hedge",
        "cp_core_verb_commodity_hedge",
        "cr_subj_verb_hedge",
    }
)


def classify_fx_cp_cr_document(
    rc: str,
    kept: list[tuple],
    tres: dict[str, int],
    sents: Sequence[str],
    fy: int,
) -> list[tuple]:
    """Pure ChainSpec document passthrough (no lone-ACTIVE veto or per-class suppression)."""
    return kept


def evaluate_corpus(corpus_pkl: Path | None = None) -> dict[str, dict]:
    if corpus_pkl is None:
        corpus_pkl = CACHE_DIR / "corpus_n6050.pkl"
        if not corpus_pkl.exists():
            corpus_pkl = CACHE_DIR / "corpus_3182.pkl"
    recs = pickle.loads(corpus_pkl.read_bytes())
    rows = list(csv.DictReader((REPO_ROOT / "register" / "knowns.csv").open()))

    t0 = time.time()
    prov_by_doc = {}
    tbl_map = {}
    with ProcessPoolExecutor(max_workers=2) as pool:
        for doc_id, out, tres in pool.map(eval_doc_fx_cp_cr, recs, chunksize=32):
            prov_by_doc[doc_id] = out
            tbl_map[doc_id] = tres
    print(f"FX/CP/CR Pure ChainSpec finished n={len(recs)} in {time.time() - t0:.1f}s")

    all_metrics = {}
    for rc in ("fx", "cp", "cr"):
        gmap = {}
        for row in rows:
            if row["risk_class"] == rc and row["state"] in (
                "ACTIVE_YE",
                "EXITED_YE",
                "INACTIVE",
            ):
                k = (int(row["cik"]), int(row["fiscal_year"]))
                if k not in gmap or row["state"] == "ACTIVE_YE":
                    gmap[k] = row["state"]
        for split_name, filt in [
            ("ALL", lambda r: True),
            ("DEV", lambda r: int(r["cik"]) % 2 == 0),
            ("OOS", lambda r: int(r["cik"]) % 2 == 1),
        ]:
            for label in ("pure_chainspec",):
                tp = fp = fn = 0
                for r in recs:
                    if not filt(r):
                        continue
                    st = gmap.get((int(r["cik"]), int(r["fy"])))
                    if st is None:
                        continue
                    y_true = 1 if st == "ACTIVE_YE" else 0
                    hits = prov_by_doc[r["doc_id"]][rc]
                    tres = tbl_map[r["doc_id"]][rc]
                    act_sents = {
                        s_idx
                        for _, tstate, s_idx, _, _ in hits
                        if tstate == TargetState.ACTIVE_YE.value
                    }
                    ds = len(act_sents)
                    tbl_pos = tres["pos_nz"] > 0
                    pred = tbl_pos or (ds >= 1)
                    if y_true == 1 and pred:
                        tp += 1
                    elif y_true == 0 and pred:
                        fp += 1
                    elif y_true == 1 and not pred:
                        fn += 1
                p = tp / (tp + fp) if (tp + fp) else 0.0
                rec_m = tp / (tp + fn) if (tp + fn) else 0.0
                f1 = 2 * p * rec_m / (p + rec_m) if (p + rec_m) else 0.0
                key = label if split_name == "ALL" else f"{label}_{split_name}"
                all_metrics[f"{rc}_{key}"] = {
                    "TP": tp,
                    "FP": fp,
                    "FN": fn,
                    "P": p,
                    "R": rec_m,
                    "F1": f1,
                }
                print(
                    f"  {rc.upper()} [{key:14s}]: TP={tp:4d} FP={fp:3d} FN={fn:3d} | P={p:.4f} R={rec_m:.4f} F1={f1:.4f}"
                )
    return all_metrics


if __name__ == "__main__":
    cp = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    evaluate_corpus(cp)
