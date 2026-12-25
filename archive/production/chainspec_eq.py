"""EQ Pure ChainSpec Compiler & Evaluator (modular ClassSpec,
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
        local_near_fence(SlotRef("ap_eq_trs"), SlotRef("other_rc_fence"), 4),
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
        )
    )

    return tuple(forms)


EQ_FORMS = build_eq_forms()

RE_EQ_TRS_CTX = compile_phrase(
    r"\b(?:common\s+stock|share\s+price|equity\s+securities|equity\s+index|deferred\s+compensation|share\s+repurchase|"
    r"equity\s+investments?|seed\s+capital|foreign\s+equity|equity\s+exposure|equity\s+markets?|equity\s+linked|stock\s+price|common\s+shares?|class\s+[a-z]\s+shares?)\b"
)
RE_WARR_REMEAS_CTX = compile_phrase(
    r"\b(?:fair\s+value|remeasured|level\s*3|mark[\s-]+to[\s-]+market|derivative\s+liabilit)\b"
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
RE_OTHER_RC_FENCE = compile_phrase(
    r"\b(?:interest[\s-]+rate|foreign\s+(?:currency|exchange)|currency\s+(?:swap|forward)|"
    r"commodity|natural\s+gas|crude\s+oil|credit\s+default|credit\s+derivative|rmbs|cmbs|cds\s+on)\b"
)
RE_POS_DIR = compile_phrase(r"\b(?:long|short)\b")
