# Step-6 R1 dispositions — recurrence stock breadth, IR + FX

Findings first. 63 records added (IR 55 → 92, FX 50 → 76; loaded stock
686 → 749). On this lane's own run of the harness recurrence method
(IR/FX-weighted panel, 900 draws, seeds 20261206 + 30000 + i, `generate()`
fallback path as in the measurement): exact-sentence recurrence
0.434 → 0.413, masked recurrence 0.603 → 0.558, worst single sentence
292 documents → 105, masked worst 289 → 103. The three baseline
dominators are dissolved: the dedesignation AOCI sentence (292 docs, one
frame) now splits across five frames (67 / 56 / 45 / 75-fronted family),
the settlement-amortization sentence (286) across four (105 / 82 plus
the matched-issuance and recorded-in-OCI frames), and the nonoccurrence
pair (213 + 111) across four frames (88 / 59 / 48 / inverted). Residual
recurrence is dominated by legs outside this lane's two classes and by
slot-light attested frames named below; the fan-in re-measurement is
the verdict. Loaders + `validate_all()`: 749 records, zero findings.

Generation failures on the panel: 7 before, 8 after; all traced to two
pre-existing falsepos records with an unbound `notional` state field
(`falsepos/proximity/contextual:pnl_quant_chain`,
`falsepos/wrong-sense/cap:market_capitalization`) — the G-15 class,
outside this lane's files; the count shift is draw-path dependence, no
new record is implicated.

## Derivation rules applied

- R1 — span-preserving reframe of a standing record: clause-order
  inversion, sentence split or swap, voice change; slots, eras,
  realizes and grounds cloned from the standing record so the variant
  dilutes the same draw pool (same eligibility signature).
- R2 — sibling-frame transfer: a frame attested in a sibling scope's
  standing stock for the same content, re-grounded to this class.
- R3 — mined-frame carry: the mined passage's own construction where
  the stock carried only a re-expression (census/mined-templates-ir.md,
  census/mined-templates-fx.md).
- R4 — old2 frame carry: template lists on local-main
  (`defs/template_definitions.py`, `defs/ir_data.py`), reviewed
  extraction only.

Fixity discipline: paradigm verbs are slotted wherever the frame
inflects them; paradigm forms standing inside fixed text sit only in
SPECIMEN_LITERAL or TERM_OF_ART spans, mirroring the standing records'
own licenses. "Recognize" remains outside the paradigm inventory
(measurement Q5) and appears only inside licensed spans.

## Records added, by family

### ir/consequences (+15 → 21)

- cons_aoci_dedesig_fronted — R1 of cons_aoci_after_dedesignation
  (consequence clause fronted).
- cons_aoci_dedesig_remain — R1 (remain-in-AOCI lead).
- cons_aoci_dedesig_discontinued — R4, old2 discontinuation list
  ("For discontinued {hedge_type} hedges, …"), SPECIMEN_LITERAL carry.
- cons_aoci_dedesig_subject_led — R1 (subject-led active voice).
- cons_settlement_reclass_over_life — R1 of
  cons_settlement_amortization (reclassify paradigm in place of the
  fixed amortization verb).
- cons_settlement_amort_fronted — R1 (period phrase fronted).
- cons_settlement_matched_issuance — R3, mined IR T18: the events
  record's matched-issuance frame plus the mined passage's
  amortization tail (tail span SPECIMEN_LITERAL).
- cons_settlement_recorded_oci — R2/R3 (recorded-in-OCI lead, mined
  T18 family).
- cons_reclass_nonoccurrence_inverted — R1 of
  cons_reclass_nonoccurrence (conditional clause inverted).
- cons_reclass_no_longer_probable — R4, old2 discontinuation list
  (no-longer-probable frame). Slot-light by attestation; see Notes.
- cons_reclass_fails_to_occur — R4, old2 discontinuation list
  (fails-to-occur frame).
- cons_nondesignated_semicolon — R1/R3 (semicolon-joined frame).
- cons_oci_mechanics_policy_form — R4, old2 accounting-policy list,
  fas133 only (policy-form lead segment SPECIMEN_LITERAL).
- cons_ineffectiveness_immediate — R4, old2 ineffectiveness list.
  Slot-free by attestation; see Notes.
- cons_ineffectiveness_portion_calc — R4, old2 ineffectiveness list
  (calculated-portion frame).

### fx/consequences (+9 → 15)

- fx_cons_aoci_balance_recorded — R1 of fx_cons_aoci_balance
  (recorded-in lead).
- fx_cons_aoci_balance_deferred — R1 (deferred lead).
- fx_cons_aoci_balance_initially — R1 (initially-recognized frame).
- fx_cons_aoci_reclass_passive — R1 of fx_cons_aoci_reclass.
- fx_cons_aoci_reclass_amount_led — R1 (amount-led).
- fx_cons_ineffectiveness_assessment — R4, old2 ineffectiveness list.
- fx_cons_ineffectiveness_identified — R4, old2 ineffectiveness list
  (SPECIMEN_LITERAL carry).
- fx_cons_aoci_residue_runoff — R2, the gen/residue runoff frame
  re-grounded to FX (first-kill residue discipline unchanged).
- fx_cons_earnings_offset_fronted — R1 (offset clause fronted).

### ir/positions (+12 → 32)

- pos_pay_fixed_split — R1 of pos_pay_fixed_counterparty (sentence
  split at the rate clause).
- pos_pay_fixed_rate_led — R1 (rate-led).
- pos_treasury_lock_swap_led — R1 of pos_treasury_lock_held
  (instrument-led).
