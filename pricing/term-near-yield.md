# Termination NEAR tranches — yield account (lane 10)

Per-leaf yield for the termination family's EFTS test tranches, in
the commissioned form: kept / eliminated / carried per leaf, never
a tranche-level rate. A leaf is eliminated on its count (zero in
valid form), eliminated on the stage's scoring (its scored spans
read off-form), or kept into the family's test input; a leaf whose
scoring has not run is carried, named as such.

## UNMARKED under the owner's anchored-term rule (2026-11-30)

Six tranche-1 leaves carried no derivative anchor operand and
are unmarked — their counts and gold-overlap prices below
measured generic populations and their priced standings are
struck (the figures stand in the record as the audit's evidence,
not as prices): term.t1.gen_expired_unexercised,
term.t1.gen_terminated_outstanding,
term.t1.gen_reclassified_discontinued, term.t1.gen_settled_cash,
term.t1.ir_rights_exercised, term.t1.eq_repurchase_completed.
Anchored re-expressions and the re-run stand in
`pricing/term-near-anchored-corrections.md`. The remaining 14
tranche-1 leaves are anchored and their standings stand.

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

## Tranche 1 — gold-overlap leg landed (lane 13's pricing)

Lane 13 priced the landed hit sets against register heads
(record: scratch/stream/termnt-gold-pricing.json). The account,
entered plainly: **no leaf prices as an EXITED spotter on gold
overlap** — EXITED counts are small on every leaf (the register's
EXITED population is ~67 filings; the overlap ceiling is low),
and the mass closure leaves fire on live books:
ir_swap_terminated 41 ACTIVE / 0 EXITED / 14 INACTIVE over 58
gold hits; ir_swap_december the strongest activity profile at
121 ACTIVE + 11 EXITED against 34 INACTIVE over 171.
ir_rights_exercised and eq_repurchase_completed price as context
mass. The cr pair stands **unpriced on this leg, not eliminated**
(cds_matured: 458 raw hits, zero gold overlap) — the family's
EXITED leg prices it through the draws, cr EXITED first.

Disposition on this leg: no leaf is kept as an EXITED spotter and
none is eliminated — the priced leaves stand as what the family's
standing form always said termination leaves are: **combination
and context inputs to a combination verdict** (checklist
termination row: EXITED is a combination verdict, never a single
detector). ir_swap_december is named the strongest activity
profile of the tranche on this pricing. The span-scoring half of
the leg — span text over the gold-overlap filings, via
capture+spanmap — is commissioned from this seat as the leg's
completion; its readings enter here when they land.

Grain reconciliation for that half (lane 13's word, 2026-11-30):
the pricing record's figures are **hit-line grain** (hits joined
to register heads on (cik, report year), no accession or form
restriction — ir_swap_december's 171 is gold-matched hit lines,
not filings); the span leg's population is lane 02's derivation,
**103 distinct gold filings, accession-exact** (46 on
ir_swap_december) — the documents gold was read on, which is
what the scored spans live in. The 103 are the population of
record for the span leg entire; no delta capture is owed, and
the pricing record's figures stand for the leaf-ranking use they
were built for.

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

## Tranche 1 — span leg landed (lane 02's assembly; this seat's pricing)

Lane 02's fresh span assembly (the flagged stream scripts
dropped entire, none of their text reused; span_build.py authored
fresh at that seat) staged 103 of 103 filings —
scratch/stream/termnt/span-out.jsonl, every body sha-verified
against the store manifests before entry. This seat's pricing
(`pricing/term_span_pricing.py`, data
`pricing/term-span-leg-data.json`) joins each anchored leaf's
hits accession-exact to the span population and tallies, per
filing, whether the leaf's class spans carry the leaf's closure
token, by the gold state of the leaf's class. The six unmarked
leaves are excluded — span readings do not revive struck
standings.

