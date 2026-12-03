# Beacon chain scoring — completion fragment, shard B (lane 14, 2026-12-03)

Completes `pricing/beacon-chain-scoring-20261203.md` (shard A,
commit 47e1c3ac) on shard B's re-drive, under the same
protocol (`pricing/instrument-menu-family.md`): successive
intersections link by link, OR branches priced per branch and
never pooled, the two prices — class price on the fixed
beacon node, state price on the links — kept separate
throughout. Data companion:
`pricing/beacon-chain-scoring-completion-20261203.json`.
**This fragment completes the beacon-chain scoring subject
to the residual gap named below: 48 of the register's 62
leaves now carry hit-set prices; 14 stand counts-only.**

**Delivery as it stands:** the re-drive
(`derivative-efts-counts-beacon-b-rd1-20261203T195638Z`,
azure, COMPLETE) banks counts for shard B's 31 leaves but
accession-level hit sets for only **24** — seven leaves stand
counts-only inside the re-drive (its harvested-cells progress
and harvest log carry only the 24; named in the gap list),
the same within-run gap form shard A showed. Hit rows were
deduped on (leaf, accession) before any intersection:
224,613 rows → 217,549 distinct pairs (7,064 duplicate rows
removed). The original shard B walk (died at cell 123) banked
three leaves only, all re-stored by the re-drive; it adds
nothing.

**Specimen frame:** register current heads, decided states
only, accession filing-year 2001–2025 — the shard A frame,
re-measured after register growth. **Join: accession-exact,
with dash normalization on both sides** (hit adsh and
register accession alike stripped of dashes). Frame per
class: ir 4,823 (usage 1,332; EXITED 127), fx 4,822 (1,114;
103), cp 4,823 (580; 35), eq 4,826 (749; 92), cr 4,826 (299;
17); divergent dual-key accessions dropped per class (ir 3,
fx 4, cp 2 — identical to the shard A fragment). Loader
validation: every shard A universe in the first companion
(24 leaves + 5 anchors) reproduces exactly from the banked
sets under this pipeline. Gen leaves price on a specimen
frame: the 4,818 accessions decided in all five classes,
2,386 of them INACTIVE in every class; a gen hit's target is
all-class INACTIVE.

## Verdicts

- **Chain 2, branch N1b (none-outstanding) — REJECT the
  hit-set realization as an INACTIVE detector, all five
  classes, in leaf, branch and chain form.** Branch state
  prices (leaf union, target INACTIVE): ir P .278 / R .068,
  fx P .097 / R .002, cp P .338 / R .019, cr P .344 / R .017,
  eq P .229 / R .002. ACTIVE filers are the plurality or
  majority of hits in every class (ir branch: 568 ACTIVE
  against 236 INACTIVE over 848 specimens) — the
  none/not-outstanding NEAR leg co-occurs in active users'
  documents, scoped to a programme, a subclass or a prior
  period, and document-level co-occurrence cannot read
  "none held at the anchor" for the class. The second
  target reading does not rescue it: priced against
  anchor-absence (INACTIVE + EXITED, the form J-X1 assumes),
  branch P reaches only .111–.370 — the EXITED mass the
  reading credits is a sliver (ir 44 of 848) beside the
  ACTIVE bleed. The spine intersections do not cure it:
  final-stage (anchor ∧ L1 ∧ branch) P is ir .095, fx .022,
  cp .267, cr .341, eq .000 — the L1 link concentrates
  ACTIVE mass, as it did for T1a. Lane 11's evidence-basis
  N1b prices stand on their own basis and are not restated
  here; what is rejected is the hit-set form as a state
  detector.
- **Chain 2, branch N1c (NPNS election, cp) — REJECT for
  the banked realization.** `npns_phrase`: 87 on-frame hits,
  69 ACTIVE, P .195 / R .004 — the stated-election phrase
  lives in active commodity filers' policy prose, and the
  chain form is worse: anchor ∧ branch holds 9 specimens
  (8 ACTIVE, 1 EXITED, 0 INACTIVE), the full chain 4, all
  ACTIVE. The branch union is **HOLD-BY-GAP**:
  `npns_exception` is counts-only in the re-drive.
- **Chain 2, branch N1a gen (express denial, generic) —
  REJECT as an all-class INACTIVE detector.** Branch union
  on the specimen frame: 390 hits, 113 all-INACTIVE,
  P .290 / R .047 — 277 hit specimens use at least one
  class. The chain form on the contracts beacon is worse
  still (P .070): the denial leaves co-occur with the
  generic contracts phrase precisely in active filers'
  documents. The family's cleanest member is the canonical
  Item 7A form, `no_derivative_financial_instruments`
  (P .660 at R .014, n = 50) — named as such and not
  adopted: a third of its hits carry usage somewhere, and
  its class-resolving form is a read form under
  GENERIC-CLASS promotion, not this hit-set form.
