# Beacon chain scoring — shard A priced fragment (lane 14, 2026-12-03)

Register scored: `pricing/beacon-chain-firing.json` (62 leaves /
3,100 cells), priced under the beacon-chain protocol in
`pricing/instrument-menu-family.md` — successive intersections
link by link, OR branches priced per branch and never pooled,
the two prices (class price on the fixed beacon node, state
price on the links) kept separate throughout. Data companion:
`pricing/beacon-chain-scoring-20261203.json`.

**Delivery as it stands:** shard A
(`derivative-efts-counts-beacon-a-20261203T151817Z`, local-main,
run COMPLETE) banks counts for 31 leaves but accession-level
hit sets for only **24** — seven leaves stand counts-only inside
the completed run (named in the gap list). Shard B
(`derivative-efts-counts-beacon-b-20261203T151809Z`) FAILED with
counts only; its 31 leaves are the fragment's main gap, listed
leaf by leaf below, and price on the re-drive's terminal
collection. Eliminated branches (ZERO, dated closure,
dedesignation-as-detector, J-P1 population anchors) were not
fired and are not priced; read-level branches are
carried-not-fired and are not priced.

**Specimen frame:** register current heads, decided states
only, accession filing-year 2001–2025 — the menu chain frame.
**Join: accession-exact, with dash normalization on both
sides** (hit adsh and register accession alike stripped of
dashes; the unnormalized join silently drops the
dashed-accession minority and understates support — the
mechanism settled at this seat today). Frame per class:
ir 4,724 (usage 1,322; EXITED 125), fx 4,723 (1,106; 102),
cp 4,724 (577; 35), eq 4,727 (736; 86), cr 4,727 (297; 17).
Nine accessions registered under two keys with divergent
states (ir 3, fx 4, cp 2) cannot take an accession-exact join
and are dropped from the frame, named here. Spine hit sets:
L0 anchors from the chain-a/chain-b shards; L1 companions from
the t08 counts run's hit store.

## Verdicts

- **Chain 1, branch T1a (core closure) — REJECT the hit-set
  realization as an EXITED_YE detector, all five classes.**
  Branch state prices (leaf union, target EXITED): ir P .085 /
  R .168, fx P .022 / R .039, cp P .013 / R .200, eq P .020 /
  R .058, cr P .016 / R .235. The hits land on ACTIVE_YE at
  5–30× the EXITED yield in every class (ir: 161 ACTIVE
  against 21 EXITED over 246 specimens) — a filer that closed
  a position usually still holds the class, and document-level
  co-occurrence cannot read "none held at the anchor". The
  spine intersections do not cure it: anchor ∧ branch prices
  ir P .096, and anchor ∧ L1 ∧ branch P .083 — the closing-in
  concentrates ACTIVE mass, not the target state. Lane 11's
  evidence-basis T1a price (8/15 EXITED, 0/73 false) stands on
  its own basis and is not restated here; what is rejected is
  the hit-set form as a state detector.
- **Chain 1, branch T1b (completion) — REJECT at hit-set
  level for ir and fx** (on-frame n = 13 and 7; EXITED yield
  1 and 0 — no measurable state price). **cp and cr T1b:
  HOLD-BY-GAP** — both leaves are counts-only inside shard A.
- **Chain 1, branch T1c (causation, ir) — REJECT for the
  banked realization.** `terminated_repaid` prices P .039 as a
  leaf (154 specimens, 6 EXITED, 97 INACTIVE) and P .061 in
  chain form; the branch is in any case incomplete —
  `cancelled_repayment` is counts-only inside shard A.
