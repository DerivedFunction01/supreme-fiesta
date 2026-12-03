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

## Cost account (owner cost frame, 2026-11-29, as refined)

ML is the lower-cost route because its sunk cost is already
paid: the gold that filled the decision stage exists, and ML
rides on it. Two ML forms, costed separately: (a) train a
model on the filled decisions — the keep side, a model is
needed at decision time; (b) extract the features such that
the model is not needed at decision time — the compile side,
local-compute heavy. Every pass on this lane's record is
form (b). The route's distinguishing cost line: ML is
basically EFTS but requires fetching every filing — EFTS
searches SEC-side and returns only hits, while ML's
extraction needs the whole corpus fetched once, after which
decisions compute locally at ~zero marginal money cost.

| line | form (a) train on filled decisions | form (b) extract features (this lane) |
|---|---|---|
| sunk-cost basis | the filled register (1,610 rows at last staging) — already paid at the decision stage | same — already paid |
| fetch cost | whole corpus, once: the held store is 487 bodies / 50,327,552 B (~103 KB per body); at scale the fetch grows linearly in bodies and is priced in lane 02's harvest record | same fetch, shared — one corpus serves both forms |
| extraction / training | training wall on the filled decisions; not run on this lane | per pass below |
| marginal / decision | a model call or local model evaluation per decision, forever | $0 metered; owned-compute time per evaluation (below) |

| pass (all form b) | extraction wall | compute home | marginal / decision |
|---|---|---|---|
| pass 1 (KMeans) | 17 s | hp-envy (owned, unmetered) | ~0.04 s of owned compute per unit evaluation |
| pass 2 (gold legs) | 135 s run wall | hp-envy (owned, unmetered) | ~0.28 s per unit evaluation |
| direction-pairing pass 1 | 354 s | MSI local-main (owned, unmetered) | ~0.74 s per unit evaluation |

Read against the decision-model route's $0.000046/decision
forever: form (b)'s marginal money cost is $0 after the
one-time fetch, but each decision costs owned-compute time
two to four orders of magnitude slower than a model call,
and its prep rides entirely on the sunk gold — no register,
no extraction. A form that wins on P/R but loses on total
cost says so in its row: PMI in pass 2 (14.1 s, zero emitted
— pure cost, no yield) and the ranking leg against the
combination leg (1.0 s vs 0.4 s per survivor at comparable
survival) are the standing examples. Later passes carry this
account in their own reports.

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

## Addendum — pipeline smoke test, run of record (2026-11-29)

One whole run of `mining/extraction_pipeline.py` on the optimized
path: run `derivative-mining-pipeline-smoke-20261129T171442Z` on
hp-envy, exit 0, output `pipeline-smoke.json` (786,817 B, resident
in the venue run dir). The run history stands behind it: the
baseline fire (13:32Z) was killed at 62 minutes with the HDBSCAN
leg capped in cure; the readiness re-fire (14:35Z) died at its
3600 s timeout in the PMI leg; the first optimized re-drive
(17:10Z) died in 11 s on a missing `os` import in `main()` — the
proof harness drives the legs, never `main` — cured in one line;
this run is the re-drive after that cure. Total wall across legs
~594 s of gold legs + 71.9 s of hit legs; peak RSS 3,394 MB.

**Reconciliation line** (opens the output, as designed): checked
against lane 02's acct-cik module-list inventory, first edition
2026-11-29; gaps named — the Bank, the Fund (specimen-carried),
our (partial, DET_OPT; owner lane 13), and the EQ seed growth
queue (8 acct-cik forms; owner lane 11 / lane 03).

**Activation census**: only the pre-2001 A-fx and A-cp cells
price on held bodies. Every post-2001 cell shows register
actives with held actives 0 — the census names the body-route
gap rather than pricing around it.

**Combination-plus headline** (surviving assoc rules of 15
emitted, per basis): A-fx 15, A-cp 0 (2 tree paths), B-ir 15,
B-fx 15, B-cp 0 (2 tree paths), B-cr 15, B-eq 15. The CP bases
are the null result: on the held pre-2001 CP population the
extended space (phrases + subject forms + absences + frames +
longitudinal features) produces no surviving rule — CP's priced
forms remain the pass-2 price-risk prose, and the combination
space adds nothing there yet. The longitudinal EXITED readout
priced its fixed conjunction set and nothing survived (the held
EXITED population is 2 A-cp rows; specimen form, as designed).

