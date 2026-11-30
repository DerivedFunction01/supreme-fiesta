# Termination NEAR tranche 2 — the generator-sourced closure forms (lane 10)

Owner direction 2026-11-30 (gold-variety programme; commission
entered at lane 13, 118be71): the termination family's EFTS test
completes in the three-leg form, and its second leg is the
generator's termination inventory counted at lane 02. Source of
record: lane 11's generator-inventory census
(`pricing/nonuse-near-smoke.md`, corrected at ba06618) over the
generator's `defs/common_data.py`
(acct-cik-scout2/main/old/old2/defs/): 30 entries, 29 distinct
forms, **28 entries absent** from the counted leaf set — the
correction lane 11 entered against its own first figure (29 of
30) stands as the census of record. "maturity" is the one genuine
presence; "end" is a substring artifact, not a leafed form.

## Authoring population and form decisions

The 29 distinct forms less "maturity" = 28 forms: 11 present-tense
verbs, 9 past verbs ("close out" deduplicated), 8 nouns. Of these,
**23 are single tokens** and are leafed here; **5 are multiword**
and cannot be NEAR operands in the standing form (a quoted operand
is a mechanism zero, `harvest/NEAR-COUNTS-REPORT.md`):

- "close out" — leafed once as a PHRASE leaf (phrase queries fire;
  the mechanism voids quoted operands of NEAR, not phrases):
  ("term.t2.gen_close_out_phrase", "gen", "phrase", "\"close out\"", "generator termination inventory (multiword form)", "evidence")
- "be settled", "be terminated" — their content tokens (settled,
  terminated) are leafed below; the auxiliary adds no token.
- "reach their expiration date" — its content token (expiration)
  is leafed below.

Each single-token form is paired, in tranche 1's decomposed
single-verb form, against four class anchors — swap (ir), cds
(cr), futures (cp), forward (fx; the eq forward surface shares the
token and separates at the stage) — plus a class-general pair
against "outstanding". 23 forms × 5 pairs = 115 pairs; **8 are
exact duplicates of tranche 1 leaves** (swap×{settled, matured,
terminated, unwound}, forward×settled, futures×settled,
cds×{terminated, matured}) and are not re-leafed — tranche 1's
leaves carry those pairs. **107 new NEAR leaves + 1 phrase leaf =
108 leaves in this tranche.** Width 10 throughout (tranche 1's
standing width). Tuple form follows `harvest/build_leaves.py`.

## The leaves

