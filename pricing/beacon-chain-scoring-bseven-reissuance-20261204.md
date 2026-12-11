# Beacon chain scoring — B-seven RE-ISSUANCE: no seed mix-up; the prices stand on the verified pair (lane 14, 2026-12-04)

**Supersedes `pricing/beacon-chain-scoring-bseven-correction-20261204.md`
(adeb3954) entire.** The correction withdrew the seven
B-seven prices to HOLD-BY-GAP on lane 02's account that
run `derivative-efts-hits-beacon7b-20261204T024317Z` had
walked the A-seven set again under the B-supplement name.
**That account is not sustained, and the withdrawal is
itself withdrawn.** The evidence of record is lane 02
successor 3's verify-first verdict (2026-12-04), read
first-hand at the runner seat against the banked files and
re-verified at this seat in the recompute below: beacon7b's
banked counts carry **exactly the seven B-seven leaves and
no others** — zero A-seven leaves — and the A-seven was
walked by the separate run
`derivative-efts-hits-beacon7-20261204T022931Z`, whose
counts carry exactly the A-seven (this seat's own grep of
that store in this pass finds exactly the seven A7 leaf
ids). No set was walked twice and none was swapped. The
correction's absence census stands as performed — the only
B-seven-labelled hit rows in the store were beacon7b,
beacon7b2 and the one-cell datesplit walk — but the rows
were the B-seven's own all along: the mix-up rested on a
leaf-level seed-binding read at the runner seat, and the
seed files are runner-seat records the store-side census
could not see. The correction commissioned its cure
verify-first for exactly that reason; the verify read the
banked counts, and the binding question resolved against
the mix-up. **The seven leaves' prices re-issue from
`pricing/beacon-chain-scoring-bseven-20261203.md`
(e2be8d0e) and `pricing/beacon-chain-scoring-bseven-supplement-20261204.md`
(6bb5dfb5), restated on the current register frame where
growth has moved them, each movement named below. The
beacon family's B-side completion is CLOSED.** Data
companion:
`pricing/beacon-chain-scoring-bseven-reissuance-20261204.json`.

## The pair, verified

Recomputed at this seat from the banked files:

- **Counts.** beacon7b's counts.json carries exactly the
  seven leaves; 525 cells (7 × 3 forms × 25 years), every
  relation `eq`, zero error/query_error cells, grand total
  **267,081**. Per-leaf totals: `l1_gen_notional` 67,030;
  `p1a_gen_may_enter_into` 60,056; `p1a_ir_may_use`
  36,427; `p1a_ir_may_enter_into` 34,581;
  `p1a_gen_may_use` 65,720; `n1c_npns_exception` 2,068;
  `p1a_eq_may_enter_into` 1,199 — identical to e2be8d0e's
  supersession table, leaf for leaf. beacon7b2's counts
  are byte-identical (sha256 3711d78a…, the hash e2be8d0e
  itself filed). The fresh counts supersede the rd1 counts
  for these seven leaves, as filed — that claim re-issues.
- **Hits.** beacon7b banked 265,180 lines; every leaf's
  line count equals its counts total except
  `p1a_gen_may_use`, and for that leaf every cell except
  the cured cell (63,519 lines = 65,720 − 2,201). Both
  runs' progress faces read `tranche_complete` false while
  their ledgers close at 346 → 347 of 347 and the line
  counts agree — the flag-observation class the verify
  named; the ledgers and counts are the verification bar,
  and they close.