**PMI at full scale: 51.5 s** for all seven bases — the leg the
re-fire died in, now an ordinary line in the wall table
(kmeans 1.1, ranking 79.0, combinations 17.5, window sweep 0.3,
pass-1 pricing 0.5, subject forms 2.9, non-use 3.4,
combination-plus 365.6).

**Window sweep** (widths 5/10/20/40/80, priced argmax per pair):
on the ACTIVE bases the anchor pairs price and tight windows
win — swap × notional on A-fx: 1.0 at w5 (4 firings), .778 at
w20, argmax w10; forward × notional argmax w40 at 1.0 from w20;
swap × designated stays near-absent pre-2001 (no firings at
w5/w20 on A-fx; .75 on 4 firings at w80), reproducing pass 1's
designated-anchor collapse as a measured curve. On the B
(INACTIVE) bases the same pairs price at or near 0 — the sweep
separates by basis, which is the class signal it was built to
carry. Most non-anchor pairs are width-invariant (both words
live in the same sentence), so NEAR width is a lever mainly on
the anchor pairs.

**Subject forms**: presence prices are sub-cut on A-fx (the
Fund 1.0 on 3 firings is the only at-cut line, at the firing
floor); filer-voice restriction holds precision and costs
recall — `currency exchange` .90 unrestricted → 1.0 restricted
(firings 10 → 5), `exchange contracts` 1.0 → 1.0 (6 → 1). The
dimension behaves as designed: context that sharpens, never a
spotter.

**Non-use leg**: `absence_fx` — zero fired leaves over the full
body — **survives toward INACTIVE at 1.0 precision on 13
pricing-half firings (recall .619)**, the leg's headline.
`absence_ir` is excluded by the support floor (every B-ir unit
fires at least one leaf; 0 INACTIVE support). The 20 frame
n-grams mostly fail, as lane 11 warned: on B-ir the best
(`does not use derivative`, 1.0 on 2 firings) is under the
firing floor, and the high-support grams price at .13–.64 —
mined exact grams fragment what form families unify.

**Hit legs** (document × leaf matrix over the venue's resident
shards, metadata only): ingest hit the 60,000-doc cap across
25 shard files (~1.5 GB). NMF produced its 12 topics; HDBSCAN
clustered the seeded subsample (largest clusters are the
equity-compensation and credit/equity mixes the gold legs also
surface); the leaf-redundancy diagnostic finds exactly one
Jaccard ≥ 0.8 group — `cr.credit_linked_pl` /
`cr.credit_linked_unhyph`, hyphenation twins, reported not
pruned; the PU leg's draw order is emitted for lane 13
(positives in store 6, ĉ 0.27); the isolation tail holds its
100.

**Tagging corpus**: the stage ran in its named-gap form —
"capture absent from this checkout (lane 02 inventory,
2026-11-29); stage runs whole when a slice is present" — with
the expected schema carried in the output.

Readiness statement: the pipeline runs whole on the optimized
path, every leg emitting under the shared harness, on today's
bases. What it waits on is bodies: post-2001 bases and the
tagging slice, both lane 02's routes.

## Addendum — readiness re-fire on azure (2026-12-03, lane 03 successor 2)

The smoke-test addendum owed on this pass is discharged by
re-fire `derivative-mining-pipeline-azure-20261203T140125Z`
on the Colab session azure-oasis-52
(azure-oasis-52-r1796296669, cpu-highram), caller
derivative-user:lane-03: complete, ran-green, finished
2026-12-03T14:27:07Z. Output deposited as
`mining/pipeline-smoke-azure.json` (629,047 B, sha256
a5d1a294845e20de42bc649e1759a06f30fe1d668a303a572718f8f3dd24f49e;
pulled hash matches the run record).

Results, from the output's own sections: the pipeline ran
whole — census activation read from the current register
(knowns.csv at 2026-12-03T13:30Z; A-basis cells state their
register_active counts with held_active 0 on this fire's
pre-2001-only store, pricing_active false, as the census
form states them), seven bases built (A-fx 76 units, A-cp 77,
B-ir 76, B-fx 76, B-cp 77, B-cr 76, B-eq 76), and every leg
emitted (ranking, kmeans, combinations, window sweep, PMI,
subject forms, nonuse leg). The tagging-corpus stage ran in
its named-gap form — no capture slice rode this fire; the
expected schema is carried in the output — so the
tagging-corpus first slice remains owed on lane 02's capture
route, unchanged. The reconciliation line checked against
lane 02's 2026-11-29 inventory edition and carries its gaps
on its face. Placement note: this fire is the lane's first
on azure under the owner's idle-venue ruling (2026-12-03);
azure stands as the lane's second venue beside local-main.