Readings: **ir_swap_december localizes perfectly** — token spans
on 46 of 46 gold-overlap filings (35 ACTIVE / 2 EXITED / 9
INACTIVE): the strongest activity profile at the line grain is
confirmed at span grain, an activity/context form, not a spotter.
ir_swap_terminated localizes 10 of 10 (8 ACTIVE / 2 INACTIVE /
0 EXITED). **gen_discontinued_hedge prices as the flag family's
event form**: 12 of 13 filings carry discontinu- spans, all 13
ACTIVE — dedesignation events sit on live books, exactly as
term-pass-1 found the flag population (all heads ACTIVE_YE).
cp_futures_settled's spans sit on INACTIVE books (4 of 4,
settlement language as futures context mass). fx_forward_settled
localizes on its ACTIVE filings (3 of 3) and misses its one
EXITED filing's spans (0 of 1 — specimen-scale, named not
priced). Five leaves have **zero overlap with the accession-exact
population** (cp_commodity_terminated, cr_cds_terminated,
cr_cds_matured, ir_payoff_swap, ir_swap_unwound): unpriced on
this leg, not eliminated — their price runs through the draws,
as the cr pair's already did.

Span-leg disposition, completing tranche 1's third leg: no leaf
is an EXITED spotter at either grain; the tranche stands as
combination/context inputs with two named forms —
ir_swap_december (activity profile) and gen_discontinued_hedge
(dedesignation-event form) — and the unpriced five carried to the
draws.

## Role classification under the cascade-anchor rule (owner, 2026-11-30)

Cascade leaves anchor for usage and activity: a leaf composed
into a class cascade must return the filer's own position /
activity population; a mention-finding query is a
context/population leaf, never a cascade leaf. Applied to this
seat's staged candidates:

- **Cascade candidates (closure-leg role)**: the anchor ×
  closure-verb NEAR pairs of tranches 1, 2 and the anchored
  re-runs — they return filings where a class instrument and a
  closure event co-occur, the filer's own closure activity, and
  compose into the cascade as its closure leg (a combination
  input, per the family's standing form — never a verdict alone).
- **Context/population, not cascade**: ir_swap_december — its
  strength is a dated-mention profile (a month token finds dated
  mentions, the rule's specimen shape), however strong its
  activity correlation; gen_discontinued_hedge — a
  dedesignation-event form feeding the flag read, priced on live
  books as context for the flag, not a cascade leaf;
  ir_payoff_swap — a causation-context pair. These stage as
  context/population leaves and are not offered for cascade
  composition.
- No phrase-existence leaf is staged by this seat for cascade
  composition (the one phrase leaf authored, "close out", was
  struck under the anchor rule and replaced by an anchored pair).
- Companion form: every leaf record in this seat's tranche files
  carries its literal EFTS query expression in its tuple — the
  register lane 02 publishes reads the queries from the leaves
  themselves.

## Phrase-first rule applied (owner, 2026-11-30): no re-expression

Phrase form first; NEAR is the list fallback — a NEAR leaf whose
construction is contiguous in its specimens re-expresses as an
exact phrase leaf. Measured at this seat over the span assembly
(`pricing/term_contiguity.py`, data
`pricing/term-contiguity-data.json`): for each anchor ×
closure-form pair, over the anchor class's span texts in the 103
gold filings, adjacent occurrences (anchor immediately beside
the form token, either order) against all spans carrying both
tokens. **Every pair with a real population is
interruption-dominant**: adjacent share ≤ 0.083 (fx expire 4/48
the highest; ir terminat 6/119, ir matur 2/207, ir settl 4/116,
cp pairs 0 across 24–46 spans each). The termination
construction in specimens is grammatically interrupted —
auxiliaries, articles, objects and instrument lists intervene
between instrument and closure event — which is the rule's named
fallback case: NEAR stands, its width pricing the interruption.
The single adjacent-dominant pair (ir unwind, 1 of 1) is
specimen-scale and founds nothing. **No leaf of this seat's is
re-expressed; all NEAR forms stand as authored.**

## Present-usage lock rule applied (owner, 2026-11-30)

A good contiguous phrase is locked in by a present-usage anchor
(the filing's own year in the assertion's date position, or a
present-usage word — now, currently, presently, and kin); a
phrase candidate without its lock is a population leaf, not the
locked form. Applied at this seat: **no phrase candidate is
staged by this seat in either form** — the termination family's
candidates are NEAR pairs (its constructions measured
interruption-dominant under the phrase-first rule) and its one
phrase leaf was struck under the anchor rule. The lock stands as
a staging requirement on any future phrase candidate in this
seat's tranches: it stages only with its lock slot named, in the
EFTS realization lane 02 settles and the slot form lane 03's
templates carry; an unlocked phrase candidate stages as
population, never as the locked form.

## Tranche 2 (pricing/term-near-tranche2.md) — counts pending

Staged at lane 02 as derivative-efts-counts-termnt2; fires on the
next free local slot. Yield enters here on its return.