- pos_treasury_lock_purpose_led — R1 (purpose clause fronted).
- pos_rate_lock_commitments_fronted — R1 of pos_rate_lock_commitments.
- pos_floor_sentence_swap — R1 of pos_floor_holding (sentence order
  swapped).
- pos_cf_hedge_designated_poss — R1 of pos_cf_hedge_designated
  (possessive-led; adds the possessive slot the source lacks).
- pos_cf_hedge_designated_active — R1 (active-voice designation).
- pos_fv_hedge_separately — R1 of the fair-value hedge position frame
  (separately-designated frame).
- pos_two_way_mix_reversed — R4, ir_data debt-strategy frames
  (pay/receive order reversed); pre2001/fas133 per attestation.
- pos_mix_strategy_utilizes — R4, ir_data strategy frames
  (utilizes frame); pre2001/fas133.
- pos_pay_fixed_conversion_reordered — R1 (conversion clauses
  reordered).

### fx/positions (+7 → 22)

- fx_pos_ccirs_framed_swap_led — R1 of fx_pos_ccirs_fixed_fixed_framed
  (swap-led). Grounds unchanged: the FX-side position frame carries
  no IR interest-rate grounds (R-B1 v3 respected — no fixed-to-fixed
  CCIRS record was added on IR grounds).
- fx_pos_ccirs_floating_split — R1 (floating-leg sentence split).
- fx_pos_ndf_outstanding_led — R1 (outstanding-led).
- fx_pos_futures_delivery_led — R3 (delivery-fronted frame).
- fx_pos_deal_contingent_outstanding_led — R1 (outstanding-led).
- fx_pos_not_designated_notional — R3, mined FX T16 family
  (notional-statement frame; designation tail licensed TERM_OF_ART
  exactly as the standing sibling record).
- fx_pos_designated_inverted — R1 (outstanding-at inversion;
  designation span TERM_OF_ART as in the standing record).

### ir/activity (+3 → 8)

- act_enter_time_trailing — R1 (time phrase trailing).
- act_enter_in_year — R1 (in-year frame).
- act_cap_purchase_trailing — R1 (trailing-clause frame).

### fx/activity (+4 → 11)

- fx_act_closeout_t11_frame — R3, mined FX T11: the close-out frame
  in the mined passage's own wording ("offsetting purchase contract"
  span SPECIMEN_LITERAL).
- fx_act_closeout_fronted — R1 of fx_act_offsetting_closeout.
- fx_act_enter_balances_first — R1 (balances clause first; spans
  mirror its standing record's licenses).
- fx_act_average_notional_trailing — R1 (average-notional trailing).

### ir/events (+2 → 8)

- evt_early_settlement_terminated — R3, mined IR T20 first
  alternation; the termination verb is a paradigm slot.
- evt_early_termination_loss_led — R1 (loss-led).

### fx/events (+1 → 7)

- fx_evt_terminated_none_led — R1 (none-terminated lead).

### ir/dedesignation (+2 → 5)

- ded_event_time_fronted — R1 of ded_event (time phrase fronted).
- ded_event_form_objective — R2 (the objective-form frame attested in
  the sibling designation stock).

### fx/dedesignation (+2 → 4)

- fx_dedesig_event_form — R2, the IR dedesignation form frame
  re-grounded to FX.
- fx_dedesig_partial — R2, the IR partial-dedesignation frame
  re-grounded to FX (R-B6: event flag only, no non-use implication).
  The FX dedesignation pool in fas133+ goes from 1 record to 3.

### ir/context (+3 → 7)

- ctx_mix_strategy_portfolio — R4, ir_data strategy frames
  (portfolio frame).
- ctx_mix_strategy_employs — R4, ir_data strategy frames (employs
  paradigm frame).
- ctx_mix_natural_hedge — R4/R3 (natural-hedge strategy frame).

### fx/context (+2 → 7)

- fx_ctx_valuation_bank_quotes — R3, mined FX T8 (slot-free literal
  carry, SPECIMEN_LITERAL, fas133).
- fx_ctx_valuation_dealer_quotes — R3, mined FX T18 (slot-free
  literal carry, SPECIMEN_LITERAL, offsetting_asu).

### fx/denials (+1 → 7)

- fx_den_none_open_receivables — R3, mined FX T10 (none-open denial
  over receivables/payables; R-B3 v2: a stated position, not a
  non-use claim).

## Notes and exhaustions

- FX dedesignation: the sources of record carry exactly one
  FX-specific dedesignation frame (the standing fx_dedesig_event).
  That stock is exhausted; the two additions are attested IR frames
  transferred under R2 rather than invented FX paraphrases.
- Slot-light attested frames: cons_ineffectiveness_immediate
  (slot-free) and cons_reclass_no_longer_probable (one paradigm slot)
  render near-identically per draw and now sit at 85 and 88 documents
  on this panel. That concentration is inherent to their attested
  form; diluting it further would require frames the sources do not
  attest, so it is named here instead of padded.
- CCIRS: no new IR-grounds CCIRS record was added. Under R-B1 v3 a
  fixed-to-fixed CCIRS grounds IR only when framed in interest-rate
  terms; the attested interest-rate-framed stock is the standing
  pair, and it is exhausted at this seat.
- Count pin: `generator2/tests/test_loaders.py` asserts 686 loaded
  records. The file is outside this lane's scope and was not edited;
  the pin moves to 749 at fan-in with the merged stock.
