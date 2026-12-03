# Beacon chain scoring — supplement fragment, shard A seven (lane 14, 2026-12-03)

Completes the seven leaves `pricing/beacon-chain-scoring-20261203.md`
(47e1c3ac) left counts-only inside shard A and
`pricing/beacon-chain-scoring-completion-20261203.md` (c82b5538)
carried as hold-by-gap, under the same protocol
(`pricing/instrument-menu-family.md`): successive intersections
link by link, OR branches priced per branch and never pooled,
the two prices — class price on the fixed beacon node, state
price on the links — kept separate throughout. Data companion:
`pricing/beacon-chain-scoring-supplement-20261203.json`.
**With this round, 55 of the register's 62 leaves carry
hit-set prices. Every branch this round completes is
rejected: the two holds lift to rejects (T1b cp / cr, N1a fx,
N1a cp) and the two standing rejects confirm on their full
branch sets (T1c ir, N1a ir).**

**Delivery as it stands:** the supplement
(`derivative-efts-counts-beacon-a-supp-20261203T221419Z`,
local-main, COMPLETE) re-walked the seven fresh — 347 cells
harvested, tranche_complete True, hit_errors none, and **no
query_error on any of the seven** (counts.json sha256
3e93801c…; hits.jsonl 8,313,834 B, sha256 38f5f257…, 24,511
rows). **The fresh counts supersede the partial-form counts
standing in shard A's banked set for these leaves** — the
shard A counts entries were counts-phase HTTP 500
truncations, and the fresh totals replace them on this
fragment's face and in the companion: t1b_cp_completed
12,693 → 16,488; t1c_ir_cancelled_repayment 1,074 → 1,543;
n1a_ir_did_not_enter 2,352 → 3,399; n1a_cp_did_not_enter
216 → 418; n1a_fx_does_not_use 453 → 591;
n1a_cp_does_not_use 911 → 911; t1b_cr_completed 1,161 →
1,161. Hit rows were deduped on (leaf, accession) before any
intersection: 24,511 rows → 23,913 distinct pairs (**598
duplicate rows removed**).

**Specimen frame:** register current heads, decided states
only, accession filing-year 2001–2025 — the shard A /
completion frame, re-measured after register growth.
**Join: accession-exact, with dash normalization on both
sides** (hit adsh and register accession alike stripped of
dashes). Frame per class: ir 4,869 (usage 1,347; EXITED
127), fx 4,868 (1,131; 103), cp 4,869 (591; 38), cr 4,872
(307; 17), eq 4,872 (760; 94); divergent dual-key accessions
dropped per class (ir 3, fx 4, cp 2 — identical to both
prior fragments). Loader validation: every shard A universe
in the first companion (24 leaves + 5 anchors) reproduces
exactly from the banked sets under this pipeline, and the
rd1 dedupe reproduces the completion companion's 7,064
duplicate rows / 217,549 distinct pairs exactly.

## Verdicts

