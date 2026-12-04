# Beacon chain scoring — ir L1 closure supplement (lane 14, 2026-12-04)

Closes the ir L1 link left partial in
`pricing/beacon-chain-scoring-20261203.md` (47e1c3ac),
`pricing/beacon-chain-scoring-completion-20261203.md`
(c82b5538), `pricing/beacon-chain-scoring-supplement-20261203.md`
(2bd5f419) and `pricing/beacon-chain-scoring-bseven-20261203.md`
(e2be8d0e), under the same protocol
(`pricing/instrument-menu-family.md`): successive
intersections link by link, the two prices — class price on
the fixed beacon node, state price on the links — kept
separate throughout. Data companion:
`pricing/beacon-chain-scoring-ir-l1-supplement-20261204.json`.
**The ir L1 stage now composes entire: L1 =
`t08.n1_ir_notional` + `ir.near_swap_outstanding`, the
composition the firing register's spine note carries. No
ir verdict moves. And the gap this closure cures was never
a harvest gap: the leaf's hit set has stood banked since
2026-11-30 in the c22l run — the prior fragments carried it
as unbanked because their loaded store set never included
that run, a store-set census defect, recorded here so the
next census reads the correction where it stands.**

**Delivery as it stands:** the c22l run
(`derivative-efts-hits-c22l-20261130T185623Z`, banked
2026-11-30) carries `ir.near_swap_outstanding` with counts
and hit rows agreeing exactly: 10-K 19,140, 10-Q 37,096,
EX-13 0, total 56,236 counted = 56,236 hit rows for the
leaf (verified first-hand at this seat: counts face and a
grep count of the leaf's rows in hits.jsonl, two ways).
Hit rows deduped on (leaf, accession) before any
intersection: **2,437 duplicate rows removed**, 53,799
distinct pairs for the leaf.

**Specimen frame:** register current heads, decided states
only, accession filing-year 2001–2025 — the family frame,
re-measured after register growth. **Join: accession-exact,
with dash normalization on both sides.** ir frame: 5,251
(usage 1,462 — 1,316 ACTIVE, 146 EXITED; INACTIVE 3,789;
divergent dual-key accessions dropped 6). Loader
validation: the rd1 dedupe (7,064 / 217,549), the shard-A
supplement dedupe (598 / 23,913), all five anchor
universes, the cp L1 stage (3,016), the ir L1 partial
stage (58,052), the cr L1 partial stage (1,597) and the
gen contracts universe (24,746) all reproduce exactly from
the banked sets under this pipeline. Filed partial values
below are restated on the current frame with the partial
L1 before the closed values are taken, so the closure
delta isolates the leaf: restated partials match the filed
values except where register growth moves them (T1a ir
final stage P .083 → .093; T1c ir completed-branch chain
P .125 → .132; N1b ir final stage P .095 → .092; P1a ir
full chain P .067 → .067, n 326 → 329).

## The leaf as a link

`ir.near_swap_outstanding`: universe 53,799 accessions;
523 on-frame ir hits — 334 ACTIVE / 40 EXITED / 149
INACTIVE, usage P .715 / R .256. Its partner
`t08.n1_ir_notional` restates at universe 75,545; 672 hits
(552 / 49 / 71), usage P .894 / R .411. The two sets
overlap on 31,586 accessions. Unlike the cr pair closed in
the sibling supplement, this leaf does **not** stand
entirely inside the anchor universe by construction — it
is a NEAR form, not an anchor-phrase form: 34,947 of its
53,799 accessions (65%) stand inside the anchor universe.
As a link it is class context, and weaker context than its
partner: seven of ten on-frame hits carry ir usage,
against the notional leg's nine of ten.

## The ir L1 stage, closed

Anchor ∧ L1, ir, target usage: partial (restated) —
universe 58,052, 556 hits, P .921 / R .350; **full —
universe 68,688, 677 hits (550 ACTIVE / 51 EXITED / 76
INACTIVE), P .888 / R .411.** The completed link widens
the stage by a fifth and its recall rises, but its usage
precision dilutes slightly (.921 → .888) — the reverse of
the cr closure, where the added leaf was the stronger
partner and the stage price rose. Either way the stage
stands at ~89% usage mass: the link concentrates ACTIVE
mass in absolute terms (550 of 677), the signature every
prior L1 completion in this family showed, and carries no
state of its own.

Final stages (anchor ∧ L1 ∧ branch), partial (restated) →
closed full, on-frame:

| chain | target | partial (restated) | closed full | universe |
|---|---|---|---|---|
| T1a ir | EXITED | P .093, n=118 (92/11/15) | **P .113, n=141 (103/16/22)**, R .110 | 9,913 → 11,769 |
| T1b ir | EXITED | P .000, n=6 (5/0/1) | **P .000, n=8 (5/0/3)**, R .000 | 501 → 636 |
| T1c ir | EXITED | P .132, n=38 (30/5/3) | **P .122, n=49 (36/6/7)**, R .041 | 2,894 → 3,563 |
| N1a ir | INACTIVE | P .071, n=85 (70/9/6) | **P .101, n=99 (78/11/10)**, R .003 | 7,316 → 8,551 |
| N1b ir | INACTIVE | P .092, n=368 (308/26/34) | **P .132, n=456 (359/37/60)**, R .016 | 28,807 → 34,455 |
| P1a ir | INACTIVE (stratum) | P .067, n=329 (287/20/22) | **P .092, n=401 (336/28/37)**, R .010 | 24,357 → 28,686 |

No completed final stage carries its state: ACTIVE is the
plurality or majority at all six (at T1a, the EXITED yield
rises 11 → 16 but ACTIVE rises 92 → 103 beside it; at N1b
the INACTIVE yield nearly doubles, 34 → 60, while ACTIVE
rises 308 → 359). The completed link cures nothing, as at
every prior L1 completion in the family. (Full stage
tables, both L1 forms, in the companion.)

## Verdicts

**No verdict moves.** T1a, T1b, T1c, N1a and N1b ir stand
REJECTED entire and P1a ir stands priced as a stratum
with no detector adoption, exactly as filed. No ir verdict
rested on the L1 link, and the closure confirms none
should: the link's completion moves no final stage toward
its target. The class price stands on the beacon node
alone, recomputed on this frame: ir anchor 1,341 hits
(899 ACTIVE / 78 EXITED / 364 INACTIVE), P (usage) .729 /
R .668 — growth drift only against the B-seven pair
(.731 / .670).

## The remaining by-reference position

Census over every delivered store in the venue results
root (hits by exact leaf id over every hits.jsonl; counts
over every counts.json), carried from the sibling cr
closure of the same day with this leaf's status updated.
With the cr closure (755c95ef) and this one, both L1 links
that stood partial on a by-reference companion now compose
entire. The owed set is unchanged at four leaves, plus one
unnamed set:

**Owed — no hit set in any delivered store:**

- **`gen.deriv_instruments`** — counts stand (312,630 in
  the 2026-11-29 harvest store; also counted in the c07
  store's counts) but no hit set anywhere. The gen beacon
  still prices on its contracts leg only and the gen
  chains' instruments-leg stages cannot be composed; its
  five-leaf main walk stands in flight at the runner seat.
  This remains the family's one stage-blocking gap.
- **`ir.irs_pl`** — counts stand (2026-11-29 harvest
  store; also in the c21 store's counts); no hit set
  anywhere. The ir beacon's second leg: the ir class price
  above stands on the menu anchor alone.
- **`cr.cds_pl`** — counts stand (2026-11-29 harvest
  store); no hit set anywhere. The cr beacon's second leg:
  the cr class price stands on the menu anchor alone, as
  it has throughout the family.
- **`eq.gq_asr_completed`** — no counts and no hit set in
  any delivered store. T1b eq rides it by reference; the
  eq T1b chain form stays unpriced, as it has stood.

**The eq L1 second leg** (the lane-15 prefixed usage-verb
anchors) is an unnamed set in the firing register's note,
not leaf ids — it cannot be censused by id, and the eq L1
link stays partial on it as filed. It is now the only L1
link in the family still partial.

**Banked and priced:** `cr.ndx_cds_pl_near_notional`
(byref supplement, priced in the sibling closure),
`gen.deriv_contracts` (c07 store, priced throughout the
family), and — with this fragment —
`ir.near_swap_outstanding` (c22l store). The correction of
record: the leaf was never unbanked; it was uncensused.
Any future family census reads the full delivered-store
root, the c22l run included.

## What closes the rest

The gen spine set banks with the by-reference main walk
already in flight; `ir.irs_pl` and `cr.cds_pl` need hit
sets banked from their standing counts; `eq.gq_asr_completed`'s
counts must first be taken; and the eq L1 second leg needs
its set named in the register before it can be censused or
fired. No harvest is owed for any L1 link: with this
closure, every L1 stage the register composes from named
leaves stands priced entire except eq's, which waits on a
naming, not a walk.