- **Chain 2, branch N1a (express denial) — REJECT as an
  INACTIVE detector for ir, cr and eq.** ir (the
  `does_not_use` realization; `did_not_enter` is counts-only):
  P .222 / R .011 — 126 of 162 on-frame hits are usage states
  (115 ACTIVE, 11 EXITED). cr (full branch): P .488 / R .005,
  half the hits ACTIVE. eq (full branch): P .200 on n = 10,
  eight of them usage. The denial phrases are document-level
  AND legs: the pair co-occurs in ACTIVE filers' scoped and
  policy prose, so the hit-set form does not reproduce lane
  11's evidence-basis N1a price (92 rows, 0 ACTIVE, 0 EXITED),
  which stands on its own basis. **fx N1a: HOLD-BY-GAP** (the
  branch is partial — `does_not_use` counts-only; the banked
  realization prices on n = 3). **cp N1a: HOLD-BY-GAP** (both
  realizations counts-only inside shard A).
- **Chain 2 branches N1b / N1c, Chain 3 (P1a), the gen
  branches, and the four bch.l1 companions — HOLD-BY-GAP,**
  all in shard B (31 leaves, listed below). P1a is
  potential-only by checklist item 1 in any case: it converts
  to a filing state only through J-X2 at a whole read, so its
  eventual hit-set price is a stratum price, never a detector
  price.

**v2.7 guard intersection: EMPTY.** The delta commission's
group (1) candidates live in `pricing/v27-candidate-firing.json`
and its supplement; every candidate id is a `*_v27` id and
every shard A leaf id is a `bch.*` id — verified mechanically,
the sets share no leaf, so no guard is priced in this fragment
and none is double-counted against the v2.7 candidate fire.

## The two prices

