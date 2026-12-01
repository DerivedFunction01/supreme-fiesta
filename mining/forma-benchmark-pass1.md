# Form-(a) benchmark — pass 1: supervised classifiers over the gold bases

**Basis caveat, first.** Every number below is pre-2001: the
bases are the seven standing bases over held bodies (A-fx /
A-cp ACTIVE cells; the five B INACTIVE bases), and every
post-2001 cell has held actives 0 today, so the benchmark's era
scope is the pre-2001 store until the body route opens.
Pricing-half target support is 15 (A-fx) and 22 (A-cp) on the
ACTIVE side; the A cells stand at the §4 floor's neighbourhood
and B-cr's pricing half splits 36 INACTIVE / 3 ACTIVE — those
rows are specimen readings, named as such where they appear.
This is a benchmark, not an adoption: no output enters the
cascade, the register, or the stage.

Run of record: `derivative-mining-forma-20261130T012155Z` on
hp-envy, exit 0, wall 198.1 s for the whole grid (105 fits)
including assembly. Instrument: `mining/forma_benchmark.py`;
data: `mining/forma-benchmark.json` (sha256 b9352873…). Splits:
the harness's stratified split, seed as every other price on
this lane. Feature spaces: **leaf** (document × leaf firing
matrix), **tfidf** (n-gram TF-IDF, vocabulary and idf fit on
the derivation half only), **plus** (the combination-plus
extended space as the pipeline constructs it — its ranking
component derives over the full basis in the pipeline's form,
named here so the space's one non-held-out component is on the
record). Models: the chartered classical set — L1 logistic,
L2 logistic, complement NB, depth-≤4 tree, 300-tree forest.
Reported: target-state precision / recall on the pricing half.

## Findings

1. **FX's ACTIVE signal is lexical, and it is strong.** On
   A-fx, tfidf separates almost completely: complement NB
   P 1.0 / R .933, forest P 1.0 / R .867, tree .929/.867 —
   zero INACTIVE pricing rows read ACTIVE under NB and the
   forest. The logits hold precision 1.0 but recall only .467
   (a conservative-fit artifact at C=1.0: they read 7 of 15
   actives). Combination-plus CNB reaches .882/1.0; the leaf
   space's best is logit_l2 .875/.933. Where gold's signal
   lives for fx is the word space the bake-off's legs already
   priced (pass 2's exchange family), and a model reads it at
   least as well as the candidate forms do.

2. **CP does not separate — the third instrument to fail on
   the same class.** On A-cp no space × model pair holds both
   sides: the structured spaces cap recall at .727–.773
   (tree_d4 leaf/plus .85/.773; plus logit_l2 .889/.727) —
   a quarter of CP actives carry none of the priced signal —
   and tfidf inverts, reaching recall .91–1.0 only by reading
   9–11 of 16 INACTIVE pricing rows as ACTIVE (precision
   .64–.68). B-cp is likewise the weakest B basis (leaf/plus
   .78/.875; tfidf CNB .5/.375; tfidf logits P 1.0 at R .25).
   This is direction-pairing's and the guards leg's CP result
   on a third instrument family: the class's held vocabulary
   does not carry its verdict, in either direction.

3. **The INACTIVE side's signal is structural, not lexical.**
   On the B bases the leaf and plus spaces separate at
   .78–1.0 precision with recall .81–1.0, and tfidf degrades
   or collapses exactly there (B-ir tfidf logits P .657;
   B-fx tfidf logits .719; B-cp as above). B-eq separates
   cleanly in the structured spaces (.94–.97 P, R .94–1.0).
   B-cr reads near-perfect under several models (P/R 1.0/1.0
   on leaf CNB, both logits on plus) — on a 36/3 pricing
   split that is a specimen reading, and its content is the
   absence structure lane 11 priced: cr's basis is absence
   itself, and a classifier over absence features reproduces
   it. Absence prices as structure (which leaves fire, which
   don't), not as words.

4. **EXITED is invisible to the binary form, as priced in
   advance.** EXITED support in the pricing halves is 1–2
   rows wherever it appears (A-cp 1, B-cp 2, B-ir 1), so no
   precision exists to report; the by-true-state rows show
   the mechanism — A-cp's EXITED row reads ACTIVE under every
   model, B-ir's reads INACTIVE under every model, B-cp's two
   split. EXITED is a within-year fact (entered and settled
   inside the year), not a vocabulary; no feature space over
   the body separates it at this support, and the tier that
   decides it stays the boolean tree's termination branch,
   not a classifier.

5. **The spaces rank: plus ≈ leaf > tfidf overall, with the
   fx exception of finding 1.** Combination-plus adds a
   little precision over the bare leaf matrix on the A bases
   (A-cp .889 vs .85 best; A-fx CNB recall 1.0) and nothing
   material on the B bases, where the leaf matrix already
   carries the signal. The pooled line (pooled-descriptive,
   all bases' pricing halves aggregated) reads: plus/forest
   P .907 / R .929; leaf/forest .891/.929; tfidf/forest
   .844/.935; the logits sit .89–.90 P on leaf/plus and
   .78 on tfidf. Per-basis rows are the prices; the pooled
   line is corpus context.

## Cost (form (a)'s first measured entries)

Whole grid: 198.1 s wall on hp-envy for 105 fits over 534
basis units, assembly included. Per fit: forest 0.70–0.87 s;
every other model ≤ 0.07 s. Per decision on the pricing half:
1–2 × 10⁻⁵ s (logits, NB, tree) and ~2.5 × 10⁻³ s (forest).
Against the decision-model route's $0.000046 per decision
forever, a trained local model's marginal money cost is ~0
and its per-decision compute is microseconds-to-milliseconds
on owned hardware — form (a)'s economics are not its
constraint. Its constraint is findings 2 and 4: the classes
and states where the cascade is weakest (CP, EXITED) are
exactly where the model is weakest, because both read the
same held signal.

## What this prices for the programme

The owner's question — how much can a model over the gold set
predict it — answers: most of it, where the gold's own signal
is lexical or structural (fx ACTIVE; the INACTIVE side
generally), and no better than the boolean instruments where
the signal is not in the held vocabulary (CP) or not a
vocabulary fact at all (EXITED). The model is a measurement
of where gold's signal lives, and it lands where the bake-off
already stood: the extraction route (form b) and the model
route (form a) share one bottleneck, the held signal per
class × era — which is a body-coverage and vocabulary fact,
not an instrument choice.

## Addendum — post-2001 leg (the fixture's second consumer)

The post-2001 fixture (450 bodies, sha 9709ae24…) prices
non-empty on every base it supports: A-cp, A-fx, B-ir, B-fx,
B-cp, B-cr, B-eq (180–181 units per base, derivation/pricing
halves 89–91). Pooled over pricing halves (descriptive):
leaf-space complement NB P .909 / R .896, forest P .918 /
R .948, target support 403 — the post-2001 gold's signal is
substantially more recoverable than the pre-2001 panel's,
the era gap the census leg already priced from the coverage
side. Per-base leaf readings: A-fx cnb P .786 / R .917;
B-ir P .936 / R .759; A-cp P .625 / R .714 (CP still the
weakest signal, both eras). Full output:
`mining/forma-post2001.json`. Provenance note: the settled
run's output file was trimmed from its venue run dir before
collection; the output of record is the identical re-run
(same instrument, same fixture hash, in-job gitback,
2026-11-30).