- **Chain 1, branch T1b (completion), cp — REJECT the
  hit-set realization as an EXITED_YE detector.** The leaf
  (the branch's single realization) carries 295 on-frame
  hits with **2 EXITED** (P .007 / R .053): 73 ACTIVE — 36×
  the target yield — and 220 INACTIVE. The "completed"
  phrase is population prose in non-exited filers'
  documents, not a completion signal. The chain form does
  not cure it: anchor ∧ branch prices P .053 on n = 19 (1
  EXITED), the full chain P .000 on n = 7 (0 EXITED). The
  shard A HOLD-BY-GAP lifts to a reject, and T1b now stands
  rejected in all four classes it was fired for (ir and fx
  in the first fragment, on the same signature).
- **Chain 1, branch T1b, cr — REJECT.** 13 on-frame hits,
  **0 EXITED** (P .000 / R .000; 3 ACTIVE, 10 INACTIVE);
  chain form n = 3 with 0 EXITED, full chain n = 0. No
  measurable state price exists to adopt. The HOLD-BY-GAP
  lifts to a reject.
- **Chain 1, branch T1c (causation, ir) — REJECT stands
  for the completed branch.** Priced per realization from
  the junction node: `terminated_repaid` leaf P .038 /
  chain P .061 — reproducing the first fragment's .039 /
  .061 under register growth; `cancelled_repayment` leaf
  P .050 on n = 20 (1 EXITED, 4 ACTIVE, 15 INACTIVE) /
  chain P .125 on n = 8 (1 EXITED, 4 ACTIVE) — the family's
  best T1c chain reading, and still ACTIVE-plurality on a
  single-digit n. The completed union prices leaf P .040 /
  R .055 (176 hits: 7 EXITED against 55 ACTIVE and 114
  INACTIVE), chain form P .068, full chain P .061 with 29
  of 33 hits ACTIVE. The added realization does not cure
  the branch; the first fragment's reject, entered on the
  banked realization with the branch incomplete, now stands
  on the full branch.
- **Chain 2, branch N1a (express denial), ir — REJECT
  stands, now on the full branch.** The completed union
  prices 191 hits, 44 INACTIVE, **P .230 / R .012** — 147
  of 191 hits are usage states. The added `did_not_enter`
  realization carries the same signature as the banked one
  (P .278 on n = 36, 26 of them usage; `does_not_use`
  recomputes at P .227). The full chain falls to P .075
  (80 hits, 6 INACTIVE, 67 ACTIVE): the L1 link
  concentrates ACTIVE mass, as at every prior N1a stage.
- **Chain 2, branch N1a, fx — REJECT as an INACTIVE
  detector.** The branch completes: union 27 hits, 3
  INACTIVE, **P .111 / R .001**, 23 of them ACTIVE. The
  added `does_not_use` realization prices P .083 on n = 24
  (21 ACTIVE). Chain form P .111 (the branch stands inside
  the anchor), full chain P .125 on n = 16 with 13 ACTIVE.
  The first fragment's HOLD-BY-GAP — entered when the
  banked realization stood at n = 3 — lifts to a reject.
- **Chain 2, branch N1a, cp — REJECT as an INACTIVE
  detector, on the branch's first price.** Union 28 hits,
  6 INACTIVE, **P .214 / R .001**; 22 ACTIVE, 0 EXITED.
  Both realizations bleed the same way (`does_not_use`
  P .200 on n = 20; `did_not_enter` P .250 on n = 8). The
  chain form is unmeasurable — anchor ∧ branch holds 2
  on-frame specimens — so no chain reading rescues the
  leaf/branch form either. The HOLD-BY-GAP lifts to a
  reject.
- **Chain 2, branch N1a, cr — REJECT stands unchanged.**
  The branch was already full in the first fragment;
  recomputed on the grown frame it prices identically
  (43 hits, P .488 / R .005). Nothing in this round
  touches it, and it is recorded here only to close the
  family's N1a account: **all four fired N1a class branches
  now stand rejected on their full branch sets** (eq was
  rejected full-branch in the first fragment).

Every other verdict in 47e1c3ac and c82b5538 stands as
filed. Lane 11's evidence-basis prices for these branches
stand on their own basis and are not restated here; what is
rejected throughout is the hit-set form as a state detector.

## The two prices

**Class price — the beacon node alone** (recomputed on
this frame; the completion fragment's pair stands within
growth drift):

| class | anchor | specimens hit | ACTIVE / EXITED / INACTIVE | P (usage) | R (usage) |
|---|---|---|---|---|---|
| ir | "interest rate swaps" | 1,268 | 864 / 66 / 338 | .733 | .690 |
| fx | "foreign currency swaps" | 112 | 101 / 2 / 9 | .920 | .091 |
| cp | "commodity swaps" | 120 | 63 / 4 / 53 | .558 | .113 |
| eq | "equity swaps" | 107 | 47 / 6 / 54 | .495 | .070 |
| cr | "credit default swaps" | 335 | 202 / 12 / 121 | .639 | .697 |

**State price — the links.** The seven leaves (target in
brackets), with their completed branch unions; partner
realizations recomputed on this frame stand in the
companion:

| leaf / branch | hits | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|
| t1b cp completed [EXITED] | 295 | 73 / 2 / 220 | .007 | .053 |
| t1b cr completed [EXITED] | 13 | 3 / 0 / 10 | .000 | .000 |
| t1c ir cancelled_repayment [EXITED] | 20 | 4 / 1 / 15 | .050 | .008 |
| t1c ir branch union [EXITED] | 176 | 55 / 7 / 114 | .040 | .055 |
| n1a ir did_not_enter [INACTIVE] | 36 | 22 / 4 / 10 | .278 | .003 |
| n1a ir branch union [INACTIVE] | 191 | 133 / 14 / 44 | .230 | .012 |
| n1a fx does_not_use [INACTIVE] | 24 | 21 / 1 / 2 | .083 | .001 |
| n1a fx branch union [INACTIVE] | 27 | 23 / 1 / 3 | .111 | .001 |
| n1a cp does_not_use [INACTIVE] | 20 | 16 / 0 / 4 | .200 | .001 |
| n1a cp did_not_enter [INACTIVE] | 8 | 6 / 0 / 2 | .250 | .000 |
| n1a cp branch union [INACTIVE] | 28 | 22 / 0 / 6 | .214 | .001 |

No completed link carries its state at document level: the
best EXITED precision any of the seven reaches is .050,
and the denial leaves' usage bleed (72–85% of hits in the
fx and cp unions) is the same population-form signature
the family's earlier branches showed.