**The cured cell, with its one-unit divergence named.**
`bch.p1a_gen_may_use` | 10-Q | 2023 (counted 2,201, `eq`)
errored in beacon7b's hits phase after 300 hits stored;
the resume run `derivative-efts-hits-beacon7b2-20261204T053533Z`
re-walked only that cell and stored 2,201 rows, ledger
347/347. The pair accounting, verified at this seat: the
300 partial ids are a strict subset of beacon7b2's set
(identity overlap 300/300), and beacon7b2's 2,201 rows hold
**2,200 distinct hit identities** (accession:document) —
so the pair holds 2,501 raw lines over 2,200 distinct
identities against the count of 2,201. **The raw 2,501 is
never the cell's population; the cell enters every price
below at its 2,200 distinct identities, and one count unit
carries no distinct stored identity.** On the accession
basis the cell carries 2,168 distinct accessions; the
datesplit walk of the same cell carried 2,169 (the sets
coincide on 2,168). The merged leaf universe therefore
restates at **63,968** against 6bb5dfb5's 63,969 — the
divergence is exactly this one unit, and it does not touch
the leaf's closed price (below). The leaf stands walked
50 of 50 cells: it is no longer a lower bound by any cell,
and no price in the family stands as a lower bound.

**Frame.** Register current heads (`register/knowns.csv`,
last row per (cik, fiscal_year, risk_class); 35,880 head
keys), decided only, accession filing-year 2001–2025, join
accession-exact with dash normalization on both sides —
the family's standing frame, re-measured after register
growth. Frame per class: ir 5,276 (usage 1,434; EXITED
137), fx 5,274 (1,211; 108), cp 5,276 (618; 42), eq 5,278
(835; 110), cr 5,273 (339; 19); divergent dual-key
accessions dropped per class (ir 2, fx 4, cp 1, eq 1,
cr 1 — the filed rule on current heads; the B-seven frame
carried 6/6/5/0/0). Gen specimen frame: 5,267 accessions
decided in all five classes, 2,646 of them INACTIVE in
every class (e2be8d0e: 5,169 / 2,580; 6bb5dfb5: 5,228 /
2,599). Loader validation: every frame-independent
universe reproduces exactly from the banked sets under
this pipeline — the five anchor universes (134,795 /
4,712 / 10,144 / 4,470 / 12,358), the gen contracts
universe (24,746), the gen instruments universe (312,110),
the cp and ir anchor ∧ L1 stages (3,016 / 58,052), the eq
stage (508), and the N1c anchor ∧ phrase and full-chain
universes (452 / 165). The N1c subset identity re-verifies
on the pair: the exception set is a proper subset of the
phrase set, zero accessions outside.

## The seven leaves — re-issue

Filed prices are e2be8d0e's (the `may_use` gen leaf's is
6bb5dfb5's closed price); recomputed prices are this
frame's. Every movement below is register growth or head
revision on an unchanged leaf set — the sets themselves
reproduce their filed universes exactly, except the
`may_use` universe restated in the cell accounting above.

| leaf | filed | recomputed | disposition |
|---|---|---|---|
| `bch.n1c_npns_exception` [cp, vs INACTIVE] | 31 hits, 26/0/5, P .161 / R .001 | 32 hits, 26/0/6, P **.188** / R .001 | RESTATED (growth: +1 on-frame INACTIVE specimen; universe 1,922 exact). The branch-reject signature — 26 ACTIVE against 6 INACTIVE — is unchanged |
| `bch.p1a_ir_may_enter_into` [stratum] | 521 hits, P .273 / R .038 | 534 hits, P **.279** / R **.039** | RESTATED (growth) |
| `bch.p1a_ir_may_use` [stratum] | 564 hits, P .255 / R .039 | 582 hits, P **.271** / R **.041** | RESTATED (growth) |
| `bch.p1a_eq_may_enter_into` [stratum] | 30 hits, 15/0/15, P .500 / R .003 | 29 hits, 14/0/15, P **.517** / R .003 | RESTATED (growth: −1 on-frame ACTIVE specimen). The even split that made it the family's least usage-tilted realization stands |
| `bch.p1a_gen_may_enter_into` [vs ALL-INACTIVE] | 916 hits, P .217 / R .077 | 940 hits, P **.216** / R .077 | RESTATED (growth: P −.001 on the grown gen frame; R identical) |
| `bch.p1a_gen_may_use` [vs ALL-INACTIVE] | closed 927 hits, 185 all-INACTIVE, P .200 / R .071 (universe 63,969) | 933 hits, 187, P **.200** / R **.071** (universe 63,968) | **RE-ISSUES AS STANDING** — the closed price reproduces exactly on the pair; the closure basis changes from 6bb5dfb5's datesplit merge to the supplement's own resume run, and the universe restates by the one unit named above |
| `bch.l1_gen_notional` [link] | 728 hits, 97.1% any-usage; vs ALL-INACTIVE P .029 / R .008 | 734 hits, **96.9%** any-usage; vs ALL-INACTIVE P **.031** / R **.009** | RESTATED (growth). The link's character is unchanged: pure class context, concentrating usage mass at its stage |

