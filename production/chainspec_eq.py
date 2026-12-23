"""EQ Pure ChainSpec Compiler & Evaluator (modular ClassSpec,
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
    evaluate_chain,
)
from derivative_user.engine.families.eftsleaf import (
    EFTSLeafIR,
    LockBasis,
    LockState,
    NearLeg,
    PhraseLeg,
    PhraseLock,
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
    RE_SENT_MODAL_FENCE,
    RE_SUBJECT,
    RE_USE_VERB,
    RE_ZERO_CELL,
    _same_sent_near,
    build_custom_multi_state_forms,
    build_doc_token_index,
    build_doc_tokens,
    build_fenced_sentence_root,
    build_para_year_inherited_spans,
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
    "eq_core_warrant_liability_fv": {
        "justification": "Anchored to warrant/convertible/collar + derivative liability / fair value + {fy} within <=8 tokens.",
        "dev_delta_f1": 0.0318,
    },
    "eq_core_equity_swap_forward": {
        "justification": "Anchored to equity swap / prepaid forward / ASR / capped call + {fy} within <=8 tokens.",
        "dev_delta_f1": 0.0164,
    },
}


REPO_ROOT = RootPaths.discover().root
CACHE_DIR = Path(
    os.environ.get("DERIVATIVE_USER_CORPUS_CACHE_DIR")
    or REPO_ROOT / "var" / "corpus-cache"
)

# Strict EQ anchor phrases grounded in generator2 (zero stock index / equity index / equity linked)
EQ_STRICT_APS = frozenset(
    {
        "equity swap",
        "equity contract",
        "equity forward",
        "equity derivative",
        "equity collar",
        "equity option",
        "equity future",
        "equity futures",
        "prepaid variable forward",
        "equity hedge",
        "index future",
        "index futures",
        "collar strategy",
        "prepaid forward",
        "option derivatives",
        "price guarantee derivatives",
        "derivative warrant",
        "warrant derivative",
        "equity linked derivative",
        "equity linked swap",
        "equity indexed swap",
        "equity indexed option",
        "equity indexed call",
        "equity price swap",
        "equity price derivative",
        "stock price swap",
        "stock index futures",
        "stock index swap",
        "stock index option",
        "stock index forward",
        "stock index derivative",
        "equity index swap",
        "equity index forward",
        "equity index option",
        "equity index derivative",
        "equity index futures",
        "equity call option",
        "equity put option",
        "equity put and call option",
        "equity call and put option",
        "foreign equity option",
        "currency and equity derivative",
        "equity and credit derivative",
        "commodity and equity derivative",
        "interest rate and equity derivative",
    }
)

# Strict liability warrant APs gated strictly by RE_WARR_REMEAS_CTX (never fed into build_standard_class_forms)
EQ_WARRANT_APS = (
    "warrant liability",
    "warrant liabilities",
    "derivative warrant",
    "derivative warrants",
    "derivative warrant liability",
    "derivative warrant liabilities",
)

EQ_CORES = (
    "swap",
    "derivative",
    "derivatives",
    "contract",
    "instrument",
    "forward",
    "collar",
    "option",
    "call",
    "spread",
    "transaction",
    "hedge",
    "repurchase",
    "agreement",
    "program",
    "futures",
    "warrant",
    "liability",
    "liabilities",
    "position",
    "strategy",
)


def _wrap_active_with_local_fences(
    form: DerivedClassForm, extra_fences: tuple[str, ...] = ("eq_class_fence",)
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


def build_eq_forms() -> tuple[DerivedClassForm, ...]:
    spec = ClassSpec("eq", "equity swap", "swap", para_year_slot="para_yr_strict")
    forms: list[DerivedClassForm] = []
    for f in build_standard_class_forms(spec):
        if f.chain.target_state == TargetState.ACTIVE_YE:
            forms.append(_wrap_active_with_local_fences(f))
        else:
            forms.append(f)

    leaf_sv = EFTSLeafIR(
        legs=(PhraseLeg("equity swap"), NearLeg("swap", "hedge", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_sv)
    base_sv = Union(
        Union(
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
                    SlotRef("subject"),
                    SlotRef("verb"),
                    SlotRef("hedge_purpose"),
                    SlotRef("class_anchor"),
                ),
                (6, 15, 20),
            ),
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
            form_id="eq_subj_verb_hedge",
            risk_class="eq",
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
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_fy = EFTSLeafIR(
        legs=(PhraseLeg("equity swap"), NearLeg("swap", "maturing", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_fy)
    base_fy = OrderedJoin((SlotRef("class_anchor"), SlotRef("fut_yr")), (25,))
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_fut_yr_maturity",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="fut_yr_maturity",
            leaf=leaf_fy,
            base_expr=base_fy,
            base_slots=[phrase_slot("class_anchor"), word_slot("fut_yr")],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_warr = EFTSLeafIR(
        legs=(PhraseLeg("warrant liability"), NearLeg("warrant", "remeasured", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_warr)
    base_warr = Union(
        Union(
            OrderedJoin(
                (
                    SlotRef("ap_eq_warrant"),
                    SlotRef("warr_remeas_ctx"),
                    SlotRef("year_anchor"),
                ),
                (20, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("warr_remeas_ctx"),
                    SlotRef("ap_eq_warrant"),
                    SlotRef("year_anchor"),
                ),
                (20, 20),
            ),
        ),
        Union(
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("warr_remeas_ctx"),
                    SlotRef("ap_eq_warrant"),
                ),
                (15, 20),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("ap_eq_warrant"),
                        SlotRef("warr_remeas_ctx"),
                        SlotRef("dollar_scale"),
                    ),
                    (20, 20),
                ),
                OrderedJoin(
                    (
                        SlotRef("year_anchor"),
                        SlotRef("ap_eq_warrant"),
                        SlotRef("warr_remeas_ctx"),
                    ),
                    (15, 15),
                ),
            ),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_warrant_liability_fv",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="warrant_liability_fv",
            leaf=leaf_warr,
            base_expr=base_warr,
            base_slots=[
                phrase_slot("ap_eq_warrant"),
                phrase_slot("warr_remeas_ctx"),
                word_slot("year_anchor"),
                word_slot("dollar_scale"),
            ],
            extra_fence_slots=("eq_class_fence", "warr_fence"),
        )
    )

    leaf_pv = EFTSLeafIR(
        legs=(PhraseLeg("equity swap"), NearLeg("swap", "used", 8)),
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
            form_id="eq_passive_verb_hedge",
            risk_class="eq",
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
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_fv = EFTSLeafIR(
        legs=(PhraseLeg("equity swap"), NearLeg("swap", "carrying", 8)),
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
                OrderedJoin(
                    (
                        SlotRef("year_anchor"),
                        SlotRef("fair_value_pos"),
                        SlotRef("class_anchor"),
                    ),
                    (12, 12),
                ),
            ),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_fair_value_position",
            risk_class="eq",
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
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_cv = EFTSLeafIR(
        legs=(PhraseLeg("equity swap"), NearLeg("swap", "entered", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_cv)
    base_cv = Union(
        Union(
            OrderedJoin(
                (SlotRef("verb"), SlotRef("class_anchor"), SlotRef("hedge_purpose")),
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
        ),
        OrderedJoin(
            (
                SlotRef("concrete_verb"),
                SlotRef("hedge_purpose"),
                SlotRef("class_anchor"),
            ),
            (15, 15),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_concrete_verb_hedge",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="concrete_verb_hedge",
            leaf=leaf_cv,
            base_expr=base_cv,
            base_slots=[
                word_slot("verb"),
                word_slot("concrete_verb"),
                phrase_slot("class_anchor"),
                phrase_slot("hedge_purpose"),
            ],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_trs = EFTSLeafIR(
        legs=(PhraseLeg("total return swap"), NearLeg("swap", "equity", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_trs)
    base_trs = Difference(
        Union(
            OrderedJoin(
                (SlotRef("verb"), SlotRef("ap_eq_trs"), SlotRef("eq_trs_ctx")), (15, 25)
            ),
            Union(
                OrderedJoin(
                    (SlotRef("verb"), SlotRef("eq_trs_ctx"), SlotRef("ap_eq_trs")),
                    (15, 25),
                ),
                Union(
                    Union(
                        OrderedJoin(
                            (
                                SlotRef("ap_eq_trs"),
                                SlotRef("verb"),
                                SlotRef("eq_trs_ctx"),
                            ),
                            (12, 25),
                        ),
                        OrderedJoin(
                            (
                                SlotRef("ap_eq_trs"),
                                SlotRef("eq_trs_ctx"),
                                SlotRef("verb"),
                            ),
                            (25, 15),
                        ),
                    ),
                    Union(
                        OrderedJoin(
                            (
                                SlotRef("eq_trs_ctx"),
                                SlotRef("verb"),
                                SlotRef("ap_eq_trs"),
                            ),
                            (15, 15),
                        ),
                        OrderedJoin(
                            (
                                SlotRef("eq_trs_ctx"),
                                SlotRef("ap_eq_trs"),
                                SlotRef("verb"),
                            ),
                            (25, 15),
                        ),
                    ),
                ),
            ),
        ),
        _same_sent_near(SlotRef("ap_eq_trs"), SlotRef("other_rc_fence"), 4),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_total_return_swap_ctx",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="eq_trs",
            leaf=leaf_trs,
            base_expr=base_trs,
            base_slots=[
                phrase_slot("ap_eq_trs"),
                phrase_slot("eq_trs_ctx"),
                word_slot("verb"),
                phrase_slot("other_rc_fence"),
            ],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_eq_vh = EFTSLeafIR(
        legs=(PhraseLeg("equity swap"), NearLeg("options", "equity", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_eq_vh)
    base_eq_vh = Union(
        OrderedJoin(
            (
                SlotRef("verb"),
                SlotRef("strict_eq_core"),
                SlotRef("hedge_purpose"),
                SlotRef("eq_equity_term"),
            ),
            (12, 20, 20),
        ),
        OrderedJoin(
            (
                SlotRef("hedge_purpose"),
                SlotRef("eq_equity_term"),
                SlotRef("verb"),
                SlotRef("strict_eq_core"),
            ),
            (12, 15, 12),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_core_verb_equity_hedge",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="core_verb_equity_hedge",
            leaf=leaf_eq_vh,
            base_expr=base_eq_vh,
            base_slots=[
                word_slot("verb"),
                word_slot("strict_eq_core"),
                phrase_slot("hedge_purpose"),
                phrase_slot("eq_equity_term"),
            ],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_hw = EFTSLeafIR(
        legs=(PhraseLeg("equity derivative"), NearLeg("derivative", "hedged", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_hw)
    base_hw = OrderedJoin((SlotRef("hedged_with"), SlotRef("class_anchor")), (4,))
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_hedged_with",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="hedged_with",
            leaf=leaf_hw,
            base_expr=base_hw,
            base_slots=[phrase_slot("hedged_with"), phrase_slot("class_anchor")],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_ls = EFTSLeafIR(
        legs=(PhraseLeg("equity index futures"), NearLeg("futures", "positions", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_ls)
    base_ls = Union(
        OrderedJoin(
            (SlotRef("pos_dir"), SlotRef("eq_pos_noun"), SlotRef("class_anchor")),
            (4, 10),
        ),
        OrderedJoin(
            (SlotRef("pos_dir"), SlotRef("class_anchor"), SlotRef("eq_pos_noun")),
            (10, 4),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_long_short_position",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="long_short_position",
            leaf=leaf_ls,
            base_expr=base_ls,
            base_slots=[
                word_slot("pos_dir"),
                word_slot("eq_pos_noun"),
                phrase_slot("class_anchor"),
            ],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_cvy = EFTSLeafIR(
        legs=(PhraseLeg("equity swap"), NearLeg("swap", "entered", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_cvy)
    base_cvy = Union(
        OrderedJoin(
            (SlotRef("concrete_verb"), SlotRef("class_anchor"), SlotRef("year_anchor")),
            (15, 20),
        ),
        OrderedJoin(
            (SlotRef("year_anchor"), SlotRef("concrete_verb"), SlotRef("class_anchor")),
            (15, 15),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_concrete_verb_yr",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="concrete_verb_yr",
            leaf=leaf_cvy,
            base_expr=base_cvy,
            base_slots=[
                word_slot("concrete_verb"),
                phrase_slot("class_anchor"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_emb = EFTSLeafIR(
        legs=(PhraseLeg("embedded derivative"), NearLeg("derivative", "conversion", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_emb)
    base_emb = Union(
        Union(
            OrderedJoin(
                (
                    SlotRef("ap_eq_embedded"),
                    SlotRef("eq_emb_ctx"),
                    SlotRef("eq_emb_fv"),
                    SlotRef("year_anchor"),
                ),
                (20, 20, 25),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("ap_eq_embedded"),
                    SlotRef("eq_emb_ctx"),
                    SlotRef("eq_emb_fv"),
                ),
                (20, 20, 20),
            ),
        ),
        OrderedJoin((SlotRef("eq_emb_ctx_strict"), SlotRef("ap_eq_embedded")), (12,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_embedded_deriv_conv",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="embedded_deriv_conv",
            leaf=leaf_emb,
            base_expr=base_emb,
            base_slots=[
                phrase_slot("ap_eq_embedded"),
                phrase_slot("eq_emb_ctx"),
                phrase_slot("eq_emb_fv"),
                word_slot("year_anchor"),
                phrase_slot("eq_emb_ctx_strict"),
            ],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_emb_ret = EFTSLeafIR(
        legs=(PhraseLeg("equity return component"), PhraseLeg("embedded derivative")),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_emb_ret)
    base_emb_ret = OrderedJoin(
        (SlotRef("eq_ret_comp"), SlotRef("ap_eq_embedded")), (8,)
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_ret_embedded",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="ret_embedded",
            leaf=leaf_emb_ret,
            base_expr=base_emb_ret,
            base_slots=[phrase_slot("eq_ret_comp"), phrase_slot("ap_eq_embedded")],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_own_opt = EFTSLeafIR(
        legs=(PhraseLeg("put options"), NearLeg("options", "common", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_own_opt)
    base_own_opt = Union(
        OrderedJoin((SlotRef("eq_own_opt"), SlotRef("year_anchor")), (20,)),
        OrderedJoin((SlotRef("year_anchor"), SlotRef("eq_own_opt")), (20,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_put_call_own_stock",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="put_call_own_stock",
            leaf=leaf_own_opt,
            base_expr=base_own_opt,
            base_slots=[phrase_slot("eq_own_opt"), word_slot("year_anchor")],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_trd = EFTSLeafIR(
        legs=(PhraseLeg("equity derivatives"), NearLeg("equities", "derivatives", 6)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_trd)
    base_trd = Union(
        OrderedJoin((SlotRef("eq_deriv_trd"), SlotRef("eq_trd_ctx")), (20,)),
        OrderedJoin((SlotRef("eq_trd_ctx"), SlotRef("eq_deriv_trd")), (20,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_deriv_trading_rev",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="deriv_trading_rev",
            leaf=leaf_trd,
            base_expr=base_trd,
            base_slots=[phrase_slot("eq_deriv_trd"), word_slot("eq_trd_ctx")],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_warr_d = EFTSLeafIR(
        legs=(PhraseLeg("warrants"), NearLeg("warrants", "derivative", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_warr_d)
    base_warr_d = Union(
        Union(
            OrderedJoin(
                (
                    SlotRef("eq_warr_word"),
                    SlotRef("eq_acct_deriv"),
                    SlotRef("dollar_scale"),
                ),
                (15, 20),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("eq_warr_word"),
                        SlotRef("eq_acct_deriv"),
                        SlotRef("year_anchor"),
                    ),
                    (15, 20),
                ),
                OrderedJoin(
                    (
                        SlotRef("year_anchor"),
                        SlotRef("eq_warr_word"),
                        SlotRef("eq_acct_deriv"),
                    ),
                    (20, 15),
                ),
            ),
        ),
        Union(
            OrderedJoin(
                (
                    SlotRef("eq_acct_deriv"),
                    SlotRef("eq_warr_word"),
                    SlotRef("dollar_scale"),
                ),
                (15, 20),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("eq_acct_deriv"),
                        SlotRef("eq_warr_word"),
                        SlotRef("year_anchor"),
                    ),
                    (15, 20),
                ),
                OrderedJoin(
                    (
                        SlotRef("year_anchor"),
                        SlotRef("eq_acct_deriv"),
                        SlotRef("eq_warr_word"),
                    ),
                    (20, 15),
                ),
            ),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_warrant_is_deriv_strict",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="warrant_is_deriv_strict",
            leaf=leaf_warr_d,
            base_expr=base_warr_d,
            base_slots=[
                word_slot("eq_warr_word"),
                phrase_slot("eq_acct_deriv"),
                word_slot("dollar_scale"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("eq_class_fence", "warr_fence", "eq_warr_past_fence"),
        )
    )

    leaf_warr_out = EFTSLeafIR(
        legs=(PhraseLeg("warrants outstanding"), NearLeg("warrant", "liability", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_warr_out)
    base_warr_out = Union(
        OrderedJoin(
            (SlotRef("eq_warr_out"), SlotRef("eq_warr_liab"), SlotRef("year_anchor")),
            (20, 20),
        ),
        OrderedJoin(
            (SlotRef("eq_warr_out"), SlotRef("year_anchor"), SlotRef("eq_warr_liab")),
            (20, 20),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_warr_outstanding_liab",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="warr_outstanding_liab",
            leaf=leaf_warr_out,
            base_expr=base_warr_out,
            base_slots=[
                phrase_slot("eq_warr_out"),
                phrase_slot("eq_warr_liab"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("eq_class_fence", "warr_fence", "eq_warr_past_fence"),
        )
    )

    leaf_eq_sw = EFTSLeafIR(
        legs=(PhraseLeg("equity swap"), NearLeg("equity", "swaps", 6)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_eq_sw)
    base_eq_sw = Union(
        OrderedJoin((SlotRef("year_anchor"), SlotRef("eq_swap_phrase")), (25,)),
        OrderedJoin((SlotRef("eq_swap_phrase"), SlotRef("year_anchor")), (25,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_equity_swap_concrete",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="equity_swap_concrete",
            leaf=leaf_eq_sw,
            base_expr=base_eq_sw,
            base_slots=[word_slot("year_anchor"), phrase_slot("eq_swap_phrase")],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_eq_fsr = EFTSLeafIR(
        legs=(
            PhraseLeg("forward share repurchase"),
            NearLeg("forward", "repurchase", 6),
        ),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_eq_fsr)
    base_eq_fsr = Union(
        OrderedJoin((SlotRef("year_anchor"), SlotRef("eq_fwd_repurch")), (25,)),
        OrderedJoin((SlotRef("eq_fwd_repurch"), SlotRef("year_anchor")), (25,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_forward_share_repurch",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="forward_share_repurch",
            leaf=leaf_eq_fsr,
            base_expr=base_eq_fsr,
            base_slots=[word_slot("year_anchor"), phrase_slot("eq_fwd_repurch")],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_eq_fia = EFTSLeafIR(
        legs=(PhraseLeg("indexed annuity"), NearLeg("annuity", "options", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_eq_fia)
    base_eq_fia = Union(
        OrderedJoin((SlotRef("eq_indexed_annuity"), SlotRef("eq_indexed_inst")), (20,)),
        OrderedJoin((SlotRef("eq_indexed_inst"), SlotRef("eq_indexed_annuity")), (20,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_indexed_annuity_hedge",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="indexed_annuity_hedge",
            leaf=leaf_eq_fia,
            base_expr=base_eq_fia,
            base_slots=[
                phrase_slot("eq_indexed_annuity"),
                phrase_slot("eq_indexed_inst"),
            ],
            extra_fence_slots=("eq_class_fence",),
        )
    )

    leaf_trs_vie = EFTSLeafIR(
        legs=(PhraseLeg("total return swap"), NearLeg("swap", "counterparty", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_trs_vie)
    base_trs_vie = Union(
        Union(
            OrderedJoin(
                (
                    SlotRef("ap_eq_trs"),
                    SlotRef("eq_trs_vie_ctx"),
                    SlotRef("year_anchor"),
                ),
                (20, 25),
            ),
            OrderedJoin(
                (
                    SlotRef("year_anchor"),
                    SlotRef("ap_eq_trs"),
                    SlotRef("eq_trs_vie_ctx"),
                ),
                (25, 20),
            ),
        ),
        Union(
            OrderedJoin(
                (
                    SlotRef("eq_trs_vie_ctx"),
                    SlotRef("ap_eq_trs"),
                    SlotRef("year_anchor"),
                ),
                (20, 25),
            ),
            OrderedJoin(
                (
                    SlotRef("ap_eq_trs"),
                    SlotRef("year_anchor"),
                    SlotRef("eq_trs_vie_ctx"),
                ),
                (25, 20),
            ),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_trs_vie_yr",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="eq_trs_vie_yr",
            leaf=leaf_trs_vie,
            base_expr=base_trs_vie,
            base_slots=[
                phrase_slot("ap_eq_trs"),
                phrase_slot("eq_trs_vie_ctx"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("eq_class_fence", "eq_trs_vie_fence"),
        )
    )

    leaf_pf = EFTSLeafIR(
        legs=(PhraseLeg("prepaid forward"), NearLeg("forward", "stock", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_pf)
    base_pf = Union(
        OrderedJoin((SlotRef("eq_prepaid_fwd"), SlotRef("eq_prepaid_ctx")), (20,)),
        OrderedJoin((SlotRef("eq_prepaid_ctx"), SlotRef("eq_prepaid_fwd")), (20,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_prepaid_fwd_eq",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="eq_prepaid_fwd_eq",
            leaf=leaf_pf,
            base_expr=base_pf,
            base_slots=[phrase_slot("eq_prepaid_fwd"), phrase_slot("eq_prepaid_ctx")],
            extra_fence_slots=("eq_class_fence", "eq_prepaid_comm_fence"),
        )
    )

    leaf_cc = EFTSLeafIR(
        legs=(PhraseLeg("capped call"), NearLeg("call", "derivative", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_cc)
    base_cc = Union(
        OrderedJoin(
            (SlotRef("eq_cc"), SlotRef("eq_deriv_acct"), SlotRef("year_anchor")),
            (20, 25),
        ),
        OrderedJoin(
            (SlotRef("year_anchor"), SlotRef("eq_cc"), SlotRef("eq_deriv_acct")),
            (25, 20),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="eq_capped_call_active",
            risk_class="eq",
            eras=spec.default_eras,
            prose_type="capped_call_active",
            leaf=leaf_cc,
            base_expr=base_cc,
            base_slots=[
                phrase_slot("eq_cc"),
                phrase_slot("eq_deriv_acct"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("eq_class_fence", "eq_class_equity"),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    return tuple(forms)


EQ_FORMS = build_eq_forms()

RE_EQ_STRICT_AP = compile_phrase(
    r"\b(?:"
    + "|".join(r"[\s-]+".join(w for w in ap.split()) + r"s?" for ap in EQ_STRICT_APS)
    + r")\b"
)
RE_EQ_WARRANT_AP = compile_phrase(
    r"\b(?:"
    + "|".join(r"[\s-]+".join(w for w in ap.split()) + r"s?" for ap in EQ_WARRANT_APS)
    + r")\b"
)
RE_EQ_TRS_AP = compile_phrase(r"\btotal[\s-]+return\s+swaps?\b")
RE_EQ_CAPPED_CALL = compile_phrase(
    r"\bcapped\s+call(?:\s+(?:transactions?|agreements?|options?|arrangements?))?\b"
)
RE_EQ_DERIV_ACCT = compile_phrase(
    r"\b(?:derivative|fair\s+value|mark[\s-]+to[\s-]+market|liability|liabilities|asset|assets|"
    r"notional|asc\s+815|remeasur|settled\s+in\s+cash|net\s+cash\s+settlement|forward\s+contract)\b"
)
RE_EQ_CLASS_EQUITY = compile_phrase(
    r"\b(?:classified\s+(?:as|within|in)\s+(?:stockholders|shareholders)?\s*equity|"
    r"recorded\s+(?:in|to)\s+(?:stockholders|shareholders)?\s*equity|additional\s+paid[\s-]+in\s+capital|"
    r"indexed\s+to\s+(?:the\s+company|our)\s+(?:own\s+)?(?:common\s+)?stock|settled\s+in\s+shares|treasury\s+stock)\b"
)
RE_EQ_TRS_CTX = compile_phrase(
    r"\b(?:common\s+stock|share\s+price|equity\s+securities|equity\s+index|deferred\s+compensation|share\s+repurchase|"
    r"equity\s+investments?|seed\s+capital|foreign\s+equity|equity\s+exposure|equity\s+markets?|equity\s+linked|stock\s+price|common\s+shares?|class\s+[a-z]\s+shares?)\b"
)
RE_WARR_REMEAS_CTX = compile_phrase(
    r"\b(?:fair\s+value|remeasured|level\s*3|mark[\s-]+to[\s-]+market|derivative\s+liabilit)\b"
)
RE_EQ_SWAP_PHRASE = compile_phrase(r"\bequity\s+swaps?\b")
RE_EQ_FWD_REPURCH = compile_phrase(
    r"\bforward\s+(?:share|stock)\s+(?:repurchase|purchase|sale)\s+(?:contract|agreement|transaction)s?\b"
)
RE_EQ_FP_FENCE = compile_phrase(
    r"\b(?:measured\s+at\s+fair\s+value\s+for\s+which\s+the\s+company\s+has\s+utilized\s+level\s+3|"
    r"deferred\s+compensation\s+(?:liabilities|arrangements)|"
    r"stock\s+split\s+payable\s+in\s+the\s+form\s+of\s+a\s+stock\s+dividend|"
    r"stock\s+issued\s+for\s+employee\s+plans|"
    r"to\s+satisfy\s+the\s+options\s+granted|"
    r"did\s+not\s+record\s+a\s+non[\s-]+cash\s+gain\s+or\s+loss|"
    r"freestanding\s+warrants?|"
    r"for\s+all\s+financial\s+assets\s+and\s+liabilities\s+categorized\s+as\s+level|"
    r"rmbs|cmbs|mortgage\s+related\s+derivatives|"
    r"other\s+income\s*(?:,\s*net|expense)|options?\s+granted|"
    r"cash\s+and\s+cash\s+equivalents|crypto\s+assets?|non[\s-]+cash\s+financial\s+activities|"
    r"secondary\s+sales\s+and\s+trading|equity\s+derivative\s+trading\s+and\s+clearing|electronic\s+options\s+exchanges?|"
    r"registered\s+broker[\s-]+dealer|no\s+financial\s+instruments\s+were\s+carried\s+at\s+fair\s+value|loss\s+on\s+(?:the\s+)?conversion\s+of\s+debt)\b"
)
RE_EQ_RET_COMP = compile_phrase(r"\bequity\s+return\s+component\b")
RE_EQ_INDEXED_ANNUITY = compile_phrase(
    r"\b(?:equity[\s-]+indexed|fixed\s+indexed|index[\s-]+linked)\s+annuit(?:y|ies)\b"
)
RE_EQ_INDEXED_HEDGE_INST = compile_phrase(
    r"\b(?:call\s+options?|options?|futures|swaps?|derivatives?|hedg(?:e|ed|ing))\b"
)
RE_EQ_TRS_VIE_CTX = compile_phrase(
    r"\b(?:vies|hedge\s+funds?|counterpart(?:y|ies)|equity)\b"
)
RE_EQ_TRS_VIE_FENCE = compile_phrase(
    r"\b(?:excluding|statements?\s+of\s+cash\s+flows|cash\s+flows\s+from\s+operating|non[\s-]+cash\s+financial\s+activities|consolidated\s+balance\s+sheets?)\b"
)
RE_EQ_PREPAID_FWD = compile_phrase(r"\bprepaid\s+(?:variable\s+share\s+)?forwards?\b")
RE_EQ_PREPAID_CTX = compile_phrase(r"\b(?:shares?|stock|equity|monetized|collar)\b")
RE_EQ_PREPAID_COMM_FENCE = compile_phrase(
    r"\b(?:gold|silver|copper|oil|gas|ounces|reserves)\b"
)
RE_OTHER_RC_FENCE = compile_phrase(
    r"\b(?:interest[\s-]+rate|foreign\s+(?:currency|exchange)|currency\s+(?:swap|forward)|"
    r"commodity|natural\s+gas|crude\s+oil|credit\s+default|credit\s+derivative|rmbs|cmbs|cds\s+on)\b"
)
RE_EQ_CORE = compile_phrase(
    r"\b(?:"
    + "|".join(
        f"{c}s?"
        if c not in ("futures", "derivatives", "liabilities", "strategy")
        else ("strategies" if c == "strategy" else c)
        for c in EQ_CORES
    )
    + r")\b"
)
RE_EQ_VERB = compile_phrase(
    r"\b(?:us(?:e|es|ed|ing)|utiliz(?:e|es|ed|ing)|employ(?:s|ed)?|implement(?:s|ed)?|"
    r"hold(?:s)?|held|maintain(?:s|ed)?|enter(?:s|ed|ing)?|"
    r"initiated|established|in\s+place|purchas(?:e|ed)|sell|sold|issued|executed|repurchased|trad(?:e|es|ed|ing))\b"
)
RE_EQ_HEDGE_PURPOSE = compile_phrase(
    r"\b(?:to\s+(?:hedge|mitigate|manage|reduce|protect|limit|offset|minimize)|"
    r"(?:designed|intended|used)\s+to\s+offset|offsetting\s+(?:changes|increases?|decreases?|exposures?|risks?|gains?|losses?)|"
    r"hedging|dilution|mark[\s-]+to[\s-]+market|equity\s+markets?|equity\s+price\s+risk|asc\s+815|risk\s+management)\b"
)
RE_STRICT_EQ_CORE = compile_phrase(
    r"\b(?:swaps?|forwards?|futures|options?|collars?|derivatives?)\b"
)
RE_EQ_EQUITY_TERM = compile_phrase(
    r"\b(?:equity[\s-]+indexed|equity[\s-]+linked|equity\s+(?:price|market|exposure|securities)|stock\s+(?:index|price))\b"
)
RE_EQ_NOTIONAL = compile_phrase(
    r"\b(?:notional|principal\s+amount|aggregate\s+notional)\b"
)
RE_EQ_FV_POS = compile_phrase(
    r"\b(?:fair\s+value|carrying\s+(?:amount|value)|derivative\s+(?:assets?|liabilities)|assets\s+of|liabilities\s+of|remeasured|level\s*3|mark[\s-]+to[\s-]+market|replacement\s+value)\b"
)
RE_HEDGED_WITH = compile_phrase(r"\bhedg(?:e|es|ed|ing)\s+(?:with|by|through|using)\b")
RE_POS_DIR = compile_phrase(r"\b(?:long|short)\b")
RE_EQ_POS_NOUN = compile_phrase(r"\bpositions?\b")
RE_EQ_EMBEDDED_AP = compile_phrase(r"\bembedded\s+derivatives?\b")
RE_EQ_EMB_CTX = compile_phrase(
    r"\b(?:conversion\s+(?:option|feature)|convertible\s+(?:notes?|debt|debentures?|preferred)|equity[\s-]+linked|common\s+stock|warrant)\b"
)
RE_EQ_EMB_FV = compile_phrase(
    r"\b(?:fair\s+value|derivative\s+liabilit|bifurcat|remeasured|mark[\s-]+to[\s-]+market)\b"
)
RE_EQ_EMB_CTX_STRICT = compile_phrase(
    r"\b(?:equity[\s-]+linked|debt\s+conversion\s+option)\b"
)
RE_EQ_OWN_OPT = compile_phrase(
    r"\b(?:put|call)\s+options?\s+(?:on\s+(?:its|our|the\s+company'?s)\s+common\s+stock|outstanding)\b"
)
RE_EQ_DERIV_TRD = compile_phrase(r"\bequity\s+derivatives?\b")
RE_EQ_TRD_CTX = compile_phrase(
    r"\b(?:trading|revenues?|notional|fair\s+value|positions?|equity\s+securities|equity\s+price\s+risk)\b"
)
RE_EQ_WARR_WORD = compile_phrase(r"\bwarrants?\b")
RE_EQ_ACCT_DERIV = compile_phrase(
    r"\b(?:accounted\s+for\s+as\s+a?\s*derivative|derivative\s+(?:warrant\s+)?liabilit(?:y|ies))\b"
)
RE_EQ_WARR_OUT = compile_phrase(r"\bwarrants?\s+outstanding\b")
RE_EQ_WARR_LIAB = compile_phrase(r"\bwarrant\s+liabilit(?:y|ies)\b")
RE_EQ_WARR_PAST_FENCE = compile_phrase(
    r"\b(?:if\s+these|may,\s+depending|were\s+classified|had\s+warrants|convertible\s+preferred\s+stock)\b"
)

RE_EQ_CLASS_FENCE = compile_phrase(
    r"\b(?:(?:stock|share)[\s-]+based\s+compensation|employee\s+stock\s+option|vested\s+options?|"
    r"asc\s+718|asc\s+815[\s-]40|equity[\s-]+classified|classified\s+(?:in|as)\s+(?:stockholders|shareholders|permanent)\s+equity|"
    r"additional\s+paid[\s-]in\s+capital|not\s+(?:subject\s+to\s+remeasurement|bifurcated|require\s+bifurcation)|"
    r"scope\s+exception|insider\s+trading\s+policy|(?:retirement|defined)\s+benefit\s+plans?|pension\s+plans?|plan\s+assets|"
    r"aside\s+from|discontinued\s+operations|"
    r"option\s+awards?|number\s+of\s+options|dilutive\s+(?:earnings|impact)|forward\s+sales?\s+agreements?|equity\s+forward\s+agreements?|"
    r"anti[\s-]hedging|atm\s+(?:program|offering)|hedge\s+funds?|private\s+equity|pro\s+forma|future\s+policy\s+benefits|covered\s+call\s+options?|proceeds\s+from\s+issuance|stock\s+options?\s+exercised)\b"
)
RE_EQ_COMM_FENCE = compile_phrase(
    r"\b(?:ounces?|barrels?|mmbtus?|gallons?|gold|silver)\b"
)
RE_EQ_SCOPE_FENCE = compile_phrase(
    r"\b(?:pension\s+assets|equity\s+compensation\s+plans?|statements?\s+of\s+changes\s+in\s+stockholders|"
    r"cash\s+and\s+cash\s+equivalents|make[\s-]+whole|debt\s+derivatives?|participation\s+rights?|"
    r"issuance\s+date\s+stock\s+price|asu\s+2020-01|topic\s+32[13]|accounting\s+standards?\s+update)\b"
)
RE_WARR_FENCE = compile_phrase(
    r"\b(?:effective\s+income\s+tax\s+rate|federal\s+statutory|valuation\s+allowance|"
    r"reclassification\s+to\s+equity|reclassified\s+to\s+equity|reclassified\s+as\s+(?:a\s+component\s+of\s+)?additional\s+paid[\s-]+in\s+capital|expired\s+unexercised|cashless\s+exercise|no\s+warrant\s+liabilit|no\s+change\s+in\s+fair\s+value|expiration\s+of\s+(?:the\s+)?warrants?|warrants?\s+expired(?:\s+on)?|approximates?\s+(?:their\s+)?fair\s+value|roll[\s-]+forward|net\s+fiscal\s+year|pro\s+forma)\b"
)


def eval_doc_eq(rec: dict) -> tuple[str, list[tuple], dict[str, int]]:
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
    tbl_res = eval_table_blocks_for_class(tbl_blocks or [], doc_id, fy, "eq")

    if not sents:
        return doc_id, [], tbl_res

    allow_next_fy = doc_has_early_jan_feb_next_fy(sents, fy)
    yr_re, fut_yr_re = get_fy_regexes(fy, allow_next_fy=allow_next_fy)

    slot_names = (
        "sentences",
        "para_yr",
        "para_yr_strict",
        "prior_year_only",
        "class_anchor",
        "class_instrument",
        "core_head",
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
        "hedge_purpose",
        "neg_fence",
        "modal_fence",
        "exit_fence",
        "carveout",
        "eq_class_fence",
        "warr_fence",
        "ap_eq_warrant",
        "warr_remeas_ctx",
        "ap_eq_trs",
        "eq_trs_ctx",
        "other_rc_fence",
        "strict_eq_core",
        "eq_equity_term",
        "concrete_verb",
        "dollar_scale",
        "hedged_with",
        "pos_dir",
        "eq_pos_noun",
        "ap_eq_embedded",
        "eq_ret_comp",
        "eq_emb_ctx",
        "eq_emb_fv",
        "eq_emb_ctx_strict",
        "eq_own_opt",
        "eq_deriv_trd",
        "eq_trd_ctx",
        "eq_warr_word",
        "eq_acct_deriv",
        "eq_warr_past_fence",
        "eq_indexed_annuity",
        "eq_indexed_inst",
        "eq_trs_vie_ctx",
        "eq_trs_vie_fence",
        "eq_prepaid_fwd",
        "eq_prepaid_ctx",
        "eq_prepaid_comm_fence",
    )
    doc_sets_mut: dict[str, set] = {n: set() for n in slot_names}
    doc_text, tb_starts, tb_ends, sent_starts, sent_idxs, sent_meta = (
        build_doc_token_index(sents, doc_id)
    )
    doc_lower = build_doc_tokens(sent_meta)
    doc_sets_mut["sentences"] = {sp for _, sp, _ in sent_meta}
    doc_sets_mut["prior_year_only"] = compute_prior_year_only_sents(
        sent_meta, fy, allow_next_fy=allow_next_fy
    )
    doc_sets_mut["sent_modal_fence"] = compute_sent_fence_spans(
        sent_meta, RE_SENT_MODAL_FENCE
    )

    strict_sp = match_doc_tok_spans(
        RE_EQ_STRICT_AP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    warr_sp = match_doc_tok_spans(
        RE_EQ_WARRANT_AP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    trs_sp = match_doc_tok_spans(
        RE_EQ_TRS_AP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    doc_sets_mut["class_anchor"] = set(strict_sp)
    doc_sets_mut["class_instrument"] = set(strict_sp | trs_sp)
    doc_sets_mut["ap_eq_warrant"] = set(warr_sp)
    doc_sets_mut["ap_eq_trs"] = set(trs_sp)
    doc_sets_mut["core_head"] = set(
        match_doc_tok_spans(RE_EQ_CORE, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["notional"] = set(
        match_doc_tok_spans(
            RE_EQ_NOTIONAL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["fair_value_pos"] = set(
        match_doc_tok_spans(
            RE_EQ_FV_POS, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["verb"] = set(
        match_doc_tok_spans(RE_EQ_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["year_anchor"] = set(
        match_doc_tok_spans(yr_re, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["fut_yr"] = set(
        match_doc_tok_spans(fut_yr_re, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["subject"] = set(
        match_doc_tok_spans(RE_SUBJECT, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    neg_op_sp = match_doc_tok_spans(
        RE_NEG_OP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    doc_sets_mut["neg_op"] = set(neg_op_sp)
    doc_sets_mut["not_op"] = set(neg_op_sp)
    use_sp = match_doc_tok_spans(
        RE_USE_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    doc_sets_mut["use_verb"] = set(use_sp)
    doc_sets_mut["action_verb"] = set(use_sp)
    doc_sets_mut["designate_verb"] = set(
        match_doc_tok_spans(
            RE_DESIGNATE_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["may_op"] = set(
        match_doc_tok_spans(RE_MAY_OP, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["neg_quant"] = set(
        match_doc_tok_spans(
            RE_NEG_QUANT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["anchor_state"] = set(
        match_doc_tok_spans(
            RE_ANCHOR_STATE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    carve_sp = match_doc_tok_spans(
        RE_CARVEOUT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    doc_sets_mut["carveout_phrase"] = set(carve_sp)
    doc_sets_mut["carveout"] = set(carve_sp)
    doc_sets_mut["zero_cell"] = set(
        match_doc_tok_spans(
            RE_ZERO_CELL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    nz_base = set(
        match_doc_tok_spans(
            RE_NONZERO_CELL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["nonzero_cell"] = nz_base
    doc_sets_mut["bzero_nonzero_cell"] = nz_base | match_nonzero_numeric_spans(
        doc_text, tb_starts, tb_ends, doc_id
    )
    doc_sets_mut["mature_exit"] = set(
        match_doc_tok_spans(
            RE_MATURE_EXIT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    exit_sp = match_doc_tok_spans(
        RE_COMMON_EXIT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    doc_sets_mut["exit_verb"] = set(exit_sp)
    doc_sets_mut["exit_fence"] = set(exit_sp)
    doc_sets_mut["hedge_purpose"] = set(
        match_doc_tok_spans(
            RE_EQ_HEDGE_PURPOSE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["neg_fence"] = (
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
                RE_EQ_FP_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
        | set(
            match_doc_tok_spans(
                RE_COMMON_ZERO_QUANT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
    )
    doc_sets_mut["modal_fence"] = set(
        match_doc_tok_spans(
            RE_COMMON_MODAL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    ) | set(
        match_doc_tok_spans(
            RE_COMMON_POLICY_MODAL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_class_fence"] = (
        set(
            match_doc_tok_spans(
                RE_EQ_CLASS_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
        | set(
            match_doc_tok_spans(
                RE_EQ_SCOPE_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
        | set(
            match_doc_tok_spans(
                RE_EQ_COMM_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
            )
        )
    )
    doc_sets_mut["warr_remeas_ctx"] = set(
        match_doc_tok_spans(
            RE_WARR_REMEAS_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["warr_fence"] = set(
        match_doc_tok_spans(
            RE_WARR_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_trs_ctx"] = set(
        match_doc_tok_spans(
            RE_EQ_TRS_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["other_rc_fence"] = set(
        match_doc_tok_spans(
            RE_OTHER_RC_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["strict_eq_core"] = set(
        match_doc_tok_spans(
            RE_STRICT_EQ_CORE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_equity_term"] = set(
        match_doc_tok_spans(
            RE_EQ_EQUITY_TERM, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["concrete_verb"] = set(
        match_doc_tok_spans(
            RE_CONCRETE_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["dollar_scale"] = set(
        match_doc_tok_spans(
            RE_DOLLAR_SCALE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["hedged_with"] = set(
        match_doc_tok_spans(
            RE_HEDGED_WITH, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["pos_dir"] = set(
        match_doc_tok_spans(RE_POS_DIR, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["eq_pos_noun"] = set(
        match_doc_tok_spans(
            RE_EQ_POS_NOUN, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ap_eq_embedded"] = set(
        match_doc_tok_spans(
            RE_EQ_EMBEDDED_AP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_ret_comp"] = set(
        match_doc_tok_spans(
            RE_EQ_RET_COMP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_emb_ctx"] = set(
        match_doc_tok_spans(
            RE_EQ_EMB_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_emb_fv"] = set(
        match_doc_tok_spans(
            RE_EQ_EMB_FV, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_emb_ctx_strict"] = set(
        match_doc_tok_spans(
            RE_EQ_EMB_CTX_STRICT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_own_opt"] = set(
        match_doc_tok_spans(
            RE_EQ_OWN_OPT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_deriv_trd"] = set(
        match_doc_tok_spans(
            RE_EQ_DERIV_TRD, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_trd_ctx"] = set(
        match_doc_tok_spans(
            RE_EQ_TRD_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_warr_word"] = set(
        match_doc_tok_spans(
            RE_EQ_WARR_WORD, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_acct_deriv"] = set(
        match_doc_tok_spans(
            RE_EQ_ACCT_DERIV, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_warr_past_fence"] = set(
        match_doc_tok_spans(
            RE_EQ_WARR_PAST_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_warr_out"] = set(
        match_doc_tok_spans(
            RE_EQ_WARR_OUT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_warr_liab"] = set(
        match_doc_tok_spans(
            RE_EQ_WARR_LIAB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_swap_phrase"] = set(
        match_doc_tok_spans(
            RE_EQ_SWAP_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_fwd_repurch"] = set(
        match_doc_tok_spans(
            RE_EQ_FWD_REPURCH, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_indexed_annuity"] = set(
        match_doc_tok_spans(
            RE_EQ_INDEXED_ANNUITY, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_indexed_inst"] = set(
        match_doc_tok_spans(
            RE_EQ_INDEXED_HEDGE_INST, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_trs_vie_ctx"] = set(
        match_doc_tok_spans(
            RE_EQ_TRS_VIE_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_trs_vie_fence"] = set(
        match_doc_tok_spans(
            RE_EQ_TRS_VIE_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_prepaid_fwd"] = set(
        match_doc_tok_spans(
            RE_EQ_PREPAID_FWD, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_prepaid_ctx"] = set(
        match_doc_tok_spans(
            RE_EQ_PREPAID_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_prepaid_comm_fence"] = set(
        match_doc_tok_spans(
            RE_EQ_PREPAID_COMM_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_cc"] = set(
        match_doc_tok_spans(
            RE_EQ_CAPPED_CALL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_deriv_acct"] = set(
        match_doc_tok_spans(
            RE_EQ_DERIV_ACCT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["eq_class_equity"] = set(
        match_doc_tok_spans(
            RE_EQ_CLASS_EQUITY, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )

    para_yr_spans = build_para_year_inherited_spans(
        sent_meta,
        doc_sets_mut["year_anchor"],
        doc_sets_mut["fut_yr"],
        doc_sets_mut["nonzero_cell"],
        doc_sets_mut["prior_year_only"],
    )
    doc_sets_mut["para_yr"] = set(para_yr_spans)
    doc_sets_mut["para_yr_strict"] = set(
        build_para_year_inherited_spans(
            sent_meta,
            doc_sets_mut["year_anchor"],
            (),
            (),
            doc_sets_mut["prior_year_only"],
        )
    )
    para_yr_sent_idxs = set()
    for _, sp_st, _ in para_yr_spans:
        pos = bisect_right(sent_starts, sp_st) - 1
        if pos >= 0:
            para_yr_sent_idxs.add(sent_idxs[pos])

    sent_prov = build_sentence_provenance(sents)
    doc_sets = ValidatedSlotSets({k: frozenset(v) for k, v in doc_sets_mut.items()})
    kept: list[tuple] = []
    for form in EQ_FORMS:
        if not (era_norm in form.eras or era in form.eras):
            continue
        res = evaluate_chain(
            form.chain, {ss.name: doc_sets[ss.name] for ss in form.chain.slot_sets}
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
                "lifecycle": lifecycle_bucket_for_state(form.chain.target_state.value),
                "burden_elevated": sec in ("ITEM_1A", "ITEM_7A"),
            }
            kept.append(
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

    kept = classify_eq_document(kept, tbl_res, sents, fy)
    return doc_id, kept, tbl_res


UNANCHORED_EQ_FORMS = frozenset(
    {
        "eq_subj_verb_hedge",
        "eq_passive_verb_hedge",
        "eq_concrete_verb_hedge",
    }
)


def classify_eq_document(
    kept: list[tuple],
    tbl_res: dict[str, int],
    sents: list[str],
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
    gmap = {}
    with (REPO_ROOT / "register" / "knowns.csv").open() as f:
        for row in csv.DictReader(f):
            if row["risk_class"] == "eq" and row["state"] in (
                "ACTIVE_YE",
                "EXITED_YE",
                "INACTIVE",
            ):
                k = (int(row["cik"]), int(row["fiscal_year"]))
                if k not in gmap or row["state"] == "ACTIVE_YE":
                    gmap[k] = row["state"]

    t0 = time.time()
    prov_by_doc = {}
    tbl_map = {}
    with ProcessPoolExecutor(max_workers=2) as pool:
        for doc_id, hits, tres in pool.map(eval_doc_eq, recs, chunksize=32):
            prov_by_doc[doc_id] = hits
            tbl_map[doc_id] = tres
    print(f"EQ Pure ChainSpec finished n={len(recs)} in {time.time() - t0:.1f}s")

    metrics = {}
    for split_name, filt in [
        ("ALL", lambda r: True),
        ("DEV", lambda r: int(r["cik"]) % 2 == 0),
        ("OOS", lambda r: int(r["cik"]) % 2 == 1),
    ]:
        for label in ("pure_chainspec",):
            tp = fp = fn = fp_in = fp_ex = 0
            for r in recs:
                if not filt(r):
                    continue
                st = gmap.get((int(r["cik"]), int(r["fy"])))
                if st is None:
                    continue
                y_true = 1 if st == "ACTIVE_YE" else 0
                hits = prov_by_doc[r["doc_id"]]
                tres = tbl_map[r["doc_id"]]
                act_sents = {
                    s_idx
                    for _, tstate, s_idx, _, _, _ in hits
                    if tstate == TargetState.ACTIVE_YE.value
                }
                ds = len(act_sents)
                tbl_pos = tres["pos_nz"] > 0
                pred = tbl_pos or (ds >= 1)
                if y_true == 1 and pred:
                    tp += 1
                elif y_true == 0 and pred:
                    fp += 1
                    if st == "EXITED_YE":
                        fp_ex += 1
                    else:
                        fp_in += 1
                elif y_true == 1 and not pred:
                    fn += 1
            p = tp / (tp + fp) if (tp + fp) else 0.0
            rec_m = tp / (tp + fn) if (tp + fn) else 0.0
            f1 = 2 * p * rec_m / (p + rec_m) if (p + rec_m) else 0.0
            key = label if split_name == "ALL" else f"{label}_{split_name}"
            metrics[key] = {"TP": tp, "FP": fp, "FN": fn, "P": p, "R": rec_m, "F1": f1}
            print(
                f"  EQ [{key:14s}]: TP={tp:4d} FP={fp:3d} FN={fn:3d} | P={p:.4f} R={rec_m:.4f} F1={f1:.4f} (fp_in={fp_in}, fp_ex={fp_ex})"
            )
    return metrics


if __name__ == "__main__":
    cp = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    evaluate_corpus(cp)