- **Chain 3 (P1a, potential-only) — priced as strata for
  fx, cp and cr; no detector adoption in any class.**
  Checklist item 1 bars the detector reading by
  construction (a P1a hit converts to a filing state only
  through J-X2 at a whole read), and the strata invert the
  direction a conversion would need: branch hit populations
  are majority-usage in every priced class (fx 60 of 65
  ACTIVE, P (INACTIVE) .062; cp 115 of 140, P .164; cr 123
  of 216, P .389). The modal-permission surface is carried
  by active users' risk prose — the R-B8 population
  signature — so the stratum price records a usage-leaning
  population, not a nonuse one. **eq: stratum on the banked
  realization only** (`may_use`: 24 hits, 16 ACTIVE,
  P .250); the branch union is HOLD-BY-GAP
  (`may_enter_into` counts-only). **ir and gen: HOLD-BY-GAP
  entire** — both leaves of each branch are counts-only in
  the re-drive.
- **The four bch.l1 companions — priced as links, no
  detector verdict.** fx L1 is now FULL (t08 notional +
  `bch.l1_fx_outstanding`); eq and cr L1 stand partial on
  the banked bch companion (lane-15 usage-verb leg /
  `cr.ndx` leg still unbanked). As links they behave as
  class context should: `l1_fx_outstanding` carries 541
  on-frame hits at usage share .634, `l1_cr_outstanding`
  60 at .633, `l1_eq_notional` 14 at .929.