- ("term.t2.ir_swap_expire", "ir", "near", "swap NEAR(10) expire", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_expire", "cr", "near", "cds NEAR(10) expire", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_expire", "cp", "near", "futures NEAR(10) expire", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_expire", "fx", "near", "forward NEAR(10) expire", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_expire_outstanding", "gen", "near", "expire NEAR(10) outstanding", "generator termination inventory (present form), class-general pair", "evidence")
- ("term.t2.ir_swap_settle", "ir", "near", "swap NEAR(10) settle", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_settle", "cr", "near", "cds NEAR(10) settle", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_settle", "cp", "near", "futures NEAR(10) settle", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_settle", "fx", "near", "forward NEAR(10) settle", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_settle_outstanding", "gen", "near", "settle NEAR(10) outstanding", "generator termination inventory (present form), class-general pair", "evidence")
- ("term.t2.ir_swap_mature", "ir", "near", "swap NEAR(10) mature", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_mature", "cr", "near", "cds NEAR(10) mature", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_mature", "cp", "near", "futures NEAR(10) mature", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_mature", "fx", "near", "forward NEAR(10) mature", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_mature_outstanding", "gen", "near", "mature NEAR(10) outstanding", "generator termination inventory (present form), class-general pair", "evidence")
- ("term.t2.ir_swap_terminate", "ir", "near", "swap NEAR(10) terminate", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_terminate", "cr", "near", "cds NEAR(10) terminate", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_terminate", "cp", "near", "futures NEAR(10) terminate", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_terminate", "fx", "near", "forward NEAR(10) terminate", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_terminate_outstanding", "gen", "near", "terminate NEAR(10) outstanding", "generator termination inventory (present form), class-general pair", "evidence")
- ("term.t2.ir_swap_unwind", "ir", "near", "swap NEAR(10) unwind", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_unwind", "cr", "near", "cds NEAR(10) unwind", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_unwind", "cp", "near", "futures NEAR(10) unwind", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_unwind", "fx", "near", "forward NEAR(10) unwind", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_unwind_outstanding", "gen", "near", "unwind NEAR(10) outstanding", "generator termination inventory (present form), class-general pair", "evidence")
- ("term.t2.ir_swap_liquidate", "ir", "near", "swap NEAR(10) liquidate", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_liquidate", "cr", "near", "cds NEAR(10) liquidate", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_liquidate", "cp", "near", "futures NEAR(10) liquidate", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_liquidate", "fx", "near", "forward NEAR(10) liquidate", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_liquidate_outstanding", "gen", "near", "liquidate NEAR(10) outstanding", "generator termination inventory (present form), class-general pair", "evidence")
- ("term.t2.ir_swap_conclude", "ir", "near", "swap NEAR(10) conclude", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_conclude", "cr", "near", "cds NEAR(10) conclude", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_conclude", "cp", "near", "futures NEAR(10) conclude", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_conclude", "fx", "near", "forward NEAR(10) conclude", "generator termination inventory (present form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_conclude_outstanding", "gen", "near", "conclude NEAR(10) outstanding", "generator termination inventory (present form), class-general pair", "evidence")
- ("term.t2.ir_swap_expired", "ir", "near", "swap NEAR(10) expired", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_expired", "cr", "near", "cds NEAR(10) expired", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_expired", "cp", "near", "futures NEAR(10) expired", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_expired", "fx", "near", "forward NEAR(10) expired", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_expired_outstanding", "gen", "near", "expired NEAR(10) outstanding", "generator termination inventory (past form), class-general pair", "evidence")
- ("term.t2.cr_cds_settled", "cr", "near", "cds NEAR(10) settled", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_settled_outstanding", "gen", "near", "settled NEAR(10) outstanding", "generator termination inventory (past form), class-general pair", "evidence")
- ("term.t2.cp_futures_matured", "cp", "near", "futures NEAR(10) matured", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_matured", "fx", "near", "forward NEAR(10) matured", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_matured_outstanding", "gen", "near", "matured NEAR(10) outstanding", "generator termination inventory (past form), class-general pair", "evidence")
- ("term.t2.cp_futures_terminated", "cp", "near", "futures NEAR(10) terminated", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_terminated", "fx", "near", "forward NEAR(10) terminated", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_terminated_outstanding", "gen", "near", "terminated NEAR(10) outstanding", "generator termination inventory (past form), class-general pair", "evidence")
- ("term.t2.cr_cds_unwound", "cr", "near", "cds NEAR(10) unwound", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_unwound", "cp", "near", "futures NEAR(10) unwound", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_unwound", "fx", "near", "forward NEAR(10) unwound", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_unwound_outstanding", "gen", "near", "unwound NEAR(10) outstanding", "generator termination inventory (past form), class-general pair", "evidence")
- ("term.t2.ir_swap_liquidated", "ir", "near", "swap NEAR(10) liquidated", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_liquidated", "cr", "near", "cds NEAR(10) liquidated", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_liquidated", "cp", "near", "futures NEAR(10) liquidated", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_liquidated", "fx", "near", "forward NEAR(10) liquidated", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_liquidated_outstanding", "gen", "near", "liquidated NEAR(10) outstanding", "generator termination inventory (past form), class-general pair", "evidence")
- ("term.t2.ir_swap_concluded", "ir", "near", "swap NEAR(10) concluded", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_concluded", "cr", "near", "cds NEAR(10) concluded", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_concluded", "cp", "near", "futures NEAR(10) concluded", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_concluded", "fx", "near", "forward NEAR(10) concluded", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_concluded_outstanding", "gen", "near", "concluded NEAR(10) outstanding", "generator termination inventory (past form), class-general pair", "evidence")
- ("term.t2.ir_swap_ended", "ir", "near", "swap NEAR(10) ended", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_ended", "cr", "near", "cds NEAR(10) ended", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_ended", "cp", "near", "futures NEAR(10) ended", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_ended", "fx", "near", "forward NEAR(10) ended", "generator termination inventory (past form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_ended_outstanding", "gen", "near", "ended NEAR(10) outstanding", "generator termination inventory (past form), class-general pair", "evidence")
- ("term.t2.ir_swap_expiration", "ir", "near", "swap NEAR(10) expiration", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_expiration", "cr", "near", "cds NEAR(10) expiration", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_expiration", "cp", "near", "futures NEAR(10) expiration", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_expiration", "fx", "near", "forward NEAR(10) expiration", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_expiration_outstanding", "gen", "near", "expiration NEAR(10) outstanding", "generator termination inventory (noun form), class-general pair", "evidence")
- ("term.t2.ir_swap_settlement", "ir", "near", "swap NEAR(10) settlement", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_settlement", "cr", "near", "cds NEAR(10) settlement", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_settlement", "cp", "near", "futures NEAR(10) settlement", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_settlement", "fx", "near", "forward NEAR(10) settlement", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_settlement_outstanding", "gen", "near", "settlement NEAR(10) outstanding", "generator termination inventory (noun form), class-general pair", "evidence")
- ("term.t2.ir_swap_termination", "ir", "near", "swap NEAR(10) termination", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_termination", "cr", "near", "cds NEAR(10) termination", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_termination", "cp", "near", "futures NEAR(10) termination", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_termination", "fx", "near", "forward NEAR(10) termination", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_termination_outstanding", "gen", "near", "termination NEAR(10) outstanding", "generator termination inventory (noun form), class-general pair", "evidence")
- ("term.t2.ir_swap_closing", "ir", "near", "swap NEAR(10) closing", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_closing", "cr", "near", "cds NEAR(10) closing", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_closing", "cp", "near", "futures NEAR(10) closing", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_closing", "fx", "near", "forward NEAR(10) closing", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_closing_outstanding", "gen", "near", "closing NEAR(10) outstanding", "generator termination inventory (noun form), class-general pair", "evidence")
- ("term.t2.ir_swap_unwinding", "ir", "near", "swap NEAR(10) unwinding", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_unwinding", "cr", "near", "cds NEAR(10) unwinding", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_unwinding", "cp", "near", "futures NEAR(10) unwinding", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_unwinding", "fx", "near", "forward NEAR(10) unwinding", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_unwinding_outstanding", "gen", "near", "unwinding NEAR(10) outstanding", "generator termination inventory (noun form), class-general pair", "evidence")
- ("term.t2.ir_swap_liquidation", "ir", "near", "swap NEAR(10) liquidation", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_liquidation", "cr", "near", "cds NEAR(10) liquidation", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_liquidation", "cp", "near", "futures NEAR(10) liquidation", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_liquidation", "fx", "near", "forward NEAR(10) liquidation", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_liquidation_outstanding", "gen", "near", "liquidation NEAR(10) outstanding", "generator termination inventory (noun form), class-general pair", "evidence")
- ("term.t2.ir_swap_conclusion", "ir", "near", "swap NEAR(10) conclusion", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_conclusion", "cr", "near", "cds NEAR(10) conclusion", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_conclusion", "cp", "near", "futures NEAR(10) conclusion", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_conclusion", "fx", "near", "forward NEAR(10) conclusion", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_conclusion_outstanding", "gen", "near", "conclusion NEAR(10) outstanding", "generator termination inventory (noun form), class-general pair", "evidence")
- ("term.t2.ir_swap_ending", "ir", "near", "swap NEAR(10) ending", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cr_cds_ending", "cr", "near", "cds NEAR(10) ending", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.cp_futures_ending", "cp", "near", "futures NEAR(10) ending", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.fx_forward_ending", "fx", "near", "forward NEAR(10) ending", "generator termination inventory (noun form), lane 11 census ba06618", "evidence")
- ("term.t2.gen_ending_outstanding", "gen", "near", "ending NEAR(10) outstanding", "generator termination inventory (noun form), class-general pair", "evidence")

## Yield form

As tranche 1: counts at lane 02 in the tranche form, hit sets in
scoreable form (the dual discharge), survivors staged at lane 13,
the stage's scored readings priced against gold, draws issuing
from the hit populations in scarcity order (cr EXITED first —
its gold cell is empty — then the sub-floor ACTIVE era cells).
Per-leaf yield from this seat: kept / eliminated / carried, never
a tranche-level rate. A form that counts zero in valid form is
eliminated on the count; the inventory's completeness is the
point of the leg — every absent generator form is either leafed
here, carried by tranche 1, or named above with its reason.
