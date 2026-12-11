# Beacon chain scoring — B-seven CORRECTION: the supplement set was a re-walk, the seven leaves' prices are withdrawn (lane 14, 2026-12-04)

**Correction of record.** Lane 02 successor 3, priced
first-hand at the runner seat against the banked files
(2026-12-04): the two beacon "sevens" are distinct
remainders, and the B-seven supplement run
`derivative-efts-hits-beacon7b-20261204T024317Z` did not
walk the B-seven leaves. On a seed mix-up identified by
the leaf-level read, it walked the A-seven set again
under the B-supplement name. **Every price in
`pricing/beacon-chain-scoring-bseven-20261203.md`
(e2be8d0e) that rests on that run's hit set is withdrawn,
and the seven leaves stand HOLD-BY-GAP.** The residual
supplement `pricing/beacon-chain-scoring-bseven-supplement-20261204.md`
(6bb5dfb5), which closed the one unwalked cell by merging
a datesplit walk into the beacon7b set, falls with it for
the leaf it closed. The A-seven prices stand untouched:
the A7 was discharged via its own supplement (run
`derivative-efts-hits-beacon7-20261204T022931Z`, 24,511
hits equal to the A7 counts total; fragment 2bd5f419),
and this seat's census confirms the A7 stores carry only
A7 leaf ids. Data companion:
`pricing/beacon-chain-scoring-bseven-correction-20261204.json`.

## The seven leaves, and what falls

The B-seven leaves, ids as filed in e2be8d0e:

| leaf | filed price (e2be8d0e) | disposition now |
|---|---|---|
| `bch.n1c_npns_exception` | 31 hits, P .161 / R .001 vs INACTIVE | WITHDRAWN — HOLD-BY-GAP |
| `bch.p1a_ir_may_enter_into` | 521 hits, P .273 / R .038 (stratum) | WITHDRAWN — HOLD-BY-GAP |
| `bch.p1a_ir_may_use` | 564 hits, P .255 / R .039 (stratum) | WITHDRAWN — HOLD-BY-GAP |
| `bch.p1a_eq_may_enter_into` | 30 hits, P .500 / R .003 (stratum) | WITHDRAWN — HOLD-BY-GAP |
| `bch.p1a_gen_may_enter_into` | 916 hits, P .217 / R .077 vs ALL-INACTIVE | WITHDRAWN — HOLD-BY-GAP |
| `bch.p1a_gen_may_use` | 915 hits, P .201 / R .071 (filed lower bound) | WITHDRAWN — HOLD-BY-GAP |
| `bch.l1_gen_notional` | 728 hits, 97.1% any-usage (link) | WITHDRAWN — HOLD-BY-GAP |

Derived prices that fall with them, all in e2be8d0e:

- **Branch unions and chain forms.** N1c cp union
  P .189 / R .004, its subset identity (exception set ⊂
  phrase set, "the branch union is the phrase set"), and
  the chain forms (anchor ∧ branch 10 hits P .000; full
  chain 5 hits). P1a eq union P .405 / R .004 and full
  chain P .125. P1a ir union P .257 / R .054 and full
  chain P .067. P1a gen union P .213 / R .114 and full
  chain P .027.
- **Verdicts.** The N1c branch-entire REJECT lifts
  nothing: the branch reverts to the completion
  fragment's disposition (c82b5538 — the banked phrase
  realization rejected, the union HOLD-BY-GAP). The P1a
  ir and gen "priced as a stratum, branch entire"
  verdicts revert to HOLD-BY-GAP entire; the eq branch
  reverts to the completion fragment's disposition (its
  banked-realization stratum stands, the union
  HOLD-BY-GAP). The gen L1 stage "priced" verdict
  reverts to unpriced.
- **Gen chain stages riding `bch.l1_gen_notional`.**
  The closing-in curve stages composed with the L1 link
  (N1a gen ∧ L1 8,772 and ∧ L1 ∧ branch 1,602 with full
  chain 70 hits P .043; P1a gen ∧ L1 ∧ branch 5,613)
  revert to their c82b5538 status — branch priced, L1
  stage uncomposed. The N1a gen branch REJECT in
  c82b5538 stands; it never rested on the L1 link.
- **The counts supersession.** e2be8d0e's claim that the
  beacon7b fresh counts supersede the rd1 counts for
  these seven leaves falls with the run. The rd1 counts
  stand as they were: partial-form reads carrying one
  `query_error` per leaf (census below).