- **L1-completion updates to shard A chains — every shard
  A verdict stands.** With the fx L1 full and the eq / cr
  companions banked, the completed stages cure nothing:
  T1a fx full-chain P .000 (n = 12), T1a eq P .000 (n = 6,
  all ACTIVE), N1a fx banked realization final stage n = 2,
  both ACTIVE; N1a eq final stage n = 1, ACTIVE; N1a cr
  final stage P .444 (n = 9). One stage is recorded as the
  family's best chain-form EXITED reading: T1a cr,
  anchor ∧ L1 ∧ branch prices P .231 (n = 13) — the
  `l1_cr_outstanding` link does concentrate EXITED
  relatively (its anchor ∧ L1 stage carries 6 of the
  frame's 17 cr EXITED) — but ACTIVE remains the plurality
  (7 of 13) and the T1a REJECT stands; the stage price is a
  stratum observation, not an adoption.

## The two prices

**Class price — the beacon node alone** (recomputed on this
frame; the shard A pair stands within growth drift):

| class | anchor | specimens hit | ACTIVE / EXITED / INACTIVE | P (usage) | R (usage) |
|---|---|---|---|---|---|
| ir | "interest rate swaps" | 1,266 | 862 / 66 / 338 | .733 | .697 |
| fx | "foreign currency swaps" | 111 | 100 / 2 / 9 | .919 | .092 |
| cp | "commodity swaps" | 120 | 63 / 4 / 53 | .558 | .116 |
| eq | "equity swaps" | 107 | 47 / 6 / 54 | .495 | .071 |
| cr | "credit default swaps" | 335 | 202 / 12 / 121 | .639 | .716 |

**State price — the links.** Per shard B leaf (target in
brackets; gen leaves price on the specimen frame against
all-class INACTIVE; P1a rows are stratum compositions, P
read against INACTIVE; full tables in the data companion):

| leaf | hits | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|
| n1b ir none_outstanding [INACTIVE] | 319 | 223 / 15 / 81 | .254 | .023 |
| n1b ir not_outstanding [INACTIVE] | 727 | 489 / 34 / 204 | .281 | .058 |
| n1b fx none_outstanding [INACTIVE] | 28 | 24 / 0 / 4 | .143 | .001 |
| n1b fx not_outstanding [INACTIVE] | 63 | 57 / 1 / 5 | .079 | .001 |
| n1b cp none_outstanding [INACTIVE] | 82 | 56 / 4 / 22 | .268 | .005 |
| n1b cp not_outstanding [INACTIVE] | 208 | 135 / 4 / 69 | .332 | .016 |
| n1b cr none_outstanding [INACTIVE] | 95 | 52 / 3 / 40 | .421 | .009 |
| n1b cr not_outstanding [INACTIVE] | 190 | 127 / 3 / 60 | .316 | .013 |
| n1b eq none_outstanding [INACTIVE] | 10 | 7 / 1 / 2 | .200 | .000 |
| n1b eq not_outstanding [INACTIVE] | 30 | 22 / 1 / 7 | .233 | .002 |
| n1c npns_phrase [INACTIVE] | 87 | 69 / 1 / 17 | .195 | .004 |
| n1a gen does_not_use [ALL-INACTIVE] | 309 | 76 all-inactive / 233 any-usage | .246 | .032 |
| n1a gen did_not_enter [ALL-INACTIVE] | 43 | 6 / 37 | .140 | .003 |
| n1a gen no_derivative_financial_instruments [ALL-INACTIVE] | 50 | 33 / 17 | .660 | .014 |
| p1a fx may_enter_into [stratum] | 35 | 31 / 1 / 3 | .086 | .001 |
| p1a fx may_use [stratum] | 48 | 44 / 0 / 4 | .083 | .001 |
| p1a cp may_enter_into [stratum] | 94 | 76 / 2 / 16 | .170 | .004 |
| p1a cp may_use [stratum] | 91 | 75 / 2 / 14 | .154 | .003 |
| p1a cr may_enter_into [stratum] | 133 | 71 / 6 / 56 | .421 | .012 |
| p1a cr may_use [stratum] | 164 | 91 / 8 / 65 | .396 | .014 |
| p1a eq may_use [stratum] | 24 | 16 / 2 / 6 | .250 | .001 |

No link carries its state at document level. The strongest
state reading in the shard is a stratum member
(`no_derivative_financial_instruments`, P .660 on n = 50),
and the denial / absence / election forms all bleed ACTIVE
mass at 2–30× their target yield — the same population-form
signature the shard A branches showed.

## Closing-in curves (successive intersections, universe accessions)

Chain 2 / N1b, per class — L0 anchor → ∧ L1 companions → ∧
branch; the L1 link's status rides each row:

| class | L0 | ∧ L1 | ∧ branch (no L1) | ∧ L1 ∧ branch | L1 status |
|---|---|---|---|---|---|
| ir | 134,795 | 58,052 | 65,508 | 28,807 | partial (t08 notional banked; `ir.near_swap_outstanding` unbanked) |
| fx | 4,712 | 2,513 | 2,278 | 1,304 | full (t08 notional + `bch.l1_fx_outstanding`) |
| cp | 10,144 | 3,016 | 3,897 | 1,009 | full (both t08 companions) |
| eq | 4,470 | 508 | 1,571 | 285 | partial (`bch.l1_eq_notional` banked; lane-15 leg unbanked) |
| cr | 12,358 | 1,597 | 6,486 | 1,098 | partial (`bch.l1_cr_outstanding` banked; `cr.ndx` leg unbanked) |

The curves close in at every link and the on-frame
composition does not move toward INACTIVE at any of them
(final-stage prices in the verdicts; full stage tables in
the companion) — the intersection is carried by ACTIVE mass
throughout. Chain 2 / N1c closes 10,144 → ∧ branch 452 →
∧ L1 ∧ branch 165 on universe accessions and lands on 4
on-frame specimens, all ACTIVE. Chain 2 / N1a gen closes
24,746 → ∧ branch 3,913 on the contracts beacon (its L1
stage is gap; see below) and its on-frame price falls from
.142 at the beacon to .070 at the branch. Chain 3 / P1a
curves stand in the companion in the same form.

## Named gaps — the residual fourteen

**Counts-only inside the re-drive (7 leaves;** counts
totals from the rd1 counts.json): bch.l1_gen_notional
(53,408), bch.n1c_npns_exception (1,549),
bch.p1a_eq_may_enter_into (390), bch.p1a_gen_may_enter_into
(37,568), bch.p1a_gen_may_use (59,801),
bch.p1a_ir_may_enter_into (34,581), bch.p1a_ir_may_use
(20,326). Blocked by them, link by link: the N1c branch
union (exception leg), the P1a eq branch union
(may_enter_into leg), the P1a ir and P1a gen branches
entire, and the gen chain's L1 stage (`l1_gen_notional`).

**Counts-only inside shard A (7 leaves,** named in the
first fragment; counts totals there): bch.n1a_cp_did_not_enter,
bch.n1a_cp_does_not_use, bch.n1a_fx_does_not_use,
bch.n1a_ir_did_not_enter, bch.t1b_cp_completed,
bch.t1b_cr_completed, bch.t1c_ir_cancelled_repayment.
Still blocked by them: Chain 1 T1b cp and cr, the T1c ir
branch completion, the Chain 2 N1a branch unions for fx and
cp, and the N1a ir branch union — every shard A hold stands
exactly as named there.

**Spine companions with no banked hit set:**
`gen.deriv_instruments` (counts stand in the 2026-11-29
harvest store, total 312,630; the gen beacon therefore
prices on its contracts leg only — `gen.deriv_contracts`,
universe 24,746), `ir.near_swap_outstanding` and
`cr.ndx_cds_pl_near_notional` (both carried from the shard
A fragment). The ir L1 link stays partial and the cr L1
link stays partial on them.

## What closes the gaps

A hits-phase harvest of the fourteen counts-only leaves —
no new counts fire; the counts already stand (the seven
re-drive leaves at lane 02's runner seat, as the
supplementary harvest already commissioned there for the
shard A seven). On its collection: the N1c and P1a eq
branch unions, the P1a ir and gen branches, the gen
chain's L1 stage, and the carried shard A holds (T1b cp /
cr, T1c completion, N1a fx / cp / ir unions) price on this
same frame. The three spine companions need hit sets
banked from their standing counts in the same pass.
