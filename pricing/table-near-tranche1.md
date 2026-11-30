# Table-era NEAR tranche 1 (lane 08)

Findings first. Twenty-eight NEAR leaves generated from the
table eras' own material, in the standing valid forms only —
bare-token NEAR operands, widths in the query, flat cascades
with no grouping parentheses (lane 02's NEAR-COUNTS-REPORT
mechanisms: a quoted NEAR operand counts empty by
construction; a parenthesized NEAR leg counts zero against
1,722 flat). The machine-readable set is
`pricing/table-near-tranche1.json` (leaves schema, kind
`near`, source `table-near-lane08`). Counts are lane 02's, in
tranche form; survivors stage at lane 13; yield is reported
per tranche on the counts' return.

## Families

- **statement-location (10)** — the checklist's reporting
  family in its NEAR shape by construction: an outcome verb
  (recognized / presented) NEAR(10) the location noun
  (balance), class carried by a quoted instrument AND leg,
  per class. The EFTS analogue of pass 1's loc_table, which
  priced strongest of the six shapes in every era.
- **table-vocabulary (11)** — pass 1's other priced shapes as
  NEAR: the notional-table form (instrument NEAR(20)
  notional, per class) and the offsetting-table forms
  (derivative NEAR(15) gross, derivative NEAR(20) collateral)
  for the classes whose offsetting tables the era carries
  (ir / fx / cr).
- **census-residual (4)** — the census's hunt order as NEAR:
  cp futures NEAR(15) outstanding and commodity swap
  NEAR(20) notional (the CP ACTIVE scarcity); eq warrant
  NEAR(15) liability (the R-B2 liability-classification shape
  that grounded eq ACTIVE repeatedly in the drain rounds) and
  accelerated NEAR(10) repurchase (the ASR exit shape).
- **libor (3)** — the LIBOR set's priced ir features as NEAR:
  libor NEAR(15) transition, libor NEAR(15) cessation, sofr
  NEAR(15) swap — the families that fired only in the ASU era
  and only on ir users in the held population.

## Yield — tranche 1 counts (lane 02, run …T094524Z; master at effe84a)

**28 of 28 leaves counted nonzero on 10-K and 10-Q — full
survival at the counts leg; no leaf retires as a population
zero.** EX-13 reads zero on all 28, the battery's standing
pattern for exhibit documents (the master's AOCI anchor leaf
reads EX-13 0 likewise), not a leaf defect. 10-K counts by
family:

- statement-location: 4,068–44,490 — cr smallest (recognized
  5,504 / presented 4,068, matching cr's thin population),
  eq largest (44,490 / 33,174 on the warrant leg's breadth).
- table-vocabulary: 2,882–25,158 — cp_notional scarcest of
  the notionals (3,305, matching cp's table scarcity);
  offsetting forms 3,068–9,637.
- census-residual: cp_futures_open 1,615 — the tranche's
  scarcest leaf, as designed for the CP ACTIVE hunt;
  eq_warrant_liability 17,013 (broad — stage scoring prices
  it); eq_asr 4,944 — **struck under SPEC §7 (below)**;
  cp_swap_notional 14,300.

**Anchoring strike (SPEC §7, owner rule 2026-11-30,
retroactive).** One leaf of the 28 is unanchored:
`eq_asr` (`accelerated NEAR(10) repurchase`) — neither term
is an instrument noun, a class/underlying term, a hedging
form, or "notional", so its counts are a generic search and
its survival standing above is struck. It re-runs in
anchored form as supplement leaf `t08.n1_eq_asr_anchored`
(`"accelerated share repurchase" AND forward`;
`pricing/table-near-supplement-asr.json`). The other 27
leaves each carry an anchored term (an instrument phrase
leg, "derivative", "notional", a class/underlying term —
the libor leaves anchor on LIBOR/SOFR as the ir class's
underlying reference rates) and their yield stands. The
tranche's survival account therefore reads 27 standing +
1 struck-and-re-issued.
- libor: cessation 1,842 (era-concentrated, as priced),
  transition 6,991, sofr_swap 2,000.

The run's hits phase died on an EFTS-side HTTP 500 window
(~12:29Z, three runs identically — not a leaf); the tranche
re-fired as derivative-efts-counts-t08-20261130T130931Z and
its hit sets land at lane 13's intake on completion, which
is where survivor staging happens.

## Phrase-first supplement (SPEC §7, owner rule 2026-11-30)

Three of this tranche's NEAR constructions are contiguous
in their specimens and are re-expressed in phrase form in
`pricing/table-near-supplement-phrase.json` (13 leaves):
`warrant NEAR(15) liability` → `"warrant liability"` (the
balance-sheet caption itself); `libor NEAR(15)
transition/cessation` → `"libor transition"` /
`"libor cessation"` under a swap leg; and the
statement-location family's attested core phrases
(`"recognized in earnings"`, `"recognized in other
comprehensive income"`) per class under the instrument
legs. The NEAR originals' counts stand as measurements;
the phrase forms are the staged forms. The remaining NEAR
leaves stand on their specimen basis — interrupted
constructions: notional and offsetting forms span table
rows, amounts, and instrument lists, and the width prices
that interruption.

## Cascade-role classification (SPEC §7, owner rule 2026-11-30)

The statement-location, table-vocabulary, and
census-residual families are usage/activity forms (outcome
verbs in location proximity, notionals, position states)
and keep role `evidence`. The libor family is a mention
form — it finds LIBOR-transition language, which rides debt
as readily as derivatives — and carries role `context`, as
does the anchored ASR supplement leaf (an arrangement's
existence, not a position state). Context leaves stage as
population, never as cascade candidates.

## What testing means here

Each leaf is counted over the EFTS population by lane 02's
counts route (venue-side; no EFTS work runs on the agent VM).
A leaf survives on a nonzero count at a plausible scale for
its family; a mechanism zero (a form defect) is distinguished
from a population zero (the shape does not occur) by lane
02's battery discipline, and only population zeros retire a
leaf. Survivors stage at lane 13 for hit-level pricing
against gold in the ordinary form.