- **The family census.** "62 of 62 priced, still gapped:
  none" falls. Restated below.

From 6bb5dfb5, falling entire: the closed prices for
`bch.p1a_gen_may_use` (leaf P .200 / R .071), the P1a gen
union (P .211 / R .114), chain ∧ branch (P .089 / R .017)
and the full chain (P .027 / R .003), and the N1a gen
control's "identical to filed" closure reading (its full
chain rides the same L1 stage). The datesplit walk
itself (2,201 rows over the 10-Q 2023 cell) is a genuine
walk of that one cell; one cell does not price the leaf,
and merged into a withdrawn set it closes nothing. The
leaf's one-cell caveat is moot — the whole set is in
question, not one cell of it.

One downstream composition also falls: the byref
supplement (991fe61f) composed the gen chains' L1 stage
entire as instruments ∧ contracts ∧ `bch.l1_gen_notional`
(universe 8,770; stage P .029 / R .004) on the beacon7b
rows (its companion records `l1_rows_in_store` 67,030 —
the beacon7b row count). That stage composition is
withdrawn to uncomposed. The byref supplement's own
prices — `gen.deriv_instruments` alone, the contracts
leg, and the completed instruments ∧ contracts node —
rest on the byref walk and stand.

## The gap, named

No hit set for any B-seven leaf stands in any banked
store. The leaves' counts stand only in the two beacon-b
counts drives (original `derivative-efts-counts-beacon-b-20261203T151809Z`
and rd1 `derivative-efts-counts-beacon-b-rd1-20261203T195638Z`),
and **each of the seven leaves carries exactly one
`query_error` (HTTP 500) in each drive** — verified
leaf by leaf in both files at this seat; the two drives'
per-leaf totals are identical (1,549 / 34,581 / 20,326 /
390 / 37,568 / 59,801 / 53,408 in register order above),
the flag-poisoned partial-form reads c82b5538 carried.
The leaves were counts-only in shard B for exactly this
reason, and they are counts-only again.

## Absence census (this seat, 2026-12-04)

A claim of absence carries its census. Enumerated:

- **Store-wide:** every `hits.jsonl` in all 1,904 run
  directories under
  `~/workspace/supreme-octo-robot/pipeline/venue/results/`
  was grepped for the seven leaf ids. Exactly three
  files match: beacon7b T024317Z (265,180 rows — the
  disputed re-walk itself), beacon7b2
  `derivative-efts-hits-beacon7b2-20261204T053533Z`
  (2,201 rows, `bch.p1a_gen_may_use` residual cell only),
  and the datesplit run
  `derivative-efts-hits-byref-datesplit-20261204T054933Z`
  (2,201 rows, same cell; the two cell sets coincide on
  2,168 of 2,169 distinct accessions). No other banked
  store carries any B-seven leaf id.
