"""IR Pure ChainSpec Compiler & Evaluator (modular ClassSpec,
OrderedJoin, multi-TargetState forms over the standard TargetStates,
local Difference fences only, one evaluation per document.
"""
from __future__ import annotations


from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Difference,
    NearJoin,
    OrderedJoin,
    SlotRef,
    TargetState,
    Union,
    Within,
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
) -> DerivedClassForm:
    root, fsets = build_fenced_root(
        form.chain.root,
        extra_fence_slots=extra_fences,
        fence_window=15,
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
            extra = (
                ("ir_class_fence", "ir_tbl_leadin")
                if f.form_id == "ir_list_bridge_notional"
                else ("ir_class_fence",)
            )
            forms.append(_wrap_active_with_local_fences(f, extra))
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
        local_near_fence(SlotRef("class_anchor"), SlotRef("neg_op"), 8),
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
                ),
                root=Difference(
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
                    local_near_fence(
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
    base_use_pm2 = Union(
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
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
        )
    )

    base_ir_ent = Union(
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
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
        )
    )

    leaf_pm2_pos = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "fair", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_pm2_pos)
    base_pm2_pos = Union(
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
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
        )
    )

    leaf_so_pm2 = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("swap", "outstanding", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_so_pm2)
    base_so_pm2 = Union(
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
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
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
        )
    )

    leaf_conv_pm2 = EFTSLeafIR(
        legs=(PhraseLeg("interest rate swap"), NearLeg("converted", "rate", 8)),
        lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
    )
    validate_leaf(leaf_conv_pm2)
    base_conv_pm2 = OrderedJoin((SlotRef("ir_conv_rate"), SlotRef("class_anchor")), (15,))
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
            ],
            extra_fence_slots=("ir_class_fence", "cross_ir_fence"),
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
        )
    )

    return tuple(forms)


IR_FORMS = build_ir_forms()

RE_IR_CC_CTX = compile_phrase(
    r"\b(?:interest\s+rate|pay[\s-]+fixed|receive[\s-]+fixed|fixed[\s-]+to[\s-]+float)\b"
)
RE_POS_DIR = compile_phrase(r"\b(?:long|short)\b")
