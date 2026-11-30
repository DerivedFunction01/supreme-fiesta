# Post-2001 leaf-space leg — pass 1 (external candidate item 5)

Findings first. The leaf space prices post-2001 gold where ACTIVE
support exists in the joined set — IR strongly, FX by combination —
and the binding constraint is coverage, not signal: of 287 gold
accessions in FAS 133 + FAS 161, only 86 join the hit matrix
(~30%), so every price below is a price on the joined subset,
named as such. On that subset: FAS 133 A-ir carries 13 standalone
leaf survivors and 13/15 combination survivors (15/15 in the plus
space); FAS 133 A-fx carries 4 leaf survivors and 15/15
combinations. CP, CR and EQ ACTIVE cells are support-starved in
the joined set — FAS 133 A-cp has 8 ACTIVE units joined and emits
no combination at all; FAS 133 A-cr has zero ACTIVE units joined
(all 54 joined rows INACTIVE) and is degenerate, not priced; FAS
161 A-eq has 2. The B (INACTIVE) sides separate broadly, with the
standing base-rate caution at its sharpest on FAS 133 B-cr, whose
joined rows are 54/54 INACTIVE — its 35 leaf survivors are the
base rate, not separation.

Instrument: `mining/era_leaf_leg.py` — register units per era ×
class joined by accession to the venue-resident EFTS hit shards
(34 files, 9,455,207 pairs, 747,645 docs); per era-basis: leaf leg
(every matrix leaf priced standalone on the pricing half),
combination leg (`leg_combinations` over leaf firings), plus leg
(leaf firings + `abs:` battery absences + longitudinal features —
the matrix-derivable part of combination-plus). Body-bound spaces
do not enter and are named in the output: TF-IDF, `ph:` phrases,
`sf:` subject forms, `frame:` n-grams, manner/exotic categoricals.
Run of record `derivative-mining-era-leg-20261130T023146Z` on
hp-envy, exit 0, wall 59 s (first fire failed on a single-state
derivation half in the tree walk — FAS 133 cr — and the instrument
now names degenerate bases instead of crashing; the harness's
`leg_combinations` is untouched). Data: `mining/era-leaf-leg.json`.

## Coverage

| era | class | register rows | joined |
|---|---|---|---|
| fas133 | ir/fx/cp/cr/eq | 164/163/162/163/163 | 55/54/54/54/54 |
| fas161 | ir/fx/cp/cr/eq | 175/175/175/175/176 | 44 each |

## Survivors by basis (leaf / combination / plus)

FAS 133: A-ir 13 / 13 / 15 — A-fx 4 / 15 / 15 — A-cp 0 / 0 / 0
(8 ACTIVE joined) — A-cr degenerate (0 ACTIVE joined) — A-eq 0
(5 ACTIVE joined). B-ir 1 / 5 / 15 — B-fx 2 / 0 / 15 — B-cp 25 /
12 / 15 — B-cr 35 (base rate; see above) — B-eq 30 / 15 / 15.

FAS 161: A-ir 7 / 4 / 3 — A-fx 2 / 0 / 0 — A-cp 2 / 0 / 0 (the
first CP ACTIVE leaf survivors in any post-2001 cell, at 9 ACTIVE
joined) — A-cr 0 (4 ACTIVE) — A-eq 0 (2 ACTIVE). B-ir 1 / 11 / 8 —
B-fx 5 / 0 / 15 — B-cp 6 / 4 / 11 — B-cr 24 / 5 / 14 — B-eq 27 /
15 / 15.

## Reading

The candidate's construction is confirmed and now run: the
leaf + combination legs extend past 2001 on the hit matrix
without bodies, and the era prices rhyme with the pre-2001
account — IR's vocabulary carries, FX needs combination, CP's
ACTIVE side starves. What would move these numbers is not a
better leg but a bigger joined set: the hit store's population
covers the gold accessions of these eras at ~30%, and the
ACTIVE-side cells for cp/cr/eq sit at 0–9 joined units. That
coverage is a harvest-population fact (lane 02's side); this
pass names it as the era leg's binding constraint and prices
everything the joined set supports.