## Derived prices — re-issue

**Branch unions.** N1c cp: **re-issues exact** — the union
is the phrase set (subset identity above), so the
exception leaf's +1 specimen already stood in it: 90 hits,
72/1/17, P .189 / R .004, byte-identical in composition to
the filed price. P1a eq union: restated on growth — 41
hits, P **.415** / R .004 (filed 42, .405). P1a ir union:
restated — 801 hits, P **.268** / R **.056** (filed 782,
.257 / .054). P1a gen union: **P .211 re-issues as
standing** (1,401 hits, 296 all-INACTIVE); R restates
.114 → **.112** on the all-INACTIVE denominator's growth
(2,599 → 2,646).

**Chain forms.** N1c: **re-issues exact** — anchor ∧
branch 10 hits with 0 INACTIVE, full chain 5 hits all
ACTIVE, P .000 at both stages, universes exact at every
stage (452 / 3,016 / 165); its anchor ∧ L1 stage price
restates .255 → .283 on growth (46 hits). P1a ir full
chain: restated .067 → **.068** (324 hits, 283 ACTIVE).
P1a eq: stage universes exact (508 / 399); anchor ∧ L1
restates .071 → **.077** (13 hits), full chain .125 →
**.143** (7 hits) — one ACTIVE specimen left the frame at
each stage. P1a gen: chain ∧ branch restates .089 →
**.088**, R .017 standing (498 hits); **full chain
re-issues as standing** — P .027 / R .003 identical (262
hits). N1a gen: **full chain re-issues as standing** —
P .043 identical (69 hits, 3 all-INACTIVE; the 6bb5dfb5
control reading reproduces), anchor ∧ L1 P .028 standing
(386 hits), anchor ∧ branch restated .073 → .072 (139
hits).

**6bb5dfb5's closed prices** re-issue entire on the
corrected basis named in the cell accounting: the closure
rests on the supplement's own resume pair, not the
datesplit merge. The datesplit walk stands as a genuine
walk of the same cell, its accession set coinciding with
the pair's on 2,168 of 2,169 — corroboration, not basis.

