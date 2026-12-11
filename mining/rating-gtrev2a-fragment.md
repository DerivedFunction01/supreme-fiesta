# Rated-feature register fragment — family: gtrev2a (lane 03, ML strand)

For lane 14 successor (cascade strata design) and the
coordinator. Ratings are a selection stratum for cascade
design; they never label. Gold entry stays blind-read.

**Basis.** Feature = leaf fires for a register cell iff a
hit row's adsh equals the cell's accession, dashes
normalized away on both sides (the cured join). Register:
`knowns.csv` at fire time, 34,610 decided cells. Hit sets:
lane 02 runs `derivative-efts-hits-gtrev2a1-20261204T064217Z`
(45,875 hits, sha256 2167858e…) and
`derivative-efts-hits-gtrev2a2-20261204T062056Z` (5,200
hits, sha256 94411c44…), both complete + collected, pair
total 51,075 agreeing exactly with the family's counts
grand total; 93 passing leaves rated (the screen's 34
zero leaves carry no hits and do not enter). Instrument
`mining/feature_rating.py`; machine output deposited as
`mining/rating-gtrev2a.json` (sha256 67dda9a4…). Run of
record `derivative-mining-rating-gtrev2a-20261204T083231Z`
on azure, ran-green.

**Rating form.** Per leaf × class: global, era-level
(pre2001 / fas133 / fas161 / offsetting / asu), shrunk
mixtures w·era + (1−w)·global, w = n_e/(n_e + k),
k ∈ {25, 100, 400}. Separation = recall on ACTIVE_YE −
hit rate on INACTIVE. Support floor 5.

## Character of the family

These are precision instruments, not recall instruments.
The family's verbatim entry-verb leaves fire on few
register accessions each (the 51,075 EFTS hits land on a
register of ~6,900 accessions), so own-class recall is
small (.01–.07) and separation is bounded by it — while
own-class precision is high where support exists:
`gt2_ir_uses_interest_rate_swaps` × ir precision **.884**
(138 register accessions), `gt2_ir_use_interest_rate_swaps`
× ir **.811**, `gt2_fx_uses_foreign_currency_swaps` × fx
**.950** (20), `gt2_cr_uses_credit_default_swaps` × cr
**.917** (12), `gt2_cr_use_credit_default_swaps` × cr
**1.000** (6). Consumed as cascade features, these leaves
confirm; they do not find. The family's cross-class
readings exceed its own-class readings in places
(`gt2_ir_uses_interest_rate_swaps` × cr separation .124
against × ir .069) — the co-occurrence of an IR programme
with CR activity on the same accessions, not evidence the
leaf speaks for cr; lane 14 should not route the
cross-class figure into cr strata.

The cp leaves are the family's thin class on the
register: no cp leaf reaches the top own-class rows, and
the family's cp separation prices at the winner table's
cp line (era .0056) — near zero. The rev2 cp generation
(priced populations in the thousands at EFTS) converts to
register precision/recall too weakly to carry a stratum
on this evidence.

## Weighting test — winner per class

| class | global | era | shrunk25 | shrunk100 | shrunk400 | winner |
|---|---|---|---|---|---|---|
| ir | .0089 | .0183 | .0029 | .0029 | .0029 | era |
| fx | .0085 | .0191 | .0027 | .0027 | .0026 | era |
| cp | .0025 | .0056 | .0014 | .0013 | .0013 | era |
| cr | .0178 | .0193 | .0048 | .0048 | .0049 | era |
| eq | .0057 | .0104 | .0013 | .0014 | .0014 | era |

Era-level wins **all five classes** — the first family
where era sweeps, and the margins over global are
proportionally large (roughly 2×) though absolutely
small, because this family's leaves are era-sensitive in
form (verbatim phrases whose register behaviour turns on
the era's disclosure dialect). No shrunk mixture wins
anywhere, continuing the programme-wide pattern; here
the shrunk scores fall well below both parents, which is
the mixture form scoring only where era strata reach the
floor — recorded as the instrument's stated behaviour,
not smoothed.

## Inversions

31 era inversions are recorded in the machine output;
the largest are cross-class readings of the two big IR
leaves inverting in single eras (gt2_ir_use_
interest_rate_swaps × cr in fas161: +.0713 → −.0185;
gt2_ir_uses_interest_rate_swaps × eq in offsetting:
+.0363 → −.0069) — the same late-era cross-class caution
the chain and beacon-b fragments carry.

## Clusters

Two multi-leaf clusters at Jaccard ≥ 0.5 over decided
accessions: {gt2_cp_purchase_commodity_futures,
gt2_cp_purchase_commodity_futures_contracts} at Jaccard
**1.0** (identical register firing sets, 3 accessions —
the bare and contracts-suffixed forms are one feature on
this register, and a stratum should carry one of them,
not both), and {gt2_ir_hold_interest_rate_caps,
gt2_ir_uses_interest_rate_swap_contracts} at 0.5
(2 accessions — below any reliance weight, recorded for
completeness).

## Guard-feature test

No leaf in this family is a NOT-leg construction; the
test does not apply. (Its positive case remains
entryverb-b's `ev_fence_force`.)
