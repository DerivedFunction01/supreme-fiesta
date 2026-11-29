# Stage–gold agreement — consolidated account (2026-11-29)

The decision stage (Liquid d1.2, carrying bar 0.70) against reader gold,
consolidated from the three populations where both sides stand. Stage
state per cell by the production roll-up: an accepted present_use span
certifies ACTIVE_YE; every span accepted with none present certifies
INACTIVE; any below-bar span leaves the cell RESIDUE (the stage declines
to certify). Gold is the register's current state; UNRESOLVED cells are
excluded from every denominator. Computed by
`scratch/stream/agreement.py` over the stored stage outputs — no new
spend. Figures are never pooled across populations: A and B differ in
construction (B's filings are the unregistered remainder, residue-enriched
by selection).

**Provenance is part of every figure (standing form).** Each population
below names its (assembly, instrument, bar) triple; a stage-vs-gold
figure published without those three is not reproducible and does not
count as an account. Every stage-vs-gold figure the register publishes
carries this provenance from this account forward.

## Population A — bar pass (shard 0; 445 cells compared)

Provenance: assembly = the priced v6 form (6,398 chars; skeleton +
R-A1 + R-D1..R-D8 incl. R-D2 v2, assembled from register v6);
instrument = Liquid d1.2 (`liquid/d1.2-20261116`); bar = 0.70 (the
carrier's carrying bar).

| class × era | compared | agree | residue | disagree |
|---|---|---|---|---|
| cp pre-2001 | 70 | 44 | 19 | 7 |
| cp FAS 133 | 16 | 14 | 2 | 0 |
| cp FAS 161 | 11 | 9 | 2 | 0 |
| cp offsetting | 4 | 4 | 0 | 0 |
| cp ASU | 4 | 3 | 1 | 0 |
| cr pre-2001 | 14 | 14 | 0 | 0 |
| cr FAS 133 | 3 | 3 | 0 | 0 |
| cr FAS 161 | 2 | 2 | 0 | 0 |
| cr offsetting | 2 | 1 | 1 | 0 |
| cr ASU | 4 | 3 | 1 | 0 |
| eq pre-2001 | 70 | 52 | 17 | 1 |
| eq FAS 133 | 16 | 11 | 3 | 2 |
| eq FAS 161 | 11 | 9 | 2 | 0 |
| eq offsetting | 4 | 3 | 1 | 0 |
| eq ASU | 4 | 2 | 2 | 0 |
| fx pre-2001 | 70 | 55 | 13 | 2 |
| fx FAS 133 | 16 | 10 | 6 | 0 |
| fx FAS 161 | 11 | 8 | 3 | 0 |
| fx offsetting | 4 | 3 | 1 | 0 |
| fx ASU | 4 | 2 | 2 | 0 |
| ir pre-2001 | 70 | 55 | 15 | 0 |
| ir FAS 133 | 16 | 11 | 5 | 0 |
| ir FAS 161 | 11 | 9 | 2 | 0 |
| ir offsetting | 4 | 1 | 2 | 1 |
| ir ASU | 4 | 3 | 1 | 0 |
| **A total** | **445** | **331** | **101** | **13** |

Decided-cell agreement 331/344 = 96.2%; residue share 22.7%.

## Population B — seen-pass1 queue (shards 1–3; 275 cells)

Provenance: assembly = the priced v6 form (6,398 chars, as A);
instrument = Liquid d1.2; bar = 0.70. The Jev failover was armed under
the rate-limit ruling; zero of the landed partial's 5,735 decided spans
were carried by the backup, so every B figure is d1.2's own.

| class × era | compared | agree | residue | disagree |
|---|---|---|---|---|
| cp pre-2001 | 26 | 18 | 7 | 1 |
| cp FAS 133 | 16 | 10 | 6 | 0 |
| cp FAS 161 | 12 | 9 | 3 | 0 |
| cp ASU | 1 | 0 | 1 | 0 |
| cr pre-2001 | 26 | 26 | 0 | 0 |
| cr FAS 133 | 16 | 16 | 0 | 0 |
| cr FAS 161 | 12 | 11 | 1 | 0 |
| cr ASU | 1 | 1 | 0 | 0 |
| eq pre-2001 | 26 | 16 | 10 | 0 |
| eq FAS 133 | 16 | 8 | 8 | 0 |
| eq FAS 161 | 12 | 6 | 5 | 1 |
| eq ASU | 1 | 1 | 0 | 0 |
| fx pre-2001 | 26 | 17 | 8 | 1 |
| fx FAS 133 | 16 | 11 | 5 | 0 |
| fx FAS 161 | 12 | 5 | 7 | 0 |
| fx ASU | 1 | 1 | 0 | 0 |
| ir pre-2001 | 26 | 14 | 11 | 1 |
| ir FAS 133 | 16 | 12 | 3 | 1 |
| ir FAS 161 | 12 | 5 | 7 | 0 |
| ir ASU | 1 | 0 | 1 | 0 |
| **B total** | **275** | **187** | **83** | **5** |

Decided-cell agreement 187/192 = 97.4%; residue share 30.2% (this
population was selected as the unregistered remainder; its residue share
is not the run's rate). Cross-check: B's 83 residue cells are exactly the
queue's residue set, all now carrying gold.

## Population C — eq × FAS 161 under the candidate assembly

Provenance: assembly = the candidate form (priced v6, 6,398 chars, +
the R-B7 bifurcated-form block, 572 chars → 6,970); instrument =
Liquid d1.2; bar = 0.70.

The 22 held cells re-decided with the bifurcated-form block added to the
assembly (the R-B7 input iteration): 12 cells carry gold. **8 agree,
4 residue, 0 disagree.** The candidate assembly never certifies wrong on
this basis; its one v6 disagreement (1529377) softens to RESIDUE, and the
cell's ACTIVE_YE rests on the spotted bifurcated form, per the settled
disposition.

## Every disagreement cell, named

False-active certifications (stage ACTIVE_YE, gold INACTIVE) — 2 across
720 compared cells: **106640 FY2017 ir** (A; the Whirlpool AOCI-residue
shape, contained by R-D2 v2 for the carrier at span level — the cell
certifies on a span the rule prices as residue) and **784977 FY1998 ir**
(B).

Missed-use certifications (stage INACTIVE, gold ACTIVE_YE) — 13:
A: 1287032 FY2007 eq; 16040 FY1997 cp; 23632 FY1996 cp; 34616 FY1996 cp;
53456 FY1999 cp and fx; 54480 FY1996 cp; 57528 FY1998 cp; 67472 FY1999
cp; 71824 FY2000 fx; 817720 FY2002 eq. B: 81033 FY1996 cp. The mass sits
in pre-2001 cp (7 of A's 13): era commodity prose the stage reads as
non-use — the named era-prose miss class, priced as a known cost that
routes to readers.

EXITED certifications are listed under the EXITED stratum below.

## The hard parts, as their own strata

**EXITED — does not clear.** The stage's outcome set has no exit state.
Across A+B, 10 gold EXITED_YE cells: 7 fall to RESIDUE (the stage
declines — readers decide them, the honest outcome) and 3 are certified
INACTIVE, wrong: 16040 FY1997 eq, 2098 FY1999 fx, 23194 FY2003 ir
(the remaining 4 A cells: 16040 FY2000 cp/ir, 19704 FY2000 ir, 3000
FY1999 cp, 75288 FY2005 fx — all residue; B: 23217 FY2000 ir and 30697
FY2009 ir residue). The model-ranked selection evidence points the same
way (stratum pass 1: 1 keeper in 4 accepted EXITED cells). Reader passes
remain the instrument for this stratum.

**Starved cells — presence unpriced.** CR FAS 133: A contributes 3 cells,
B 16 — all 19 are gold INACTIVE and the stage agrees on every one;
agreement on absence is total and agreement on presence is unmeasured,
because the cell's gold ACTIVE count is still zero. CP ASU: 5 cells
across A+B, 3 agree, 2 residue, gold ACTIVE count 2 programme-wide.
These strata clear nothing yet; their bases are named thin here rather
than smoothed into the headline rates.

**eq — clears on decided cells, at a residue price.** A: 105 cells,
77 agree, 25 residue, 3 disagree (one the EXITED cell above; 1287032
FY2007 and 817720 FY2002 missed use). B: 55 cells, 31 agree, 23 residue,
1 disagree (1529377 under v6 — under the candidate assembly, population
C, it is residue and the stratum shows 0 disagreements in 12). The eq
cost is the decline rate (~24% in A, ~42% in residue-enriched B), not
wrong certifications.

**Pre-2001 — clears except cp.** A: 350 cells, 220 agree, 64 residue,
10 disagree, 7 of the 10 in cp. B: 130 cells, 91 agree, 36 residue,
3 disagree. Decided agreement outside cp is ~97%; the cp exception is
the era-prose class named above.

## The framing answer

On decided cells the stage agrees with gold at 96–97% and certifies
false-active twice in 720 cells — the certified mass is safe to carry
without reader passes. The hard parts do not clear that bar: EXITED has
no stage form at all (3 of 10 certified wrong, the rest declined),
pre-2001 cp carries a certified-wrong miss class, starved-cell presence
(CR FAS 133, CP ASU) is unmeasured rather than agreed, and eq buys its
clean decided record with a quarter-to-two-fifths decline rate. Reader
passes remain necessary for exactly those strata and for the residue
everywhere (~23% on an unselected population); they are unnecessary for
the certified remainder.