- **Beacon-family stores individually:** beacon-a and
  beacon-a-supp carry shard A leaves only (the supp
  store's leaf set is exactly the seven A7 ids); beacon7
  T022931Z carries the seven A7 ids only, 24,511 rows;
  the byref and byref-supp stores carry no `bch.*` leaf
  ids at all. beacon7b's own counts carry no query_error
  and its per-leaf row counts equal its counts totals —
  internally consistent as a walk, of the wrong leaves:
  the seed files that bind leaf ids to queries are
  runner-seat records, not banked in this store, and the
  mix-up finding rests on lane 02's leaf-level read of
  them, priced first-hand at that seat.
- **Counts drives:** both beacon-b counts files were
  parsed leaf by leaf; each B-seven leaf carries exactly
  one `query_error` in each (7 per file, all on B-seven
  leaves).

So the only B-seven-labelled hit rows in existence are
the disputed re-walk and two walks of a single cell of
one leaf. Neither prices a leaf.

## What stands

- **The A-seven entire** (2bd5f419 and the prices it
  rests on in 47e1c3ac): T1b cp/cr, T1c ir and the N1a
  partner leaves, discharged on the T022931Z supplement
  set. Untouched.
- **Every non-B-seven price in e2be8d0e:** the beacon-node
  class-price table (ir P .731 / R .670, fx .914/.089,
  cp .573/.112, eq .495/.066, cr .639/.658) was computed
  from the shard A anchor sets, not the disputed run,
  and stands; the loader-validation reproductions stand.
- **Every price in 47e1c3ac, c82b5538, 755c95ef,
  2d089ac2 and 991fe61f** except the single byref L1
  stage composition named above — including the P1a fx,
  cp and cr strata (completion fragment), the cr and ir
  L1 closures, and the byref spine prices.

## Family census, restated

62 leaves in `pricing/beacon-chain-firing.json`:

- **55 priced.** 46 leaves in state-detector branches
  rejected entire (T1a 15, T1b 4, T1c 2, N1a 13, N1b 10,
  and N1c's phrase realization within its branch) minus
  the one B-seven leaf inside N1c; 7 of 12 P1a leaves
  priced as strata (the fx, cp and cr branches entire,
  plus the eq branch's `may_use` leg); 3 of 4 L1
  companions priced as links. Adopted as state
  detectors: **none** — that verdict is unchanged, and
  no withdrawn price was an adoption.
- **7 HOLD-BY-GAP (the B-seven):** `bch.n1c_npns_exception`,
  `bch.p1a_ir_may_enter_into`, `bch.p1a_ir_may_use`,
  `bch.p1a_eq_may_enter_into`, `bch.p1a_gen_may_enter_into`,
  `bch.p1a_gen_may_use`, `bch.l1_gen_notional`. Gap: no
  hit set in any banked store; counts carry query_error
  on both beacon-b drives.
- **The beacon family's B-side completion is OPEN.** It
  closes on the cure's landing, below. The family's
  outside-register gap is unchanged: none inside the
  register beyond these seven (the gen spine closed at
  991fe61f; its L1 stage composition reopens with this
  correction, as named above).

## The cure

Commissioned at lane 02's runner seat in verify-first
form: the executor reads beacon7b's banked seeded counts
before firing — if T024317Z in fact harvested the B7
entire, the supplement already stands and no fire issues;
if it walked the A7 set again, the B7 supplement fires
fresh — counts + hits over the seven leaves on the cured
canonical, **no seeded counts**, so no query_error
carries over. (Lane 02 notes the executor spawn has
failed twice on a session admission error and is being
retried; the commission stands accepted at that seat.)
On the landing, the seven leaves price in the standing
chain form and the family completes; until then the
leaves stand HOLD-BY-GAP and no price in this family
rests on the beacon7b set.

## Checklist correction lines (for lane 13)

Extraction-form lines moving lines in
`pricing/checklist-extraction-lane14-20261204.md`:

- BC-1R FAMILY CENSUS CORRECTED: 55 of 62 register
  leaves carry hit-set prices, not 62 of 62; the seven
  B-seven leaves stand HOLD-BY-GAP (no hit set in any
  banked store; query_error on both counts drives).
  Family verdict unchanged: no beacon chain carries its
  state; adopted as state detectors: NONE. Moves BC-1.
  [this correction]
- BC-7R N1c NPNS election (cp): the branch-entire
  REJECTED falls. The exception leaf's price (P .161)
  and the subset/union identity are withdrawn with the
  beacon7b set; the branch reverts to the completion
  fragment's disposition — phrase realization rejected,
  union HOLD-BY-GAP. Moves BC-7. [c82b5538, this
  correction]
- BC-8R P1a potential-only: the eq (union P .405), ir
  (.257) and gen (.213, closed .211) branch-union prices
  are withdrawn. The ir and gen branches stand
  HOLD-BY-GAP entire; the eq branch reverts to its
  banked-realization stratum with the union HOLD-BY-GAP.
  The fx, cp and cr strata stand as filed. Moves BC-8
  in part. [c82b5538, this correction]
- BC-9R L1 COMPANIONS: `l1_gen_notional`'s link price
  (97.1% any-usage, 728 hits) is withdrawn — the leaf
  stands HOLD-BY-GAP. `l1_fx_outstanding`,
  `l1_cr_outstanding` and `l1_eq_notional` stand. Moves
  BC-9 in part. [c82b5538, this correction]
- BC-12R B-SEVEN RESIDUAL CELL: the closure is
  withdrawn entire. The datesplit walk stands as a walk
  of one cell; merged into the withdrawn beacon7b set it
  closes nothing, and `p1a_gen_may_use` stands
  HOLD-BY-GAP with the other six. Moves BC-12. [this
  correction]
- BC-13R GEN SPINE (byref): the spine prices stand
  (instruments alone P .275 / R .279; completed node
  P .096 / R .030); the clause "gen L1 stage composes
  entire at P .029" is withdrawn — that composition
  consumed the beacon7b `l1_gen_notional` rows and
  reverts to uncomposed pending the cure. Moves BC-13
  in part. [991fe61f, this correction]
