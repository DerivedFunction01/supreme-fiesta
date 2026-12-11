# Beacon chain scoring — cr L1 closure supplement (lane 14, 2026-12-04)

Closes the cr L1 link left partial in
`pricing/beacon-chain-scoring-completion-20261203.md`
(c82b5538), `pricing/beacon-chain-scoring-supplement-20261203.md`
(2bd5f419) and `pricing/beacon-chain-scoring-bseven-20261203.md`
(e2be8d0e), under the same protocol
(`pricing/instrument-menu-family.md`): successive
intersections link by link, the two prices — class price on
the fixed beacon node, state price on the links — kept
separate throughout. Data companion:
`pricing/beacon-chain-scoring-cr-l1-supplement-20261204.json`.
**The cr L1 stage now composes entire: L1 =
`cr.ndx_cds_pl_near_notional` + `bch.l1_cr_outstanding`,
the composition the firing register's spine note carries.
No cr verdict moves. The completed link concentrates usage
mass further at every stage, and the one stage price the
earlier fragments singled out — T1a cr's partial-link
P .231 — dilutes to .120 on the full link: it was a
partial-link artifact, and its stratum observation is
superseded by the closed price.**

**Delivery as it stands:** the by-reference supplement
(`derivative-efts-hits-byref-supp-20261204T055822Z`,
complete / exit 0, collected) banks the one leaf
`cr.ndx_cds_pl_near_notional` — hits.jsonl 1,554,203 B,
sha256 3716b70b…, 4,414 rows. Counts and hit rows agree
exactly: 10-K 1,812, 10-Q 2,602, EX-13 0, total 4,414
(progress face: hits_stored 4,414, tranche_complete true).
Hit rows deduped on (leaf, accession) before any
intersection: **97 duplicate rows removed**, 4,317
distinct pairs. The leaf is the R1 re-expression standing
in `pricing/cr-near-reexpression.md`'s register
(`"credit default swaps" AND swap NEAR(20) notional`); the
superseded form was not fired and no row in this set
belongs to it.

**Specimen frame:** register current heads, decided states
only, accession filing-year 2001–2025 — the family frame,
re-measured after register growth. **Join: accession-exact,
with dash normalization on both sides.** cr frame: 5,242
(usage 331 — 313 ACTIVE, 18 EXITED; INACTIVE 4,911;
divergent dual-key accessions dropped 0). Loader
validation: the rd1 dedupe (7,064 / 217,549), the shard-A
supplement dedupe (598 / 23,913), all five anchor
universes, the cp L1 stage (3,016), the ir L1 stage
(58,052), the gen contracts universe (24,746) and the
filed partial cr L1 stage (1,597) all reproduce exactly
from the banked sets under this pipeline. Filed partial
values below are restated on the current frame with the
partial L1 before the closed values are taken, so the
closure delta isolates the leaf: restated partials match
the filed values except where register growth moves them
(T1a cr R .176 → .167; N1b cr 41 → 42 hits, P .341 →
.357; P1a cr 43 → 44 hits, P .372 → .386).

## The leaf as a link

`cr.ndx_cds_pl_near_notional`: universe 4,317 accessions;
119 on-frame cr hits — 86 ACTIVE / 5 EXITED / 28 INACTIVE,
usage P .765 / R .275. Its partner `bch.l1_cr_outstanding`
restates at universe 1,597; 61 hits (32 / 6 / 23), usage
P .623 / R .115. The two sets overlap on 1,066 accessions,
and both stand entirely inside the anchor universe by
construction — each query carries the anchor phrase
verbatim — so the L1 union universe (4,848) is the
anchor ∧ L1 universe. As a link the new leaf is pure class
context, and stronger context than its partner: three of
four on-frame hits carry cr usage.

## The cr L1 stage, closed

Anchor ∧ L1, cr, target usage: partial (restated) —
universe 1,597, 61 hits, P .623 / R .115; **full —
universe 4,848, 146 hits (99 ACTIVE / 9 EXITED / 38
INACTIVE), P .740 / R .326.** The completed stage triples
in universe and its usage share rises: the link
concentrates ACTIVE mass, the signature every prior L1
completion in this family showed.

Final stages (anchor ∧ L1 ∧ branch), filed partial →
closed full, on-frame:

