# Extraction bake-off — pass 2: the gold legs, priced

Lane 03, 2026-11-29. Plan: `mining/extraction-bakeoff-plan.md`.
Script: `mining/bakeoff_pass2.py`. Run of record:
`derivative-mining-bakeoff2-20261129-20261129T132357Z` on hp-envy,
complete, exit 0, 135 s compute. Data: `mining/bakeoff-pass2.json`.
Bases identical to pass 1 (A-fx 69 units / 28 ACTIVE held; A-cp 70 /
41; B bases = the class's held pre-2001 register rows, target
INACTIVE: ir 68/40, fx 69/41, cp 70/27, cr 69/64, eq 69/58 — the two
no-body ACTIVE filings of pass 1 are the A-cell shortfalls).
Candidates derive on a stratified derivation half and price on the
held-out half; survival = pricing-half precision ≥ .80 with ≥ 3
firings. Post-2001 bases remain body-blocked (as pass 1).

## Findings first

1. **The exchange family is FX's measured vocabulary.** On A-fx,
   complement NB and chi-square independently surface and price the
   same forms: `exchange rate` (1.0, 8 firings), `exchange rates`
   (.929, 14), `currency exchange` (.90, 10), `foreign currency
   exchange` (1.0, 6), `exchange contracts` (1.0, 6), `forward
   foreign` (1.0, 5) — and pass 1's `forward contracts` prices .909
   on A-cp and .93-recall territory on A-fx via the combination leg
   (below). Lane 05 takes the exchange family as priced candidates.
2. **CP's priced forms are price-risk prose**: `commodity price`
   (.875, 8), `price risk` (1.0, 8), `futures contracts` (.833, 18),
   `forward contracts` (.909, 11), `market prices` (.80, 20) survive
   across CNB/chi2/MI on A-cp. `recognized in income` (.929) and
   `estimated fair` (.917) also survive chi2 — accounting-context
   forms, named as such, not usage evidence.
3. **`forward contracts` is confirmed under the shared harness** —
   pass 1's re-derived candidate prices .909 precision (11 firings)
   on the A-cp pricing half and fires on INACTIVE cp units at .077:
   the strongest single confirmation in the bake-off. `fair values`
   survives exactly at the cut (.80, 15). `rate swaps` does not
   (.733 — it fires too broadly pre-133). Pass 1's `exchange rates`
   fails on its emission basis (B-eq, .688 toward INACTIVE) and
   survives instead as an A-fx ACTIVE form (.929) — the phrase
   belongs to FX, as emitted context suggested.
4. **Combinations beat singles on A-fx; they are class-shaped.**
   Association rules survive 15/15 on A-fx — every surviving rule
   contains `fx.near_currency_forward` (∧ `gen.outstanding` .929/14,
   ∧ `gen.designated` .917/12, ∧ `ir.interest_rate` .929/14) — and
   the tree's single A-fx path is that leaf alone (.929, 14). On
   A-cp the same instrument survives 0/15: CP's signal is unigram
   price prose (finding 2), not leaf conjunctions. B-cr rules pair
   `cp.commodity_futures` with ir/cr leaves at 1.0 on 3–5 firings —
   cross-class co-firing, context-grade at that support.
5. **Absence prices as tree paths on the B bases**: ¬`gen.notional`
   → INACTIVE .85 (20) on B-ir; ¬`fx.near_currency_forward` ∧
   ¬`eq.near_equity_contract` → .944 (18) on B-fx; ¬`fx.fx_contracts`
   → 1.0 (29) on B-cr; ¬`eq.near_equity_forward` → .931 (29) on
   B-eq. Non-firing is a priced separation signal per class — the
   absence side of the cascade gets these as candidates, in the
   detectors-spot form (a path is a spotter, not a chain).
6. **Context phrases price like context.** Of pass 1's 22 context
   candidates, six survive the cut on their emission basis as
   INACTIVE-side forms — `preferred stock` (.895, 19), `employee
   stock ownership` (1.0, 6), `income per common` (1.0, 7),
   `regulatory assets` (1.0, 6), `benefit obligation` (.846, 13),
   `reference to exhibit` (.80, 5) — usable as separation support
   for absence reads. The PSLRA set prices .625 on B-fx's pricing
   half: the pass-1 cluster signal does **not** hold at the cut
   held-out; lane 09 takes it as unpriced context only.
7. **PMI emitted zero — an instrument result, named.** The leg
   considered ~134k pairs per basis; its emission gate (peak PMI
   ≥ 1.0 with ≥ 5 co-occurring derivation units) passed none on any
   basis. Pass 2 recorded no near-miss statistics, so the zero
   cannot be decomposed from this run's output alone — an
   instrument gap. The pipeline form cures it: PMI emission is
   unconditional (top pairs priced, gate kept as a flag, near-miss
   maxima recorded), and NEAR widths are measured by the window
   sweep, which prices pairs at every width independently of the
   PMI gate.