**Class price — the beacon node alone** (the node's class
certainty; reported as the pair's first member, priced on this
frame from the banked anchor hit sets; consistent with the
menu chain fragment's anchor prices under register growth):

| class | anchor | specimens hit | ACTIVE / EXITED / INACTIVE | P (usage) | R (usage) |
|---|---|---|---|---|---|
| ir | "interest rate swaps" | 1,261 | 859 / 66 / 336 | .734 | .700 |
| fx | "foreign currency swaps" | 111 | 100 / 2 / 9 | .919 | .092 |
| cp | "commodity swaps" | 120 | 63 / 4 / 53 | .558 | .116 |
| eq | "equity swaps" | 106 | 47 / 6 / 53 | .500 | .072 |
| cr | "credit default swaps" | 334 | 201 / 12 / 121 | .638 | .717 |

**State price — the links.** Per leaf (target state in
brackets; full table in the data companion):

| leaf | hits | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|
| t1a ir settled [EXITED] | 121 | 73 / 12 / 36 | .099 | .096 |
| t1a ir terminated [EXITED] | 142 | 100 / 10 / 32 | .070 | .080 |
| t1a ir unwound [EXITED] | 8 | 4 / 0 / 4 | .000 | .000 |
| t1b ir completed [EXITED] | 13 | 5 / 1 / 7 | .077 | .008 |
| t1c ir terminated_repaid [EXITED] | 154 | 51 / 6 / 97 | .039 | .048 |
| t1a fx terminated [EXITED] | 110 | 65 / 2 / 43 | .018 | .020 |
| t1a cp settled [EXITED] | 339 | 198 / 3 / 138 | .009 | .086 |
| t1a cp terminated [EXITED] | 306 | 85 / 5 / 216 | .016 | .143 |
| t1a eq terminated [EXITED] | 143 | 24 / 5 / 114 | .035 | .058 |
| t1a cr terminated [EXITED] | 143 | 25 / 2 / 116 | .014 | .118 |
| n1a ir does_not_use [INACTIVE] | 162 | 115 / 11 / 36 | .222 | .011 |
| n1a cr does_not_use [INACTIVE] | 34 | 17 / 1 / 16 | .471 | .004 |
| n1a cr did_not_enter [INACTIVE] | 10 | 4 / 1 / 5 | .500 | .001 |
| n1a eq does_not_use [INACTIVE] | 5 | 4 / 0 / 1 | .200 | .000 |
| n1a fx did_not_enter [INACTIVE] | 3 | 2 / 0 / 1 | .333 | .000 |

No link carries its state at document level: the best EXITED
precision any termination leaf reaches is .099 (ir settled),
and the denial leaves' usage bleed is the family's dominant
mass. The links' prices are population prices, and the
verdicts above read them as such.

## Closing-in curves (successive intersections, universe accessions)

Chain 1 / T1a, per class — L0 anchor → ∧ L1 companions → ∧
branch; the L1 link's status rides each row:

| class | L0 | ∧ L1 | ∧ branch (no L1) | ∧ L1 ∧ branch | L1 status |
|---|---|---|---|---|---|
| ir | 134,795 | 58,052 | 19,511 | 9,913 | partial (t08 notional banked; `ir.near_swap_outstanding` not banked in any delivered store) |
| fx | 4,712 | 2,192 | 679 | 322 | partial (t08 notional banked; `bch.l1_fx_outstanding` shard B) |
| cp | 10,144 | 3,016 | 3,390 | 1,339 | full (both t08 companions banked) |
| eq | 4,470 | — | 398 | — | gap (shard B + lane-15 anchors) |
| cr | 12,358 | — | 1,796 | — | gap (ndx companion not banked; `bch.l1_cr_outstanding` shard B) |

The curves close in by an order of magnitude at the branch
link in every class — and the on-frame composition does not
move toward the target state at any link (chain-form prices
in the companion). The collapse is real and it is not
discriminating: the intersection is carried by ACTIVE mass
throughout, which is the population-form signature the
protocol names. Chain 2 / N1a curves and the T1b / T1c curves
stand in the data companion in the same form.

## Named gaps — what prices on shard B's collection

**Shard B (31 leaves, counts only, re-drive owed):**
bch.l1_cr_outstanding, bch.l1_eq_notional,
bch.l1_fx_outstanding, bch.l1_gen_notional,
bch.n1a_gen_did_not_enter, bch.n1a_gen_does_not_use,
bch.n1a_gen_no_derivative_financial_instruments,
bch.n1b_cp_none_outstanding, bch.n1b_cp_not_outstanding,
bch.n1b_cr_none_outstanding, bch.n1b_cr_not_outstanding,
bch.n1b_eq_none_outstanding, bch.n1b_eq_not_outstanding,
bch.n1b_fx_none_outstanding, bch.n1b_fx_not_outstanding,
bch.n1b_ir_none_outstanding, bch.n1b_ir_not_outstanding,
bch.n1c_npns_exception, bch.n1c_npns_phrase,
bch.p1a_cp_may_enter_into, bch.p1a_cp_may_use,
bch.p1a_cr_may_enter_into, bch.p1a_cr_may_use,
bch.p1a_eq_may_enter_into, bch.p1a_eq_may_use,
bch.p1a_fx_may_enter_into, bch.p1a_fx_may_use,
bch.p1a_gen_may_enter_into, bch.p1a_gen_may_use,
bch.p1a_ir_may_enter_into, bch.p1a_ir_may_use.

**Counts-only inside shard A's completed run (7 leaves;**
counts totals in the companion): bch.n1a_cp_did_not_enter,
bch.n1a_cp_does_not_use, bch.n1a_fx_does_not_use,
bch.n1a_ir_did_not_enter, bch.t1b_cp_completed,
bch.t1b_cr_completed, bch.t1c_ir_cancelled_repayment. The
run's face reads COMPLETE; its progress file harvested zero
hit cells for these seven, so no hit-set price exists for
them in this delivery.

**Spine companions not banked in any delivered store:**
`ir.near_swap_outstanding` and `cr.ndx_cds_pl_near_notional`
(no counts in any banked efts-counts run) — the ir L1 link is
partial and the cr L1 link is entire-gap until a store banks
them.

## What closes the gaps

Shard B's re-drive terminal collection (commissioned at lane
02's runner seat) prices the 31 shard-B leaves and completes
the N1b / N1c / P1a / gen branches and the bch.l1 companions
on this same frame. The seven counts-only shard-A leaves and
the two unbanked spine companions need a hits-phase harvest
of their standing counts — no new counts fire; the counts
already stand.
