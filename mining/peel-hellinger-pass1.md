# Second math proposal, item 2 — split-scoring and peel-gate formalizations, pass 1

Findings first. **The Beta-Binomial peel gate, at every ε the proposal's
form suggests, is far stricter than the standing support-floor gate and
never more permissive**: over the 537 candidates priced in the settled
pipeline smoke output, the standing gate (precision ≥ .80, ≥3 firings)
accepts 232; the peel gate accepts 0 of them at ε=.05, 2 at ε=.10, and
22 at ε=.20 — and accepts nothing the standing gate rejects at any ε
(peel-only = 0 throughout). The two forms are bridged by a priced
calibration: the median standing survivor carries an implied ε* of
.319 (the ε at which it would just peel), so the standing .80/3 gate
behaves like a credible-bound peel at ε ≈ .32 at this corpus's firing
counts. **The Hellinger split criterion** is priced in §2 below.

## §1 — Peel gates (item 2b)

Instrument: `mining/peel_gates.py`, run locally over the settled smoke
output (`mining/pipeline-smoke-before.json`, the string-path output of
record; hits reconstructed from rounded precision × firings, exact at
these firing counts). Posterior Beta(hits+1, misses+1) on p = the
ACTIVE share among a candidate's firings, uniform prior; peel ACTIVE
when LCB95(p) ≥ 1−ε, peel INACTIVE when UCB95(p) ≤ ε, applied in each
candidate's own priced direction.

Per basis (candidates / standing survivors / peel survivors at
ε=.05 / .10 / .20): A-fx 83 / 56 / 0 / 0 / 1; A-cp 77 / 21 / 0 / 0 / 0;
B-ir 73 / 20 / 0 / 0 / 0; B-fx 83 / 22 / 0 / 0 / 0; B-cp 67 / 0 / 0 / 0 / 0;
B-cr 77 / 58 / 0 / 2 / 19; B-eq 77 / 55 / 0 / 0 / 2.

Mechanism: at firing counts in the single digits to low tens, a 95%
credible bound is wide — even a perfect 12/12 candidate carries
LCB95 ≈ .794, just under the ε=.20 threshold of .80. The peel form is
a confidence gate where the standing form is a point-estimate gate;
at ε ≤ .10 it is nearly unsatisfiable on this corpus, and the
survivors it does admit at ε=.20 are the large-n near-perfect
candidates, concentrated on B-cr. Implied ε* over the 232 standing
survivors: min .089, p25 .280, median .319, p75 .417, max .582;
105 of 232 would peel at ε=.30, 173 at ε=.40. Data:
`mining/peel-gates.json`. Adoption of either gate form for the §9
evaluator's constants is the register's act; the priced statement is
that swapping forms at ε ≤ .20 silently raises the bar by roughly
12 points of implied ε at the median survivor.

Era scope (owner note via the coordinator, 2026-11-29): every price
in this report is a single-era price — the seven bases are the
pre-2001 panel, so both items were fit and priced inside one era
(pre-2001), per class, never pooled across eras. The totals row in
§1 pools across classes within that one era and is descriptive
only; the priced form is the per-basis rows. Per-era adoption
stands as the note states: post-2001 eras earn their own prices
when their bases exist (the era leg measured post-2001 hit-matrix
coverage at ~30%, so those re-prices ride the B-basis completion
route, not this report).

## §2 — Hellinger split criterion (item 2a)

Instrument: `mining/hellinger_trees.py`; run
`derivative-mining-hellinger-20261130T034135Z` on hp-envy, exit 0,
wall 49 s (two earlier fires failed on venue state, not on the
instrument: the MSI resident store had been trimmed, and a service
restart interrupted the first hp fire's staging). Data:
`mining/hellinger-trees.json`. Three lines per basis under identical
constants (depth ≤4, min leaf 3, path purity ≥.80, priced at the
standing cut): sklearn's gini tree (the incumbent), a custom greedy
builder with gini gain, and the same builder with cost-normalized
Hellinger gain — H(pL, pR) · √(nL·nR)/n, the balance factor being
the cost normalization (a split isolating a tiny leaf is discounted
by its imbalance). The custom-vs-sklearn gini pair isolates builder
mechanics from the criterion.

Survivors (emitted) per basis — sklearn / custom-gini /
custom-hellinger: A-fx 1 (1) / 1 (1) / 1 (1); A-cp 1 (2) / 1 (2) /
1 (2); B-ir 1 (1) / 1 (1) / 1 (1); B-fx 1 (1) / 1 (1) / 1 (1);
B-cp 0 (2) / 0 (2) / 0 (1); B-cr 1 (1) / 1 (1) / 1 (1);
B-eq 1 (2) / 1 (2) / 1 (2). **Survivor counts are identical across
all three lines on every basis.** The tree form's accepted-path
population is 1–2 per basis at these constants, so the criterion
prices at specimen scale throughout.

The disagreement sets are single paths, named: on B-cr the builder
(not the criterion) changes the survivor — sklearn's first split
yields `gen.near_reclass_aoci = false` (38 firings, P .947) where
the custom builder's yields `eq.equity_swaps = false` (36 firings,
P 1.0); both are single-condition absence paths of equal character.
On B-eq the criterion changes the survivor — gini's path
(`fx.near_currency_contract = false ∧ eq.near_equity_contract =
false`; 28 firings, P .964, recall share .818) against Hellinger's
(`cp.commodity_swaps = false ∧ gen.derivative = true`; 27 firings,
P .926, recall share .758): Hellinger's pick is the weaker of the
two on both price axes. On B-cp, Hellinger emits one path to
gini's two and its best prices .333 against gini's .700 — again
weaker, and nothing survives on that basis under any line.

Verdict: at this corpus's tree scale the split criterion is a wash
with a slight negative tilt — it never changes a survivor count or
a basis's character, and where it changes which path survives, the
Hellinger path prices at or below the gini path. Cost-normalized
Hellinger gain is not adopted as the tree form's split criterion
at this seat; if the §9 evaluator's tree population grows by an
order of magnitude the criterion question is worth one re-price,
and the instrument stands ready. Adoption either way is the
register's act.