**The byref clause (991fe61f).** The gen L1 stage
composition — instruments ∧ contracts ∧ `bch.l1_gen_notional`
— **re-issues as standing**: universe exact at **8,770**
(the instruments leg removes exactly two accessions from
the contracts-only stage's 8,772, itself exact), 385 hits,
11 all-INACTIVE, **P .029 / R .004**, identical to the
filed price (+1 on-frame hit on growth). The clause
adeb3954 withdrew to uncomposed is composed again on the
verified pair. The byref supplement's spine prices stand
as they stood throughout; its instruments ∧ contracts node
restates on this frame at 816 hits, P .097 / R .030
against the filed 806 / .096 / .030 — growth drift on a
price that was never withdrawn.

**The beacon-node class-price table** was never withdrawn
and is not restated as of record here; on this frame the
pairs read ir P .722 / R .662, fx .913 / .087, cp .573 /
.115, eq .491 / .062, cr .633 / .625, and the gen
contracts leg P .145 / R .050 — growth drift only, and no
verdict rests on an anchor node at these margins.

## Verdicts

Every verdict lift adeb3954 reverted is re-issued, and no
verdict changes:

- **Chain 2, branch N1c (cp) — REJECT the hit-set
  realization as an INACTIVE detector, branch entire**,
  re-issued on the exact union and chain prices. The
  completion fragment's HOLD-BY-GAP on the union stays
  lifted; its reject on the banked realization stands
  confirmed on the full branch.
- **Chain 3, branch P1a, eq / ir / gen — priced as strata,
  branch entire**, re-issued at the restated union prices
  above. No detector adoption — barred by construction
  and unsupported on the compositions, as filed.
- **The gen chains' L1 stage — priced**, re-issued: the
  link concentrates usage mass, as at every prior gen
  stage, and the N1a gen REJECT stands with its stage
  priced.
- **Adopted as state detectors: none** — unchanged, and
  no re-issued price was or becomes an adoption.

## Family census, restated

62 leaves in `pricing/beacon-chain-firing.json`:

- **62 priced.** 46 leaves in state-detector branches,
  every branch rejected entire (T1a 15, T1b 4, T1c 2,
  N1a 13, N1b 10, N1c 2); 12 P1a leaves priced as strata
  across six branches; 4 L1 companion leaves priced as
  links. Adopted as state detectors: **none**.
- **HOLD-BY-GAP: none inside the register.** The seven
  B-seven leaves stand priced on the verified pair.
- **The beacon family's B-side completion is CLOSED** on
  this evidence. Outside the register, nothing in this
  re-issuance moves: the gen spine closed at 991fe61f on
  both legs (its L1 stage composition re-issued above),
  and the eq L1 link stays partial on the lane-15
  usage-verb leg as filed — no price here rests on it.

## Checklist re-issuance lines (for lane 13)

Extraction-form lines answering the correction lines in
`pricing/beacon-chain-scoring-bseven-correction-20261204.md`:

- BC-1RR FAMILY CENSUS RESTORED: 62 of 62 register leaves
  carry hit-set prices; the seven B-seven leaves' prices
  re-issue on the verified beacon7b + beacon7b2 pair, and
  the family's B-side completion is CLOSED. Family verdict
  unchanged: no beacon chain carries its state; adopted as
  state detectors: NONE. Answers BC-1R. [this re-issuance]
- BC-7RR N1c NPNS election (cp): the branch-entire REJECT
  re-issues. The exception leaf restates at P .188 /
  R .001 (32 hits, register growth; set identical) and the
  subset/union identity re-verifies first-hand (exception
  set ⊂ phrase set, 0 outside); the union price is exact
  as filed (90 hits, P .189 / R .004). Answers BC-7R.
  [e2be8d0e, this re-issuance]
- BC-8RR P1a potential-only: the eq (union P .415), ir
  (.268) and gen (.211, R .112) branch-union prices
  re-issue, restated on register growth as named in this
  fragment; the fx, cp and cr strata stand as filed
  throughout. Answers BC-8R. [e2be8d0e, 6bb5dfb5, this
  re-issuance]
- BC-9RR L1 COMPANIONS: `l1_gen_notional`'s link price
  re-issues — 734 on-frame hits, 96.9% any-usage (filed
  97.1% on 728), restated on register growth; vs
  ALL-INACTIVE P .031 / R .009. The other three L1
  companions stand as filed. Answers BC-9R. [e2be8d0e,
  this re-issuance]
- BC-12RR B-SEVEN RESIDUAL CELL: the closure re-issues on
  the beacon7b2 resume pair, not the datesplit merge:
  `p1a_gen_may_use`'s closed price P .200 / R .071 stands
  identical; the leaf universe restates at 63,968 (the
  pair holds 2,200 distinct identities against the 2,201
  count — one count unit carries no distinct stored
  identity; the cell carries 2,168 distinct accessions
  against the datesplit walk's 2,169). No price in the
  family stands as a lower bound. Answers BC-12R. [this
  re-issuance]
- BC-13RR GEN SPINE (byref): the clause "gen L1 stage
  composes entire at P .029" re-issues as standing —
  universe exact at 8,770, 385 hits, 11 all-INACTIVE,
  P .029 / R .004 on the verified pair. The spine prices
  stand as filed. Answers BC-13R. [991fe61f, this
  re-issuance]
