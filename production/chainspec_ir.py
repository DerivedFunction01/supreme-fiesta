"""IR Pure ChainSpec Compiler & Evaluator (modular ClassSpec,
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
    "ir_core_swap_near_rate": {
        "justification": "Anchored to interest rate / swap contract + {fy} within <=8 tokens; required for standard IR disclosure recall.",
        "dev_delta_f1": 0.0412,
    },
    "ir_core_cap_floor_collar": {
        "justification": "Anchored to interest rate cap/floor/collar instrument + {fy} with non-derivative fence.",
        "dev_delta_f1": 0.0135,
    },
}


REPO_ROOT = RootPaths.discover().root
CACHE_DIR = Path(
    os.environ.get("DERIVATIVE_USER_CORPUS_CACHE_DIR")
    or REPO_ROOT / "var" / "corpus-cache"
)

# Strict IR anchor phrases grounded in generator2 (zero bare 'interest rate', 'swap agreement', or 'rate lock')
IR_STRICT_APS = frozenset(
    {
        "interest rate swap",
        "interest rate cap",
        "interest rate collar",
        "interest rate floor",
        "interest rate swaption",
        "interest rate lock",
        "interest rate commitment",
        "treasury lock",
        "forward rate agreement",
        "interest rate futures",
        "treasury futures",
        "interest rate protection",
        "interest rate derivative",
    }
)

IR_CORES = (
    "swap",
    "cap",
    "collar",
    "floor",
    "swaption",
    "lock",
    "commitment",
    "forward",
    "agreement",
    "futures",
    "contract",
    "protection",
    "derivative",
    "instrument",
)


def _wrap_active_with_local_fences(
    form: DerivedClassForm,
    extra_fences: tuple[str, ...] = ("ir_class_fence",),
    extra_sent_fences: tuple[str, ...] = (),
) -> DerivedClassForm:
    root, fsets = build_fenced_sentence_root(
        form.chain.root,
        extra_fence_slots=extra_fences,
        fence_window=15,
        extra_sent_fence_slots=extra_sent_fences,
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


def build_ir_forms() -> tuple[DerivedClassForm, ...]:
    spec = ClassSpec("ir", "interest rate swap", "swap")
    base_forms = build_standard_class_forms(spec)
    forms: list[DerivedClassForm] = []
    for f in base_forms:
        if f.chain.target_state == TargetState.ACTIVE_YE:
            sf = (
                ("ir_tbl_leadin_sent",)
                if f.form_id == "ir_list_bridge_notional"
                else ()
            )
            forms.append(_wrap_active_with_local_fences(f, extra_sent_fences=sf))
        else:
            forms.append(f)

    # 1. Modular OrderedJoin subj -> verb -> class_anchor + core + hedge_purpose
    leaf_sv = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "hedge", 8)),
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
                (6, 12, 18),
            ),
            OrderedJoin(
                (
                    SlotRef("subject"),
                    SlotRef("verb"),
                    SlotRef("hedge_purpose"),
                    SlotRef("class_anchor"),
                ),
                (6, 12, 18),
            ),
        ),
        OrderedJoin(
            (
                SlotRef("hedge_purpose"),
                SlotRef("subject"),
                SlotRef("verb"),
                SlotRef("class_anchor"),
            ),
            (12, 6, 12),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_subj_verb_hedge",
            risk_class="ir",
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
            extra_fence_slots=("ir_class_fence",),
        )
    )

    # 2. Modular OrderedJoin future-year maturity form
    leaf_fy = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "maturing", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_fy)
    base_fy = OrderedJoin((SlotRef("class_anchor"), SlotRef("fut_yr")), (25,))
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_fut_yr_maturity",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="fut_yr_maturity",
            leaf=leaf_fy,
            base_expr=base_fy,
            base_slots=[phrase_slot("class_anchor"), word_slot("fut_yr")],
            extra_fence_slots=("ir_class_fence",),
        )
    )

    # 3. Cross-currency swap with IR context bound inside ChainSpec via OrderedJoin
    leaf_cc = EFTSLeafIR(
        legs=(PhraseLeg("cross currency swap"), NearLeg("swap", "interest", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_cc)
    base_cc = Union(
        OrderedJoin((SlotRef("ap_cross_currency"), SlotRef("cc_ir_ctx")), (20,)),
        OrderedJoin(
            (SlotRef("verb"), SlotRef("ap_cross_currency"), SlotRef("cc_ir_ctx")),
            (15, 20),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_cross_currency_ctx",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="cross_currency_ir",
            leaf=leaf_cc,
            base_expr=base_cc,
            base_slots=[
                phrase_slot("ap_cross_currency"),
                phrase_slot("cc_ir_ctx"),
                word_slot("verb"),
            ],
            extra_fence_slots=("ir_class_fence",),
        )
    )

    # 4. Modular passive/post-anchor verb + hedge_purpose form
    leaf_pv = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "used", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_pv)
    base_pv = NearJoin(
        OrderedJoin(
            (SlotRef("class_anchor"), SlotRef("verb"), SlotRef("hedge_purpose")),
            (8, 14),
        ),
        SlotRef("core_head"),
        0,
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_passive_verb_hedge",
            risk_class="ir",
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
            extra_fence_slots=("ir_class_fence",),
        )
    )

    # 5. Modular OrderedJoin fair-value / carrying-amount position form (expanded word orders)
    leaf_fv = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "carrying", 8)),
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
                            SlotRef("year_anchor"),
                            SlotRef("class_anchor"),
                        ),
                        (15, 20),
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
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_fair_value_position",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="fair_value_position",
            leaf=leaf_fv,
            base_expr=base_fv,
            base_slots=[
                phrase_slot("class_anchor"),
                phrase_slot("fair_value_pos"),
                word_slot("nonzero_cell"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("ir_class_fence",),
        )
    )

    # 6. Concrete-verb hedge (without RE_SUBJECT bottleneck)
    leaf_cv = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "entered", 8)),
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
            (10, 14),
        ),
        OrderedJoin(
            (
                SlotRef("hedge_purpose"),
                SlotRef("concrete_verb"),
                SlotRef("class_anchor"),
            ),
            (12, 12),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_concrete_verb_hedge",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="concrete_verb_hedge",
            leaf=leaf_cv,
            base_expr=base_cv,
            base_slots=[
                word_slot("concrete_verb"),
                phrase_slot("class_anchor"),
                phrase_slot("hedge_purpose"),
            ],
            extra_fence_slots=("ir_class_fence",),
        )
    )

    # 7. Designated-as hedge
    leaf_des = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "designated", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_des)
    base_des = Difference(
        OrderedJoin(
            (
                SlotRef("class_anchor"),
                SlotRef("designate_verb"),
                SlotRef("hedge_purpose"),
            ),
            (10, 12),
        ),
        _same_sent_near(SlotRef("class_anchor"), SlotRef("neg_op"), 8),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_designated_hedge",
            risk_class="ir",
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
            extra_fence_slots=("ir_class_fence",),
        )
    )

    # 8. Rate-leg structural binding (pay-fixed / receive-fixed / fixed-to-floating)
    leaf_rl = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "fixed", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_rl)
    base_rl = Union(
        OrderedJoin((SlotRef("class_anchor"), SlotRef("rate_leg")), (12,)),
        OrderedJoin((SlotRef("rate_leg"), SlotRef("class_anchor")), (12,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_rate_leg_bind",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="rate_leg_bind",
            leaf=leaf_rl,
            base_expr=base_rl,
            base_slots=[phrase_slot("class_anchor"), phrase_slot("rate_leg")],
            extra_fence_slots=("ir_class_fence",),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_ls = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "positions", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_ls)
    base_ls = Union(
        OrderedJoin(
            (SlotRef("pos_dir"), SlotRef("ir_pos_noun"), SlotRef("class_anchor")),
            (4, 10),
        ),
        OrderedJoin(
            (SlotRef("pos_dir"), SlotRef("class_anchor"), SlotRef("ir_pos_noun")),
            (10, 4),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_long_short_position",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="long_short_position",
            leaf=leaf_ls,
            base_expr=base_ls,
            base_slots=[
                word_slot("pos_dir"),
                word_slot("ir_pos_noun"),
                phrase_slot("class_anchor"),
            ],
            extra_fence_slots=("ir_class_fence",),
        )
    )

    # 10. Era-refined pre133 bare swap agreement + rate_leg bound to para_yr
    leaf_pre_rl = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "fixed", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_pre_rl)
    base_pre_rl = Within(
        OrderedJoin((SlotRef("ir_bare_swap_ap"), SlotRef("rate_leg")), (12,)),
        SlotRef("para_yr"),
    )
    forms.append(
        _wrap_active_with_local_fences(
            DerivedClassForm(
                form_id="ir_pre133_swap_rate_leg",
                risk_class="ir",
                eras=("pre133",),
                prose_type="pre133_swap_rate_leg",
                leaf=leaf_pre_rl,
                chain=ChainSpec(
                    target_state=TargetState.ACTIVE_YE,
                    slot_sets=(
                        phrase_slot("ir_bare_swap_ap"),
                        phrase_slot("rate_leg"),
                        word_slot("para_yr"),
                    ),
                    root=base_pre_rl,
                ),
            ),
            extra_fences=("ir_class_fence", "cross_ir_fence"),
        )
    )

    # 11. Clean IR position phrases (impact of swap agreements / covered by / accounts for / term loan and IR swap)
    leaf_pos_ph = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "covered", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_pos_ph)
    forms.append(
        _wrap_active_with_local_fences(
            DerivedClassForm(
                form_id="ir_position_phrase",
                risk_class="ir",
                eras=spec.default_eras,
                prose_type="ir_position_phrase",
                leaf=leaf_pos_ph,
                chain=ChainSpec(
                    target_state=TargetState.ACTIVE_YE,
                    slot_sets=(phrase_slot("ir_pos_phrase"),),
                    root=SlotRef("ir_pos_phrase"),
                ),
            ),
            extra_fences=("ir_class_fence", "cross_ir_fence"),
        )
    )

    leaf_cov = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "covered", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_cov)
    forms.append(
        _wrap_active_with_local_fences(
            DerivedClassForm(
                form_id="ir_covered_by_yr",
                risk_class="ir",
                eras=spec.default_eras,
                prose_type="covered_by_yr",
                leaf=leaf_cov,
                chain=ChainSpec(
                    target_state=TargetState.ACTIVE_YE,
                    slot_sets=(
                        phrase_slot("ir_cov_prep"),
                        phrase_slot("ir_scc"),
                        word_slot("year_anchor"),
                    ),
                    root=Union(
                        OrderedJoin(
                            (
                                SlotRef("year_anchor"),
                                SlotRef("ir_cov_prep"),
                                SlotRef("ir_scc"),
                            ),
                            (25, 8),
                        ),
                        OrderedJoin(
                            (
                                SlotRef("ir_cov_prep"),
                                SlotRef("ir_scc"),
                                SlotRef("year_anchor"),
                            ),
                            (8, 25),
                        ),
                    ),
                ),
            ),
            extra_fences=("ir_class_fence", "cross_ir_fence"),
        )
    )

    leaf_ot = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "other", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_ot)
    forms.append(
        DerivedClassForm(
            form_id="ir_other_than_swap_yr",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="other_than_swap_yr",
            leaf=leaf_ot,
            chain=ChainSpec(
                target_state=TargetState.ACTIVE_YE,
                slot_sets=(
                    phrase_slot("ir_other_than_phrase"),
                    word_slot("year_anchor"),
                    phrase_slot("modal_fence"),
                    phrase_slot("exit_fence"),
                    phrase_slot("ir_class_fence"),
                    phrase_slot("cross_ir_fence"),
                    word_slot("sentences"),
                ),
                root=Within(
                    Difference(
                        Union(
                            OrderedJoin(
                                (
                                    SlotRef("year_anchor"),
                                    SlotRef("ir_other_than_phrase"),
                                ),
                                (25,),
                            ),
                            OrderedJoin(
                                (
                                    SlotRef("ir_other_than_phrase"),
                                    SlotRef("year_anchor"),
                                ),
                                (25,),
                            ),
                        ),
                        _same_sent_near(
                            Union(
                                OrderedJoin(
                                    (
                                        SlotRef("year_anchor"),
                                        SlotRef("ir_other_than_phrase"),
                                    ),
                                    (25,),
                                ),
                                OrderedJoin(
                                    (
                                        SlotRef("ir_other_than_phrase"),
                                        SlotRef("year_anchor"),
                                    ),
                                    (25,),
                                ),
                            ),
                            Union(
                                SlotRef("modal_fence"),
                                Union(
                                    SlotRef("exit_fence"),
                                    Union(
                                        SlotRef("ir_class_fence"),
                                        SlotRef("cross_ir_fence"),
                                    ),
                                ),
                            ),
                            8,
                        ),
                    ),
                    SlotRef("sentences"),
                ),
            ),
        )
    )

    leaf_lib = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "libor", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_lib)
    forms.append(
        _wrap_active_with_local_fences(
            DerivedClassForm(
                form_id="ir_swap_libor_yr",
                risk_class="ir",
                eras=spec.default_eras,
                prose_type="swap_libor_yr",
                leaf=leaf_lib,
                chain=ChainSpec(
                    target_state=TargetState.ACTIVE_YE,
                    slot_sets=(
                        phrase_slot("ir_ent_swap_agr"),
                        phrase_slot("ir_rate_bench"),
                        word_slot("year_anchor"),
                    ),
                    root=Union(
                        OrderedJoin(
                            (
                                SlotRef("year_anchor"),
                                SlotRef("ir_ent_swap_agr"),
                                SlotRef("ir_rate_bench"),
                            ),
                            (25, 12),
                        ),
                        OrderedJoin(
                            (
                                SlotRef("ir_ent_swap_agr"),
                                SlotRef("ir_rate_bench"),
                                SlotRef("year_anchor"),
                            ),
                            (12, 25),
                        ),
                    ),
                ),
            ),
            extra_fences=("ir_class_fence", "cross_ir_fence"),
        )
    )

    leaf_use_pm2 = EFTSLeafIR(
        legs=(),
        or_series=(
            "interest rate swap",
            "interest rate cap",
            "interest rate collar",
            "interest rate floor",
            "interest rate derivative",
            "interest rate hedge",
            "interest rate lock",
            "interest rate protection",
        ),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_use_pm2)
    base_use_pm2 = Within(
        Union(
            OrderedJoin(
                (
                    SlotRef("use_pres"),
                    SlotRef("class_anchor"),
                    SlotRef("hedge_purpose"),
                ),
                (12, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("hedge_purpose"),
                    SlotRef("use_pres"),
                    SlotRef("class_anchor"),
                ),
                (15, 12),
            ),
        ),
        SlotRef("pm2_yr"),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_use_pm2",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="use_pm2",
            leaf=leaf_use_pm2,
            base_expr=base_use_pm2,
            base_slots=[
                word_slot("use_pres"),
                phrase_slot("class_anchor"),
                phrase_slot("hedge_purpose"),
                sent_slot("pm2_yr"),
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    base_ir_ent = Within(
        Union(
            OrderedJoin(
                (
                    SlotRef("ir_enter_use"),
                    SlotRef("class_anchor"),
                    SlotRef("hedge_purpose"),
                ),
                (12, 20),
            ),
            OrderedJoin(
                (
                    SlotRef("hedge_purpose"),
                    SlotRef("ir_enter_use"),
                    SlotRef("class_anchor"),
                ),
                (18, 12),
            ),
        ),
        SlotRef("pm2_yr"),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_enters_into_hedge",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="enters_into_hedge",
            leaf=leaf_use_pm2,
            base_expr=base_ir_ent,
            base_slots=[
                phrase_slot("ir_enter_use"),
                phrase_slot("class_anchor"),
                phrase_slot("hedge_purpose"),
                sent_slot("pm2_yr"),
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_pm2_pos = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "fair", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_pm2_pos)
    base_pm2_pos = Within(
        Union(
            OrderedJoin(
                (SlotRef("class_anchor"), SlotRef("pm2_pos"), SlotRef("dollar_scale")),
                (20, 15),
            ),
            Union(
                OrderedJoin(
                    (
                        SlotRef("pm2_pos"),
                        SlotRef("class_anchor"),
                        SlotRef("dollar_scale"),
                    ),
                    (20, 15),
                ),
                OrderedJoin(
                    (
                        SlotRef("class_anchor"),
                        SlotRef("dollar_scale"),
                        SlotRef("pm2_pos"),
                    ),
                    (15, 15),
                ),
            ),
        ),
        SlotRef("pm2_yr"),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_pm2_pos_scale",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="pm2_pos_scale",
            leaf=leaf_pm2_pos,
            base_expr=base_pm2_pos,
            base_slots=[
                phrase_slot("class_anchor"),
                phrase_slot("pm2_pos"),
                word_slot("dollar_scale"),
                sent_slot("pm2_yr"),
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_so_pm2 = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "outstanding", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_so_pm2)
    base_so_pm2 = Within(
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
            form_id="ir_scale_outst_pm2",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="scale_outst_pm2",
            leaf=leaf_so_pm2,
            base_expr=base_so_pm2,
            base_slots=[
                phrase_slot("class_anchor"),
                word_slot("dollar_scale"),
                word_slot("anchor_state"),
                sent_slot("pm2_yr"),
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_pay_rec = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("fixed", "rate", 6)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_pay_rec)
    base_pay_rec = OrderedJoin(
        (SlotRef("class_anchor"), SlotRef("ir_pay_leg"), SlotRef("ir_rec_leg")),
        (22, 18),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_pay_rec_leg",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="pay_rec_leg",
            leaf=leaf_pay_rec,
            base_expr=base_pay_rec,
            base_slots=[
                phrase_slot("class_anchor"),
                phrase_slot("ir_pay_leg"),
                phrase_slot("ir_rec_leg"),
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_conv_pm2 = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("converted", "rate", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_conv_pm2)
    base_conv_pm2 = Within(
        OrderedJoin((SlotRef("ir_conv_rate"), SlotRef("class_anchor")), (15,)),
        SlotRef("pm2_yr"),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_conv_rate_pm2",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="conv_rate_pm2",
            leaf=leaf_conv_pm2,
            base_expr=base_conv_pm2,
            base_slots=[
                phrase_slot("ir_conv_rate"),
                phrase_slot("class_anchor"),
                sent_slot("pm2_yr"),
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_irlc = EFTSLeafIR(
        legs=(
            PhraseLeg("interest rate lock commitments"),
            NearLeg("lock", "commitments", 8),
        ),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_irlc)
    base_irlc = Union(
        OrderedJoin(
            (
                SlotRef("ir_irlc_phrase"),
                SlotRef("ir_pos_fv_not"),
                SlotRef("year_anchor"),
            ),
            (20, 20),
        ),
        OrderedJoin(
            (
                SlotRef("year_anchor"),
                SlotRef("ir_irlc_phrase"),
                SlotRef("ir_pos_fv_not"),
            ),
            (20, 20),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_irlc_yr",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="irlc_yr",
            leaf=leaf_irlc,
            base_expr=base_irlc,
            base_slots=[
                phrase_slot("ir_irlc_phrase"),
                phrase_slot("ir_pos_fv_not"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("ir_class_fence",),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_ir_fx = EFTSLeafIR(
        legs=(PhraseLeg("foreign currency"), NearLeg("rate", "currency", 6)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_ir_fx)
    base_ir_fx = Union(
        OrderedJoin((SlotRef("ir_and_fx_phrase"), SlotRef("year_anchor")), (25,)),
        OrderedJoin((SlotRef("year_anchor"), SlotRef("ir_and_fx_phrase")), (25,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_and_fx_yr",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="ir_and_fx_yr",
            leaf=leaf_ir_fx,
            base_expr=base_ir_fx,
            base_slots=[phrase_slot("ir_and_fx_phrase"), word_slot("year_anchor")],
            extra_fence_slots=("ir_class_fence",),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_ir_sb = EFTSLeafIR(
        legs=(PhraseLeg("swap agreements"), NearLeg("swap", "libor", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_ir_sb)
    base_ir_sb = Union(
        OrderedJoin(
            (SlotRef("ir_swap_gen"), SlotRef("ir_rate_bench"), SlotRef("year_anchor")),
            (20, 20),
        ),
        OrderedJoin(
            (SlotRef("year_anchor"), SlotRef("ir_swap_gen"), SlotRef("ir_rate_bench")),
            (20, 20),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_swap_bench_yr",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="swap_bench_yr",
            leaf=leaf_ir_sb,
            base_expr=base_ir_sb,
            base_slots=[
                phrase_slot("ir_swap_gen"),
                word_slot("ir_rate_bench"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("ir_class_fence",),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_ir_trd = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("trading", "swap", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_ir_trd)
    base_ir_trd = Union(
        OrderedJoin(
            (
                SlotRef("ir_trading_ctx"),
                SlotRef("class_anchor"),
                SlotRef("year_anchor"),
            ),
            (20, 20),
        ),
        OrderedJoin(
            (
                SlotRef("year_anchor"),
                SlotRef("ir_trading_ctx"),
                SlotRef("class_anchor"),
            ),
            (20, 20),
        ),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_trading_yr",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="trading_yr",
            leaf=leaf_ir_trd,
            base_expr=base_ir_trd,
            base_slots=[
                phrase_slot("ir_trading_ctx"),
                phrase_slot("class_anchor"),
                word_slot("year_anchor"),
            ],
            extra_fence_slots=("ir_class_fence",),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    leaf_ir_prot = EFTSLeafIR(
        legs=(
            PhraseLeg("interest rate protection"),
            NearLeg("protection", "agreements", 6),
        ),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_ir_prot)
    base_ir_prot = Union(
        OrderedJoin((SlotRef("ir_prot_phrase"), SlotRef("year_anchor")), (25,)),
        OrderedJoin((SlotRef("year_anchor"), SlotRef("ir_prot_phrase")), (25,)),
    )
    forms.extend(
        build_custom_multi_state_forms(
            form_id="ir_prot_yr",
            risk_class="ir",
            eras=spec.default_eras,
            prose_type="prot_yr",
            leaf=leaf_ir_prot,
            base_expr=base_ir_prot,
            base_slots=[phrase_slot("ir_prot_phrase"), word_slot("year_anchor")],
            extra_fence_slots=("ir_class_fence",),
            extra_sent_fence_slots=("sent_modal_fence",),
        )
    )

    return tuple(forms)


IR_FORMS = build_ir_forms()

RE_IR_COV_PREP = compile_phrase(
    r"\b(?:covered|hedged|swapped|converted)\s+(?:by|through|via|into)\b"
)
RE_IR_SCC = compile_phrase(r"\binterest\s+rate\s+(?:swap|cap|collar)s?\b")
RE_IR_OTHER_THAN_PHRASE = compile_phrase(
    r"\bother\s+than\s+(?:the\s+|an?\s+)?interest\s+rate\s+(?:swap|cap|collar)\b"
)
RE_IR_ENT_SWAP_AGR = compile_phrase(
    r"\bentered\s+into\s+(?:a\s+|an\s+)?swap\s+agreements?\b"
)
RE_IR_RATE_BENCH = compile_phrase(r"\b(?:libor|sofr|euribor|prime\s+rate)\b")
RE_IR_AP = compile_phrase(
    r"\b(?:"
    + "|".join(r"[\s-]+".join(w for w in ap.split()) + r"s?" for ap in IR_STRICT_APS)
    + r")\b"
)
RE_IR_CC_AP = compile_phrase(r"\bcross[\s-]+currency\s+(?:interest\s+rate\s+)?swaps?\b")
RE_IR_TBL_LEADIN = compile_phrase(
    r"\bthe\s+following\s+table\s+summarizes\s+our\s+hedging\s+instruments\b"
)
RE_IR_CC_CTX = compile_phrase(
    r"\b(?:interest\s+rate|pay[\s-]+fixed|receive[\s-]+fixed|fixed[\s-]+to[\s-]+float)\b"
)
RE_IR_CORE = compile_phrase(
    r"\b(?:"
    + "|".join(f"{c}s?" if c != "futures" else "futures" for c in IR_CORES)
    + r")\b"
)
RE_IR_VERB = compile_phrase(
    r"\b(?:us(?:e|es|ed|ing)|utiliz(?:e|es|ed|ing)|employ(?:s|ed)?|implement(?:s|ed)?|"
    r"hold(?:s)?|held|maintain(?:s|ed)?|enter(?:s|ed|ing)?|"
    r"initiated|established|in\s+place|purchas(?:e|ed)|sell|sold|execut(?:e|ed)|modif(?:y|ies|ied))\b"
)
RE_IR_HEDGE_PURPOSE = compile_phrase(
    r"\b(?:to\s+(?:(?:help\s+)?(?:hedge|mitigate|manage|reduce|minimize)|protect|limit|convert|lock\s+in|offset|modify|accomplish\s+(?:this|these)\s+objectives?)|"
    r"hedging|cash\s+flow\s+hedg|fair\s+value\s+hedg|economic\s+hedge|risk\s+management|"
    r"interest\s+(?:rate\s+)?(?:risk|exposure|fluctuations?|volatility)|"
    r"fixed\s+the\s+interest\s+rate|converts?\s+(?:fixed|floating|variable)|manage\s+(?:its|our)?\s*(?:interest\s+rate\s+)?(?:risk|exposure))\b"
)
RE_IR_NOTIONAL = compile_phrase(
    r"\b(?:notional|principal\s+amount|aggregate\s+notional)\b"
)
RE_IR_FV_POS = compile_phrase(
    r"\b(?:fair\s+value|carrying\s+(?:amount|value)|derivative\s+(?:assets?|liabilities))\b"
)
RE_IR_RATE_LEG = compile_phrase(
    r"\b(?:pay[\s-]+fixed|receive[\s-]+fixed|fixed[\s-]+to[\s-]+float(?:ing)?|float(?:ing)?[\s-]+to[\s-]+fixed|pay[\s-]+float(?:ing)?|receive[\s-]+float(?:ing)?)\b"
)
RE_IR_PAY_LEG = compile_phrase(
    r"\bpays?\s+(?:interest\s+at\s+)?(?:a\s+)?(?:fixed|variable|floating)\s+rate\b"
)
RE_IR_REC_LEG = compile_phrase(
    r"\breceives?\s+(?:a\s+)?(?:fixed|variable|floating)\s+rate\b"
)
RE_IR_CONV_RATE = compile_phrase(
    r"\bconverted\s+to\s+(?:fixed|variable|floating)[\s-]+rate\b"
)
RE_IR_DID_NOT_NEW = compile_phrase(
    r"\b(?:did\s+not\s+(?:terminate\s+or\s+enter\s+into|terminate|enter\s+into)\s+(?:any\s+)?new|relating\s+to\s+investment\s+securities)\b"
)
RE_IR_ENTER_USE = compile_phrase(r"\b(?:enters?\s+into|entered\s+into|use\s+of)\b")
RE_IR_IRLC = compile_phrase(r"\b(?:interest\s+rate\s+lock\s+commitments?|irlcs?)\b")
RE_IR_POS_FV_NOT = compile_phrase(
    r"\b(?:notional|fair\s+value|carrying\s+(?:amount|value)|million|thousand)\b"
)
RE_IR_AND_FX = compile_phrase(
    r"\binterest[\s-]+rate\s+and\s+(?:foreign\s+)?currency\s+(?:swap|forward|option|derivative)s?\b"
)
RE_IR_SWAP_GEN = compile_phrase(r"\bswap\s+(?:agreements?|contracts?)\b")
RE_IR_TRADING_CTX = compile_phrase(
    r"\btrading\s+(?:account(?:\s+purposes)?|purposes|portfolio|assets?|liabilities|activities)\b"
)
RE_IR_PROT_PHRASE = compile_phrase(r"\binterest[\s-]+rate\s+protection\s+agreements?\b")
RE_IR_EXIT_OVERRIDE = compile_phrase(
    r"\b(?:did\s+not\s+terminate|daily\s+mark[\s-]+to[\s-]+market\s+settlement|estimated\s+(?:net\s+)?amount\s+(?:that\s+)?(?:the\s+company|we|[a-z]+)\s+would\s+(?:have\s+to\s+)?(?:receive\s+or\s+)?pay\s+to\s+terminate|amount\s+at\s+which\s+it\s+could\s+be\s+settled)\b"
)
RE_POS_DIR = compile_phrase(r"\b(?:long|short)\b")
RE_IR_POS_NOUN = compile_phrase(r"\bpositions?\b")
RE_IR_BARE_SWAP_AP = compile_phrase(r"\bswap\s+agreements?\b")
RE_CROSS_IR_FENCE = compile_phrase(
    r"\b(?:foreign\s+(?:currency|exchange)|commodity|natural\s+gas|crude\s+oil|equity)\b"
)
RE_IR_POS_PHRASE = compile_phrase(
    r"\b(?:impact\s+of\s+(?:the\s+|interest[\s-]+rate\s+)?swap\s+agreements?|"
    r"covered\s+by\s+(?:an?\s+|the\s+)?interest[\s-]+rate\s+(?:swap|cap|collar)|"
    r"accounts?\s+for\s+(?:its|our|the)\s+interest[\s-]+rate\s+(?:swap|cap|collar|derivative)s?|"
    r"term\s+loan\s+and\s+interest[\s-]+rate\s+swap)\b"
)

RE_IR_CLASS_FENCE = compile_phrase(
    r"\b(?:insider\s+trading\s+policy|anti[\s-]hedging|effective\s+interest\s+rate|"
    r"stock[\s-]+based\s+compensation|employee\s+stock\s+option|equity[\s-]+classified|"
    r"risk[\s-]+free\s+interest\s+rates?|black[\s-]scholes|binomial\s+model|"
    r"discontinued\s+operations|intangible\s+asset\s+amortization|"
    r"reclassified\s+from\s+aoci|amortization\s+of\s+(?:loss|gain)|"
    r"consolidated\s+statements?\s+of\s+cash\s+flows|defined\s+benefit\s+plans?|pension\s+plans?|plan\s+assets|"
    r"commodity\s+swap|natural\s+gas|crude\s+oil|credit\s+default\s+swap|level\s+2\s+instruments|satisfied\s+(?:our|its)\s+obligations|"
    r"commitments?\s+to\s+fund\s+mortgage\s+loans?|subject\s+to\s+interest\s+rate\s+floors?|assumed\s+all\s+obligations\s+under|we\s+had\s+an\s+interest\s+rate\s+swap\s+in\s+place|prior\s+to\s+the\s+issuance\s+of|estimated\s+amount\s+that\s+(?:the\s+company|we)\s+would\s+receive\s+or\s+pay\s+to\s+terminate)\b"
)


def eval_doc_ir(rec: dict) -> tuple[str, list[tuple], dict[str, int]]:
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
    tbl_res = eval_table_blocks_for_class(tbl_blocks or [], doc_id, fy, "ir")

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
        "ir_class_fence",
        "ap_cross_currency",
        "cc_ir_ctx",
        "concrete_verb",
        "rate_leg",
        "pos_dir",
        "ir_pos_noun",
        "ir_bare_swap_ap",
        "cross_ir_fence",
        "ir_pos_phrase",
        "ir_tbl_leadin_sent",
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
    doc_sets_mut["ir_tbl_leadin_sent"] = {
        sp for s, sp, _ in sent_meta if RE_IR_TBL_LEADIN.search(s)
    }

    ap_spans = match_doc_tok_spans(
        RE_IR_AP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    cc_spans = match_doc_tok_spans(
        RE_IR_CC_AP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
    )
    doc_sets_mut["class_anchor"] = set(ap_spans)
    doc_sets_mut["class_instrument"] = set(ap_spans | cc_spans)
    doc_sets_mut["ap_cross_currency"] = set(cc_spans)
    doc_sets_mut["core_head"] = set(
        match_doc_tok_spans(RE_IR_CORE, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["notional"] = set(
        match_doc_tok_spans(
            RE_IR_NOTIONAL, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["fair_value_pos"] = set(
        match_doc_tok_spans(
            RE_IR_FV_POS, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["verb"] = set(
        match_doc_tok_spans(RE_IR_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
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
            RE_IR_HEDGE_PURPOSE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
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
    doc_sets_mut["ir_class_fence"] = set(
        match_doc_tok_spans(
            RE_IR_CLASS_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["cc_ir_ctx"] = set(
        match_doc_tok_spans(
            RE_IR_CC_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["concrete_verb"] = set(
        match_doc_tok_spans(
            RE_CONCRETE_VERB, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["rate_leg"] = set(
        match_doc_tok_spans(
            RE_IR_RATE_LEG, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["pos_dir"] = set(
        match_doc_tok_spans(RE_POS_DIR, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["ir_pos_noun"] = set(
        match_doc_tok_spans(
            RE_IR_POS_NOUN, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_bare_swap_ap"] = set(
        match_doc_tok_spans(
            RE_IR_BARE_SWAP_AP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["cross_ir_fence"] = set(
        match_doc_tok_spans(
            RE_CROSS_IR_FENCE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_pos_phrase"] = set(
        match_doc_tok_spans(
            RE_IR_POS_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_cov_prep"] = set(
        match_doc_tok_spans(
            RE_IR_COV_PREP, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_scc"] = set(
        match_doc_tok_spans(RE_IR_SCC, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["ir_other_than_phrase"] = set(
        match_doc_tok_spans(
            RE_IR_OTHER_THAN_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_ent_swap_agr"] = set(
        match_doc_tok_spans(
            RE_IR_ENT_SWAP_AGR, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_rate_bench"] = set(
        match_doc_tok_spans(
            RE_IR_RATE_BENCH, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_irlc_phrase"] = set(
        match_doc_tok_spans(RE_IR_IRLC, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["ir_pos_fv_not"] = set(
        match_doc_tok_spans(
            RE_IR_POS_FV_NOT, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_and_fx_phrase"] = set(
        match_doc_tok_spans(
            RE_IR_AND_FX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_swap_gen"] = set(
        match_doc_tok_spans(
            RE_IR_SWAP_GEN, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_trading_ctx"] = set(
        match_doc_tok_spans(
            RE_IR_TRADING_CTX, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_prot_phrase"] = set(
        match_doc_tok_spans(
            RE_IR_PROT_PHRASE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_enter_use"] = set(
        match_doc_tok_spans(
            RE_IR_ENTER_USE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["pm2_yr"] = set(
        build_pm2_year_inherited_spans(
            sent_meta, doc_sets_mut["year_anchor"], doc_sets_mut["prior_year_only"]
        )
    )
    doc_sets_mut["dollar_scale"] = set(
        match_doc_tok_spans(
            RE_DOLLAR_SCALE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["pm2_pos"] = set(
        match_doc_tok_spans(RE_PM2_POS, doc_text, tb_starts, tb_ends, doc_id, doc_lower)
    )
    doc_sets_mut["use_pres"] = set(
        match_doc_tok_spans(
            RE_USE_PRES, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_pay_leg"] = set(
        match_doc_tok_spans(
            RE_IR_PAY_LEG, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_rec_leg"] = set(
        match_doc_tok_spans(
            RE_IR_REC_LEG, doc_text, tb_starts, tb_ends, doc_id, doc_lower
        )
    )
    doc_sets_mut["ir_conv_rate"] = set(
        match_doc_tok_spans(
            RE_IR_CONV_RATE, doc_text, tb_starts, tb_ends, doc_id, doc_lower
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
    for form in IR_FORMS:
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

    kept = classify_ir_document(kept, tbl_res, sents, fy)
    return doc_id, kept, tbl_res


UNANCHORED_IR_FORMS = frozenset(
    {
        "ir_subj_verb_hedge",
        "ir_passive_verb_hedge",
        "ir_concrete_verb_hedge",
        "ir_designated_hedge",
        "ir_rate_leg_bind",
        "ir_long_short_position",
        "ir_cross_currency_ctx",
    }
)


def classify_ir_document(
    kept: list[tuple],
    tbl_res: dict[str, int],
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

    t0 = time.time()
    prov_by_doc = {}
    tbl_map = {}
    with ProcessPoolExecutor(max_workers=2) as pool:
        for doc_id, hits, tres in pool.map(eval_doc_ir, recs, chunksize=32):
            prov_by_doc[doc_id] = hits
            tbl_map[doc_id] = tres
    print(f"IR Pure ChainSpec finished n={len(recs)} in {time.time() - t0:.1f}s")

    g_ir = {}
    with (REPO_ROOT / "register" / "knowns.csv").open() as f:
        for row in csv.DictReader(f):
            if row["risk_class"] == "ir" and row["state"] in (
                "ACTIVE_YE",
                "EXITED_YE",
                "INACTIVE",
            ):
                k = (int(row["cik"]), int(row["fiscal_year"]))
                if k not in g_ir or row["state"] == "ACTIVE_YE":
                    g_ir[k] = row["state"]

    metrics = {}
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
                st = g_ir.get((int(r["cik"]), int(r["fy"])))
                if st is None:
                    continue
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
                if st == "ACTIVE_YE":
                    if pred:
                        tp += 1
                    else:
                        fn += 1
                elif pred:
                    fp += 1
            p = tp / (tp + fp) if (tp + fp) else 0.0
            rec_m = tp / (tp + fn) if (tp + fn) else 0.0
            f1 = 2 * p * rec_m / (p + rec_m) if (p + rec_m) else 0.0
            key = label if split_name == "ALL" else f"{label}_{split_name}"
            metrics[key] = {"TP": tp, "FP": fp, "FN": fn, "P": p, "R": rec_m, "F1": f1}
            print(
                f"  IR [{key:14s}]: TP={tp:4d} FP={fp:3d} FN={fn:3d} | P={p:.4f} R={rec_m:.4f} F1={f1:.4f}"
            )
    return metrics


if __name__ == "__main__":
    cp = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    evaluate_corpus(cp)
