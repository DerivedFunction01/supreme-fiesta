# Beacon chain scoring — B-seven fragment, family completion (lane 14, 2026-12-03)

Completes the seven leaves `pricing/beacon-chain-scoring-completion-20261203.md`
(c82b5538) left counts-only inside shard B's re-drive, under
the same protocol (`pricing/instrument-menu-family.md`):
successive intersections link by link, OR branches priced
per branch and never pooled, the two prices — class price on
the fixed beacon node, state price on the links — kept
separate throughout. Data companion:
`pricing/beacon-chain-scoring-bseven-20261203.json`.
**With this fragment the beacon-chain register stands
priced entire: 62 of 62 leaves carry hit-set prices. Every
branch this round completes is rejected or closes as a
stratum: the N1c HOLD-BY-GAP lifts to a reject on the full
branch, the P1a eq union and the P1a ir and gen branches
close as strata, and the gen chains' L1 stage prices as a
link. No hit-set realization in the family is adopted as a
state detector.**

**Delivery as it stands:** the B-seven supplement
(`derivative-efts-hits-beacon7b-20261204T024317Z`,
local-main, collected) re-counted and re-walked the seven
fresh on the cured harvester — counts.json sha256
3711d78a…, hits.jsonl 90,053,279 B, sha256 7b6ffa8a…,
265,180 rows, deduped on (leaf, accession) before any
intersection: **7,516 duplicate rows removed**, 257,664
distinct pairs. **The fresh counts supersede the rd1 counts
for these seven leaves** — the rd1 entries were the
flag-poisoned, tail-incomplete partial-form reads the
completion fragment carried: l1_gen_notional 53,408 →
67,030; n1c_npns_exception 1,549 → 2,068;
p1a_eq_may_enter_into 390 → 1,199; p1a_gen_may_enter_into
37,568 → 60,056; p1a_gen_may_use 59,801 → 65,720;
p1a_ir_may_enter_into 34,581 → 34,581; p1a_ir_may_use
20,326 → 36,427. One cell stands unwalked inside the
delivery: the run's progress face reads tranche_complete
False on `bch.p1a_gen_may_use` 10-Q 2023 (counted 2,201,
hits-phase HTTP 500) — 346 of 350 cells harvested, every
other unharvested cell counting 0 — so that leaf's hit set,
and the P1a gen union and chain stages riding it, are lower
bounds by that one cell; the leaf prices on its walked 49
of 50 cells with the cell named here.