| chain | target | filed partial | closed full | universe |
|---|---|---|---|---|
| T1a cr | EXITED | P .231, n=13 (7/3/3) | **P .120, n=25 (18/3/4)**, R .167 | 461 → 1,121 |
| T1b cr | EXITED | P —, n=0 | **P .000, n=2 (2/0/0)** | 22 → 90 |
| N1a cr | INACTIVE | P .444, n=9 (4/1/4) | **P .333, n=21 (13/1/7)**, R .001 | 227 → 700 |
| N1b cr | INACTIVE | P .341, n=41 (25/2/14) | **P .242, n=99 (71/4/24)**, R .005 | 1,098 → 2,825 |
| P1a cr | INACTIVE (stratum) | P .372, n=43 (22/5/16) | **P .303, n=99 (63/6/30)**, R .006 | 1,189 → 3,490 |

Every completed final stage moves away from its target:
ACTIVE is the plurality at all five, and at T1a — the
stage the completion fragment recorded as the family's
best chain-form EXITED reading (P .231, n=13) — the
EXITED yield is unchanged at 3 while ACTIVE rises 7 → 18.
That reading rested on the partial link; on the full link
it does not stand, and the observation is superseded, not
carried. (Full stage tables, both L1 forms, in the
companion.)

## Verdicts

**No verdict moves.** T1a, T1b, N1a and N1b cr stand
REJECTED entire and P1a cr stands priced as a stratum
with no detector adoption, exactly as filed — the closure
reinforces each: no completed stage carries its state at
document level, and the L1 link's completion cures
nothing, as at every prior L1 completion in the family.
The class price stands on the beacon node alone,
recomputed on this frame: cr anchor 337 hits (202 ACTIVE
/ 12 EXITED / 123 INACTIVE), P (usage) .635 / R .647 —
growth drift only against the B-seven pair (.639 / .658).

## The remaining by-reference position

Census over every delivered store in the venue results
root (hits by exact leaf id over every hits.jsonl; counts
over every counts.json), 2026-12-04. After this closure
the owed set is four leaves, and one standing face in the
earlier fragments is corrected:

**Owed — no hit set in any delivered store:**

- **`gen.deriv_instruments`** — counts stand (312,630 in
  the 2026-11-29 harvest store; also counted in the c07
  store's counts) but no hit set anywhere. The gen beacon
  still prices on its contracts leg only and the gen
  chains' instruments-leg stages cannot be composed; its
  five-leaf main walk stands in flight at the runner
  seat. This remains the family's one stage-blocking gap.
- **`ir.irs_pl`** — counts stand (2026-11-29 harvest
  store; also in the c21 store's counts); no hit set
  anywhere. The ir beacon's second leg: the ir class price
  stands on the menu anchor alone.
- **`cr.cds_pl`** — counts stand (2026-11-29 harvest
  store); no hit set anywhere. The cr beacon's second leg:
  the cr class price above stands on the menu anchor
  alone, as it has throughout the family.
- **`eq.gq_asr_completed`** — no counts and no hit set in
  any delivered store. T1b eq rides it by reference; the
  eq T1b chain form stays unpriced, as it has stood.

**Banked but never priced — a correction:**
**`ir.near_swap_outstanding`** has stood banked since
2026-11-30 in `derivative-efts-hits-c22l-20261130T185623Z`
— 56,236 hit rows, counts total 56,236, agreeing exactly.
The family's fragments carried it as "not banked in any
delivered store"; that was true only of the family's
loaded store set, which never included the c22l run. The
harvest is not owed. What remains is a pricing supplement
over that store, on which the ir L1 stage composes
entire; until it files, the ir L1 link's priced form
stays partial as filed. Carried with it, as before: the
eq L1 second leg (the lane-15 prefixed usage-verb
anchors) is an unnamed set in the firing register's note,
not leaf ids — it cannot be censused by id, and the eq L1
link stays partial on it as filed.

## What closes the rest

The gen spine set banks with the by-reference main walk
already in flight; `ir.irs_pl`, `cr.cds_pl` and
`eq.gq_asr_completed` need hit sets banked from their
standing counts (eq's counts must first be taken); and
the ir L1 closure needs no harvest at all — only a
pricing supplement over the c22l store that has stood
banked since 2026-11-30.
