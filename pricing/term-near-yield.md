# Termination NEAR tranches — yield account (lane 10)

Per-leaf yield for the termination family's EFTS test tranches, in
the commissioned form: kept / eliminated / carried per leaf, never
a tranche-level rate. A leaf is eliminated on its count (zero in
valid form), eliminated on the stage's scoring (its scored spans
read off-form), or kept into the family's test input; a leaf whose
scoring has not run is carried, named as such.

## Tranche 1 (pricing/term-near-tranche1.md) — counts leg landed

Counts of record: lane 02's run
derivative-efts-counts-termnt-20261130T090906Z (local-hp), merged
into the counts master (560 leaves / 42,831 cells; the 20 leaves
zero-overlap, source termination_near). Per-form totals are lane
02's return (10-K / 10-Q / EX-13). **The two-condition return is
complete**: the hit sets landed at scratch/efts-hits/termnt/ —
455,121 hit lines, exactly the run's final stored total,
tranche_complete on its progress record (lane 02's return,
2026-11-30). The stage's scoring over the landed hit sets is the
yield's remaining leg for this tranche.

**No leaf is eliminated on its count — all 20 counted nonzero.**
The count spread itself is the first price: the residue and
runoff forms carry the mass (gen_settled_cash 45,825 / 70,368;
ir_rights_exercised 34,744 / 34,994; ir_swap_december 32,823 /
44,323; gen_terminated_outstanding 21,059 / 25,726;
gen_reclassified_discontinued 12,846 / 19,834 — 10-K / 10-Q), the
decomposed closure pairs carry the middle (ir_swap_terminated
8,087 / 12,201 down to cp_commodity_terminated 1,307 / 1,198),
and the scarcest forms are the cr pair and the causation pair
(cr_cds_terminated 73 / 118; cr_cds_matured 156 / 302;
ir_payoff_swap 160 / 185; ir_swap_dedsg 169 / 373;
ir_swap_unwound 338 / 457) — small populations, which is their
price as spots, not a defect: the cr leaves feed the scarcest
stratum (cr EXITED, zero specimens) and small is what a scarce
stratum's surface looks like before the draws price it.

Carried to scoring (all 20): term.t1.ir_swap_terminated,
term.t1.ir_swap_settled, term.t1.ir_swap_matured,
term.t1.ir_swap_unwound, term.t1.fx_forward_settled,
term.t1.fx_currency_matured, term.t1.cp_futures_settled,
term.t1.cp_commodity_terminated, term.t1.cr_cds_terminated,
term.t1.cr_cds_matured, term.t1.ir_rights_exercised,
term.t1.gen_expired_unexercised, term.t1.ir_swap_december,
term.t1.gen_terminated_outstanding, term.t1.ir_swap_dedsg,
term.t1.gen_discontinued_hedge,
term.t1.gen_reclassified_discontinued, term.t1.gen_settled_cash,
term.t1.eq_repurchase_completed, term.t1.ir_payoff_swap.

## Tranche 2 (pricing/term-near-tranche2.md) — counts pending

Staged at lane 02 as derivative-efts-counts-termnt2; fires on the
next free local slot. Yield enters here on its return.