**Specimen frame:** register current heads, decided states
only, accession filing-year 2001–2025 — the shard A /
completion / supplement frame, re-measured after register
growth. **Join: accession-exact, with dash normalization on
both sides.** Frame per class: ir 5,176 (usage 1,438;
EXITED 142), fx 5,175 (1,191; 107), cp 5,176 (635; 42),
eq 5,180 (804; 100), cr 5,177 (325; 18); divergent dual-key
accessions dropped per class (ir 6, fx 6, cp 5, eq 0, cr 0
— the drop count grew with the register since the
supplement's 3/4/2/0/0; same rule). Gen leaves price on the
specimen frame: 5,169 accessions decided in all five
classes, 2,580 of them INACTIVE in every class. Loader
validation: every shard A universe in the first companion
(24 leaves + 5 anchors), the rd1 dedupe (7,064 duplicates /
217,549 pairs), the supplement dedupe (598 / 23,913), the
cp and ir L1 stage sizes (3,016 / 58,052), the gen
contracts universe (24,746) and the N1c phrase chain stages
(452 / 165) all reproduce exactly from the banked sets
under this pipeline.

## Verdicts

- **Chain 2, branch N1c (NPNS election, cp) — REJECT the
  hit-set realization as an INACTIVE detector, branch
  entire.** The exception leg prices with the phrase leg's
  signature: 31 on-frame hits, 26 ACTIVE, P .161 / R .001.
  Mechanically the exception set adds nothing to the
  branch: its query ("normal purchases and normal sales
  exception") contains the branch phrase verbatim, so its
  hit set is a proper subset of the phrase set (1,922 ⊂
  5,457 universe accessions, zero outside) and **the branch
  union is the phrase set**, pricing identically — 90 hits,
  17 INACTIVE, P .189 / R .004 on this frame (the phrase leg
  filed at P .195 on the completion frame; drift only).
  The chain form is worse: anchor ∧ branch holds 10
  specimens with **0 INACTIVE**, the full chain 5, all
  ACTIVE (P .000). The completion fragment's HOLD-BY-GAP on
  the union lifts to a reject; its reject on the banked
  realization stands confirmed on the full branch. The
  stated-election surface lives in active commodity filers'
  policy prose in both its realizations.
- **Chain 3, branch P1a (potential-only), eq — priced as a
  stratum, branch entire.** The completed union: 42 hits,
  23 ACTIVE / 2 EXITED / 17 INACTIVE, P (INACTIVE) .405 —
  the family's least usage-tilted P1a stratum and still
  majority-usage (25 of 42); the added `may_enter_into`
  realization alone splits evenly (30 hits, 15 ACTIVE /
  15 INACTIVE, P .500) against `may_use`'s .250. The chain
  form does not convert it: full chain 8 hits, 7 ACTIVE,
  P .125. No detector adoption — checklist item 1 bars the
  reading by construction, and the stratum composition
  would not support one. The completion fragment's
  banked-realization stratum and its HOLD-BY-GAP on the
  union both close on this price.
- **Chain 3, branch P1a, ir — priced as a stratum, branch
  entire.** Union 782 hits, 532 ACTIVE / 49 EXITED / 201
  INACTIVE, P (INACTIVE) .257 — the same inversion as fx,
  cp and cr: the modal-permission surface is carried by
  active users' risk prose. The realizations agree
  (`may_enter_into` P .273 on 521 hits; `may_use` P .255 on
  564). Full chain P .067 on 326 hits, 284 of them ACTIVE.
  The HOLD-BY-GAP entire lifts to this stratum price; no
  detector adoption.
- **Chain 3, branch P1a, gen — priced as a stratum, branch
  entire.** Union on the specimen frame: 1,382 hits, 294
  all-INACTIVE, P .213 — 1,088 hit specimens use at least
  one class. Realizations agree (`may_enter_into` P .217
  on 916 hits; `may_use` P .201 on 915, the latter a lower
  bound by the unwalked cell named above). Full chain on
  the contracts beacon: 260 hits, 7 all-INACTIVE, P .027.
  The HOLD-BY-GAP entire lifts to this stratum price; no
  detector adoption.
- **The gen chains' L1 stage — priced.** `l1_gen_notional`
  as a link: 728 on-frame hits on the specimen frame, 707
  of them any-usage (97.1%) — pure class context, as its
  authoring named it. On the contracts beacon the stage
  closes 24,746 → ∧ L1 8,772 → ∧ N1a branch 1,602
  (∧ P1a branch 5,613), and the composition moves away
  from the target at the link: anchor ∧ L1 prices
  all-INACTIVE P .028 against the beacon's .142, and the
  N1a gen full chain lands on 70 hits with 3 all-INACTIVE
  (P .043). The completion fragment's N1a gen REJECT
  stands, now with its L1 stage priced; the link
  concentrates usage mass, as at every prior gen stage.

Every other verdict in 47e1c3ac, c82b5538 and 2bd5f419
stands as filed. Lane 11's evidence-basis prices for these
branches stand on their own basis and are not restated
here; what is rejected throughout is the hit-set form as a
state detector.

## The two prices

**Class price — the beacon node alone** (recomputed on
this frame; growth drift only against the supplement
fragment's pair — ir R .690 → .670, cr R .697 → .658 — and
no filed verdict rests on an anchor node at these margins):

| class | anchor | specimens hit | ACTIVE / EXITED / INACTIVE | P (usage) | R (usage) |
|---|---|---|---|---|---|
| ir | "interest rate swaps" | 1,319 | 889 / 75 / 355 | .731 | .670 |
| fx | "foreign currency swaps" | 116 | 104 / 2 / 10 | .914 | .089 |
| cp | "commodity swaps" | 124 | 66 / 5 / 53 | .573 | .112 |
| eq | "equity swaps" | 107 | 47 / 6 / 54 | .495 | .066 |
| cr | "credit default swaps" | 335 | 202 / 12 / 121 | .639 | .658 |

The gen beacon still prices on its contracts leg only
(`gen.deriv_contracts`: 904 on-frame hits, 128
all-INACTIVE, P .142 against ALL-INACTIVE) — its
instruments leg is the family's remaining gap, below.

**State price — the links.** The seven leaves (target in
brackets; P1a rows are stratum compositions, P read against
INACTIVE; gen rows against ALL-INACTIVE; full tables in
the data companion):

| leaf | hits | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|
| n1c cp npns_exception [INACTIVE] | 31 | 26 / 0 / 5 | .161 | .001 |
| p1a ir may_enter_into [stratum] | 521 | 342 / 37 / 142 | .273 | .038 |
| p1a ir may_use [stratum] | 564 | 383 / 37 / 144 | .255 | .039 |
| p1a eq may_enter_into [stratum] | 30 | 15 / 0 / 15 | .500 | .003 |
| p1a gen may_enter_into [ALL-INACTIVE] | 916 | 199 all-inactive / 717 any-usage | .217 | .077 |
| p1a gen may_use [ALL-INACTIVE] | 915 | 184 / 731 | .201 | .071 |
| l1 gen notional [link] | 728 | 21 / 707 | .971 any-usage | .273 |

And the completed branch unions:

| branch | hits | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|
| n1c cp union [INACTIVE] | 90 | 72 / 1 / 17 | .189 | .004 |
| p1a eq union [stratum] | 42 | 23 / 2 / 17 | .405 | .004 |
| p1a ir union [stratum] | 782 | 532 / 49 / 201 | .257 | .054 |
| p1a gen union [ALL-INACTIVE] | 1,382 | 294 all-inactive / 1,088 any-usage | .213 | .114 |

No completed link carries its state at document level: the
exception leg bleeds ACTIVE at 5× its INACTIVE yield, the
P1a strata are majority-usage in all three newly completed
branches, and the gen L1 link is 97% usage mass — the same
population-form signature every prior round of this family
showed.

## Closing-in curves (successive intersections, universe accessions)

Per chain completed this round — L0 anchor → ∧ L1
companions → ∧ branch; the L1 link's status rides each row
(stage prices in the companion):

| chain | L0 | ∧ L1 | ∧ branch (no L1) | ∧ L1 ∧ branch | L1 status |
|---|---|---|---|---|---|
| N1c cp | 10,144 | 3,016 | 452 | 165 | full (both t08 companions) |
| P1a ir | 134,795 | 58,052 | 54,647 | 24,357 | partial (t08 notional banked; `ir.near_swap_outstanding` unbanked) |
| P1a eq | 4,470 | 508 | 1,732 | 399 | partial (`bch.l1_eq_notional` banked; lane-15 leg unbanked) |
| N1a gen | 24,746 | 8,772 | 3,913 | 1,602 | banked this round, contracts leg only (spine unbanked) |
| P1a gen | 24,746 | 8,772 | 12,347 | 5,613 | banked this round, contracts leg only (spine unbanked) |

The curves close in at every link — the gen chains by 3×
at the new L1 link — and the on-frame composition does not
move toward the target state at any of them: N1c's full
chain is 5 of 5 ACTIVE, P1a ir's is 284 of 326 ACTIVE, the
gen chains land at P .043 and .027 against ALL-INACTIVE.
The collapse is real and it is not discriminating, the
population-form signature the protocol names.

## Family census — the register priced entire

62 leaves in `pricing/beacon-chain-firing.json`, all 62
priced:

- **46 leaves in state-detector branches, every branch
  rejected entire** on its full branch set: T1a (15
  leaves, five classes), T1b (4, the four fired classes),
  T1c (2, ir), N1a (13, five classes + gen), N1b (10, five
  classes), N1c (2, cp — completed this round). Adopted as
  state detectors: **none**.
- **12 P1a leaves priced as strata** across six branches
  (fx, cp, cr in the completion fragment; eq completed and
  ir and gen priced entire this round). Detector adoption
  is barred for the branch by construction and unsupported
  on the compositions in any case.
- **4 L1 companion leaves priced as links**
  (`l1_fx_outstanding`, `l1_eq_notional`,
  `l1_cr_outstanding` in the completion fragment;
  `l1_gen_notional` this round) — class context, no
  detector verdict; each concentrates usage mass at its
  stage.
- **Still gapped inside the register: none.**

## Named gaps — the residual

Exactly one gap still blocks a chain stage, and it stands
outside the register's 62 leaves:

**The gen spine hit set:** `gen.deriv_instruments` —
counts stand (312,630 in the 2026-11-29 harvest store)
but no hit set is banked in any delivered store; the set
is owed, riding lane 02's by-reference harvest. Until it
banks, the gen beacon prices on its contracts leg only
(`gen.deriv_contracts`, universe 24,746) and the gen
chains' instruments-leg stages cannot be composed; every
gen stage priced in this family rides the contracts leg.
Carried with it, from the earlier fragments: the two
by-reference spine companions `ir.near_swap_outstanding`
and `cr.ndx_cds_pl_near_notional`, still unbanked — the ir
and cr L1 links stay partial on them. Inside this round's
own delivery, the one unwalked cell
(`p1a_gen_may_use` 10-Q 2023, counted 2,201) stands named
in the delivery face above; a resume of that single cell
would lift the leaf's lower bound, and no verdict in this
fragment rests on it.

## What closes the gap

The by-reference harvest banking `gen.deriv_instruments`'
hit set from its standing counts completes the gen
beacon's class price and the gen chains' instruments-leg
stages. On that landing the beacon-chain family stands
priced entire on both beacon legs — the register's 62
leaves already stand priced entire on this fragment.
