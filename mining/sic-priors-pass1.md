# SIC × era priors — pass 1 (external candidate item 3)

Findings first. SIC 2-digit, admitted only as a combination-plus
input and never priced standalone, is inert on this corpus: adding
`sic:<2-digit>` features to the plus space changes no survivor
count on any of the seven bases, and exactly one SIC-touching
family survives anywhere — seven association rules on B-fx, all
the same shape (`gen.fair_value` + one partner + `sic:49`, .833
precision on 12 firings toward INACTIVE). SIC 49 is electric and
gas utilities; the rules label a sector whose fair-value prose is
already priced by the plus space without the label (B-fx's
plus-only leg survives 15/15). The prior adds a name to an existing
pattern, not separation. One search artifact is named rather than
credited: A-cp's tree survivors move 1 → 2 when the SIC features
enter, but the extra path carries no `sic:` feature — the enlarged
feature set perturbs the greedy tree's path choices; it is not a
SIC contribution.

Instrument: `mining/sic_priors.py` — per basis, the pipeline's
extended (combination-plus) feature sets priced with and without
`sic:` features through the harness's own apriori + depth-≤4 tree
forms at identical constants. The (cik → sic) map was built
venue-side from the SEC submissions API for exactly the basis
CIKs (`mining/sic-map.csv`, 29 filers — the pre-2001 gold panel's
filer set); coverage is 1.0 on every basis. Named limitation, as
designed: the map carries the filer's current submissions SIC,
not a historical series, so a filer whose business changed since
the 1990s is labelled by its present industry. Run of record
`derivative-mining-sic-20261130T023753Z` on hp-envy, exit 0,
wall 890 s. Data: `mining/sic-priors.json`.

## Survivor counts, plus space → plus + SIC

| basis | assoc | tree | SIC-touching survivors |
|---|---|---|---|
| A-fx | 15 → 15 | 1 → 1 | 0 |
| A-cp | 15 → 15 | 1 → 2 (no sic feature in the extra path) | 0 |
| B-ir | 14 → 14 | 1 → 1 | 0 |
| B-fx | 15 → 15 | 1 → 1 | 7 assoc, all sic:49 with gen.fair_value |
| B-cp | 0 → 0 | 0 → 0 | 0 |
| B-cr | 15 → 15 | 1 → 1 | 0 |
| B-eq | 15 → 15 | 1 → 1 | 0 |

## Reading

The candidate's premise — that industry conditions the vocabulary
enough to sharpen combinations — does not survive contact with
this panel: the pre-2001 gold panel is 29 filers, so a 2-digit SIC
feature is close to a filer-identity feature, and the one place it
fires (utilities on B-fx) it rides a pattern the leaf space
already carries. On a wider panel the same test would be worth
re-running — the era leg's coverage finding (item 5) is the
binding constraint there too — but on the corpus that exists, SIC
priors are priced and not adopted as a cascade input from this
seat.