8. **L1 caveat**: the run's logistic leg used sklearn's deprecated
   `penalty="l1"` form, which warned of inconsistency with the
   default `l1_ratio=0.0`; its numbers stand as-run (0 survivors on
   the A bases, 10/10 on B-cr/B-eq — the B-side survivors are
   generic financial-statement prose, consistent with either
   penalty). The pipeline carries the cured form (`l1_ratio=1.0`,
   saga). CNB is the ranking leg that earns its wall time on the
   A bases (8/10 surviving on both); chi-square matches it on A-fx
   (10/10) at baseline cost.

## The bake-off table (all instruments to date)

Emitted / surviving under the shared price; wall = leg wall seconds
on the run of record; cost = wall per surviving candidate.

| instrument | emitted | surviving | wall | cost/survivor |
|---|---|---|---|---|
| KMeans (pass 1) | 26 (25 + 1 confirmation) | 8 (2 evidence-grade at/above the cut incl. the confirmation, 6 context) | 17 s | 2.1 s |
| complement NB | 70 | 43 | (leg 94.3 s) | — |
| chi-square | 70 | 16 | (leg) | — |
| mutual information | 70 | 14 | (leg) | — |
| L1 logistic (as-run, see §8) | 70 | 20 | (leg) | — |
| ranking leg total | 280 | 93 | 94.3 s | 1.0 s |
| association rules | 94 | 39 | (leg 18.9 s) | — |
| decision tree paths | 8 | 5 | (leg) | — |
| combination leg total | 102 | 44 | 18.9 s | 0.4 s |
| PMI collocations | 0 | 0 | 14.1 s | — (gate zero, §7) |

Survival is per basis at the stated cut; raw prices for every
candidate are in the JSON for re-cutting at the §4 bar. KMeans'
survivors are counted from the pass-1 price table below.

## Pass-1 candidates under the shared price (selected)

| candidate | basis | precision | firings | reading |
|---|---|---|---|---|
| forward contracts | A-cp | .909 | 11 | survives — confirmation holds |
| fair values | A-cp | .80 | 15 | survives at the cut (boundary) |
| rate swaps | A-cp | .733 | 15 | does not survive |
| exchange rates | B-eq | .688 | 16 | fails as EQ-side; survives as A-fx form via ranking (.929) |
| preferred stock | B-cr | .895 | 19 | context survivor |
| employee stock ownership | B-cr | 1.0 | 6 | context survivor |
| income per common | B-cr | 1.0 | 7 | context survivor |
| regulatory assets | B-cr | 1.0 | 6 | context survivor |
| benefit obligation | B-eq | .846 | 13 | context survivor |
| reference to exhibit | A-fx | .80 | 5 | context survivor (boundary) |
| PSLRA set (4 phrases) | B-fx | .625 | 8 | does not hold held-out |
| stock option | B-fx | .562 | 32 | context mass, not a separator at the cut |

Full per-candidate prices (both same-class bases where applicable)
are in the JSON's `pass1_candidate_prices`.

## What the class lanes take

- **Lane 05 (FX)**: the exchange family (finding 1) + the
  `fx.near_currency_forward` combination forms (finding 4).
- **Lane 06 (CP)**: the price-risk unigrams (finding 2);
  `forward contracts` shared with FX/IR as priced.
- **Lane 04 (IR)**: no A-ir basis exists (sub-floor cell) — IR's
  extraction waits on the cell; B-ir contributes the ¬notional
  absence path and CNB's equity-comp context.
- **Lane 07 (CR)**: B-cr context mass + the commodity-futures
  co-firing rules at context grade; no CR evidence form survives.
- **Lane 11 (EQ)**: `eq.option_pricing_model ∧ gen.hedging` (1.0,
  10, B-eq assoc) as a combination candidate; the ¬equity_forward
  absence path.
- **Lane 09 (stoppers)**: the context survivors of finding 6 as
  priced separation support; the PSLRA set downgraded to unpriced.

## Pipeline readiness (owner direction, 2026-11-29)

The full pipeline is built as `mining/extraction_pipeline.py` —
census activation read at run start, all instruments above behind
the common candidate form, the window sweep pricing NEAR widths
per class (PMI pairs + the measured anchor pairs at widths
5/10/20/40/80, curve attached, priced argmax emitted), and the
firing-matrix legs (NMF / HDBSCAN / leaf-graph neighbours / PU draw
order / isolation-forest tail) over the hit shards where they sit
(shard schema probed 2026-11-29: hit metadata only, no spans — the
legs run on the document × leaf matrix). The two instrument cures
from this pass (unconditional PMI emission with near-miss maxima;
`l1_ratio` L1 form) are in the pipeline's legs. Its smoke test —
one whole run on today's bases emitting candidates that price —
is the next fire; the result lands in this report's addendum and
the lane file, and lane 13 carries the readiness state.