## Closing-in curves (successive intersections, universe accessions)

Per completed chain — L0 anchor → ∧ L1 companions → ∧
branch; the L1 link's status rides each row (stage prices
in the companion):

| chain | L0 | ∧ L1 | ∧ branch (no L1) | ∧ L1 ∧ branch | L1 status |
|---|---|---|---|---|---|
| T1b cp | 10,144 | 3,016 | 892 | 258 | full (both t08 companions) |
| T1b cr | 12,358 | 1,597 | 119 | 22 | partial (`bch.l1_cr_outstanding` banked; `cr.ndx` leg unbanked) |
| T1c ir | 134,795 | 58,052 | 6,233 | 2,894 | partial (t08 notional banked; `ir.near_swap_outstanding` unbanked) |
| N1a ir | 134,795 | 58,052 | 15,223 | 7,316 | partial (same) |
| N1a fx | 4,712 | 2,513 | 696 | 447 | full (t08 notional + `bch.l1_fx_outstanding`) |
| N1a cp | 10,144 | 3,016 | 142 | 36 | full (both t08 companions) |

The curves close in at every link — T1b cp by 40×, N1a cp
by 280× — and the on-frame composition does not move
toward the target state at any of them: T1b cp's full chain
holds 7 specimens with 0 EXITED, T1c's full chain is 29 of
33 ACTIVE, N1a ir's full chain is 67 of 80 ACTIVE. The
collapse is real and it is not discriminating, the
population-form signature the protocol names.

## Named gaps — the residual

Exactly two items remain, and nothing else in the beacon
family stands unpriced:

**Shard B's seven counts-only leaves** (counts-only inside
the beacon-b rd1 set, same query_error class; their own
supplementary fire is commissioned at lane 02's runner
seat and they price on that supplement's landing):
bch.l1_gen_notional, bch.n1c_npns_exception,
bch.p1a_eq_may_enter_into, bch.p1a_gen_may_enter_into,
bch.p1a_gen_may_use, bch.p1a_ir_may_enter_into,
bch.p1a_ir_may_use. Blocked by them, link by link: the
N1c branch union (the `npns_exception` leg), the P1a eq
branch union (the `may_enter_into` leg), the P1a ir and
P1a gen branches entire, and the gen chain's L1 stage
(`l1_gen_notional`).

**The gen spine hit set:** `gen.deriv_instruments` —
counts stand (312,630 in the 2026-11-29 harvest store)
but no hit set is banked in any delivered store; the set
is owed, riding lane 02's by-reference census. The gen
beacon therefore still prices on its contracts leg only
(`gen.deriv_contracts`), as in the completion fragment.

## What closes the gaps

The shard B seven's supplementary landing prices the N1c
and P1a eq branch unions, the P1a ir and gen branches, and
the gen chain's L1 stage on this same frame; the gen
spine's hit set, banked from its standing counts through
the by-reference census, completes the gen beacon's class
price. On those two landings the beacon-chain register
stands priced entire — 62 of 62 leaves.
