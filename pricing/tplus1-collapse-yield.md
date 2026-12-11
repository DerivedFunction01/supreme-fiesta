# Longitudinal t+1 collapse — separation yield (lane 10, consumer seat)

Joint commission of lanes 13 / 03 / 10 (combination input under
SPEC §7's staging, never a verdict form). Join of record:
`mining/tplus1-join.json` v3 (master 941bcdc; instrument
`mining/tplus1_join.py` at 59765ef; join cost 75.4 s wall, 31 shard
files, 7,318,877 pairs scanned, hp-envy) — lane 03's seat.
Population: the 76 S1∧closure cells of
`pricing/term-pass2-s1closure-cells.json` (6 EXITED_YE / 60
ACTIVE_YE / 10 INACTIVE at year t). Data:
`pricing/tplus1-collapse-yield-data.json`. All counts are
specimen-scale (the EXITED priced n is 5); the disposition below
rests on the direction of the counts and the named mechanism, not
on a rate estimate.

## Coverage (the cured availability account)

Availability on the filing population, as commissioned: 51 of 76
cells filed_and_in_matrix, 19 filed_not_in_matrix (coverage cells,
never collapses), 6 not_filed. Collapse is priced on **46 cells**
(filed, shard-observed at distance 1, support_t > 0): 5 EXITED,
32 ACTIVE, 9 INACTIVE. The register-bound v1/v2 table stands as
the join-cost and coverage record; this yield prices only on the
cured fields.

## The yield — the feature separates nothing in its direction

Shard grain, both definitions as stated in the instrument
(collapse-zero: support_t > 0 ∧ support_t1 = 0; collapse-fraction:
support_t1 ≤ 25% of support_t at support_t ≥ 4):

- **collapse-zero: fires on 0 of 46 priced cells** — 0/5 EXITED,
  0/32 ACTIVE, 0/9 INACTIVE. As a combination input paired with
  S1∧closure it keeps no EXITED cell at all: the separator's
  keeping power against the priced boundary is zero.
- **collapse-fraction: fires on 2 of 46, both off-target** — 0/5
  EXITED; 1 ACTIVE (799292 FY2004 ir, support 6→1) and 1 INACTIVE
  (891014 FY2007 ir, support 6→1). The only movement either
  definition registers anywhere in the population is against the
  classes the feature was built to leave behind.

Pre-2001 body grain (the held-body sub-table, kept separate as
commissioned; 27 of 28 rows priced): collapse-zero-body fires on
8 of 27 — **7 ACTIVE and the 1 priced EXITED** — and the ACTIVE
mass is one filer's whole-book disappearance (5272 FY2000, all
four classes, support → 0), a filer-level absence, not per-class
exits. The body grain's collapse marks filers leaving the held
population, not classes exiting.

## Mechanism, and disposition

The hit/support vector measures **vocabulary presence in the next
filing** — live positions, comparative and historical mentions,
and boilerplate all fire the same leaves — not live-book presence.
A class that exits in year t is still written about in year t+1
(prior-year comparatives, the exit's own accounting tail, residual
disclosure), so its vector does not collapse; and a filer that
leaves the held population collapses every class at once, which is
a coverage event wearing the feature's shape. Both grains show
the same object from two sides.

**Disposition: the longitudinal t+1 collapse feature is
eliminated as a combination input** — at shard grain it keeps 0/5
EXITED under either stated definition and its only fires are
off-target; at body grain its fires are ACTIVE-dominated and
single-filer-driven. Nothing is carried: a redefinition (e.g.
collapse restricted to position-bearing leaves) would be a new
feature with a new population price, not an iteration of this
one, and is not proposed from this seat. The 60-cell ACTIVE
partial-closure mass inside S1∧closure stands exactly where
term-pass-2 left it — separated, where it is separated, by the
read, not by this longitudinal form.
