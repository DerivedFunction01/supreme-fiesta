# Rated-feature register fragment — family: gtrev2b (lane 03, ML strand)

For lane 14 successor (cascade strata design) and the
coordinator. Ratings are a selection stratum for cascade
design; they never label. Gold entry stays blind-read.

**Basis.** Feature = leaf fires for a register cell iff a
hit row's adsh equals the cell's accession, dashes
normalized away on both sides (the cured join). Register:
`knowns.csv` at fire time, 35,875 decided cells. Hit sets:
lane 02's gentemplate rev2 pair — shard 2 assembled from
runs `derivative-efts-hits-gtrev2b2rd2-20261204T125809Z`
(697,171 lines, sha256 c08b8a4e…) and
`derivative-efts-hits-gtrev2b2rd4-20261204T190026Z`
(319,187 lines, sha256 c7d6f2cd…) under the one assembly
rule of record (rd4's complete walk of the
amounts-reclassified 10-Q 2015 cell replaces rd2's 2,300
partial-pagination rows for that cell), shard 1's 76,665 —
pair total 1,090,723, pair agreement exact on all 47
leaves against lane 13's register bar (shard-2 walk basis
1,014,058). Instrument `mining/feature_rating.py`; machine
output deposited as `mining/rating-gtrev2b.json` (sha256
decd28d4…). Run of record
`derivative-mining-rating-gtrev2b-az-20261205T001644Z` on
azure, ran-green.

**Assembly note for the rating form.** The rating consumes
leaf → accession sets, so its assembly is the set union of
the three banked hit files: rd2's partial-page rows for the
re-walked cell add at most accessions from a partial page
of the same query whose complete walk is in rd4 (a subset
by construction of pagination). The row-count assembly
above is the pair-agreement bar; the rated sets are
identical under either form.

**Rating form.** Per leaf × class: global, era-level
(pre2001 / fas133 / fas161 / offsetting / asu), shrunk
mixtures w·era + (1−w)·global, w = n_e/(n_e + k),
k ∈ {25, 100, 400}. Separation = recall on ACTIVE_YE −
hit rate on INACTIVE. Support floor 5. 98 leaves rated,
128 era inversions, 95 co-hit clusters. Variant winner is
**era** in ir, fx and cp (era scores .060 / .051 / .042
against global .045 / .038 / .024) — the family's readings
are era-carried, price them per era, not pooled.

## Character of the family

The mirror image of gtrev2a. Where rev2's verbatim
entry-verb leaves confirm (high precision, thin recall),
rev2 shard B's bound and context leaves FIND: the family's
mass sits in `gt2_c_aoci_bound_deriv` (2,531 register
accessions; recall .72 on cr, .55 on ir, .54 on fx at
precision .10–.38) and `gt2_c_ineffective_portion_bound`
(609; recall .30 cr / .22 ir / .20 fx, precision up to
.65 on ir) — AOCI/ineffectiveness context that rides with
a live hedge programme and separates broadly across
classes rather than speaking for one. The precision side
of the family is its alias leaves: `gt2_alias_ir_the_swaps`
× ir precision **.791** (339), `gt2_alias_ir_the_agreements`
× ir **.710** (490), `gt2_alias_cr_the_swaps` × cr **.615**
(96), with the futures alias rows carried in the pair
agreement (4,206 hits under `gt2_alias_cp_the_contracts`,
exact). Consumed as cascade features: the bound leaves
are recall strata (candidate generation, §7 stacking
components), the alias leaves are confirm strata; neither
prices alone. `gt2_b_change_in_fair_value_of_derivative`
is the family's negative leaf (separation −.02 to −.008
on cp/fx/ir) — generic fair-value prose, a non-use
specimen source rather than a feature.
