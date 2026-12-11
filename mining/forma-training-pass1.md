# Form-(a) training — pass 1: the chartered set trained on the filled register

**The named deferral is closed.** CSV-RUN-PLAN §5's priced tier
and the bake-off cost account carried form (a) as "benchmark
grid measured, training itself not run on this lane and named
as unrun". The training act now stands run: the chartered
classical set (L1 logistic, L2 logistic, complement NB,
depth-≤4 tree, 300-tree forest) fitted on the FULL basis of
every standing basis, in the benchmark's three feature spaces
(leaf / tfidf / plus), over both fixture stores — 210 fits,
no split. Run of record: `derivative-mining-formatrain-20261202T010542Z`
on local-main (msi-hx18), exit 0, instrument wall 267.2 s
(pre-2001 95.7 s, post-2001 171.5 s; job wall 272 s). A first
fire (`…T005826Z`) failed at 21 s on an instrument defect at
this seat — a single basis's ranking passed where the plus
space's assembly expects the per-basis ranking dict — cured
in the instrument and re-fired; both run ids stand on the
record. Instrument: `mining/forma_train.py`; output:
`mining/forma-training.json` (sha256 0a940d09…). Assembly is
the benchmark's own (load_units + make_bases over each store,
the pipeline's extended space as constructed); the one
deliberate difference is the fit population — every unit
trains, tfidf vocabulary and idf fit on the full basis —
because a training run has no held-out half. Inputs verified
in-job by hash: pre-2001 store f2ce82b5…, post-2001 store
9709ae24…, knowns the current register snapshot (4ae7551a…).

## Cost (the bake-off column's form)

| pass | prep | extraction wall | compute home | marginal / decision |
|---|---|---|---|---|
| **form (a) — training pass 1** (train the chartered set on the filled register; this report) | register staging (the filled register is the sunk basis) | 267.2 s for all 210 fits over 1,795 basis units, assembly included; per fit ≤0.81 s, forest fits 0.22–0.28 s on this host | MSI local-main (owned, unmetered) | $0 money; per decision ≤2.4×10⁻⁴ s (logits / NB / tree), ≤6.2×10⁻⁴ s (forest), measured as full-basis prediction |

Priced against form (b)'s landed numbers: training the whole
route once costs less wall than a single direction-pairing
pass (354 s) and about twice pass 2's gold legs (135 s) —
and what it buys is the per-decision line: ~10⁻⁴ s against
form (b)'s 0.04–0.74 s of owned compute per unit evaluation,
three to four orders cheaper per decision after a one-time
267 s. Against the decision-model route's $0.000046/decision
forever, a trained local model's marginal money cost is ~0,
as the benchmark's cost section already priced. Form (a)'s
economics were never its constraint; this pass removes the
"unrun" from the record, it does not change the constraint.

Trained-artifact mass: 36.9 MB of pickled models across the
210 fits (13.7 MB pre-2001, 23.2 MB post-2001), per-artifact
sizes and sha256 in the output JSON. The artifacts stay in
the run directory: no output enters the cascade, the
register, or the stage — this is a training and cost record,
not an adoption.

## Readings (resubstitution — sanity only, not prices)

In-sample readings measure fit capacity, never performance;
the held-out prices of record remain the benchmark's
(`mining/forma-benchmark-pass1.md`). Two sanity lines are
worth carrying:

1. **The forest memorizes, as expected.** Resubstitution
   precision/recall sit at 1.000/1.000 on nearly every
   (basis × space) — a 300-tree forest over its own training
   rows. This confirms the training act took; it prices
   nothing.
2. **CP stays weakest even in-sample for the linear family.**
   Post-2001 A-cp under plus-space complement NB reads
   P .679 / R .704 *on its own training rows* — the class
   whose held vocabulary does not carry its verdict (the
   benchmark's finding 2, direction-pairing's and the guards
   leg's CP result) does not separate even when the model
   sees the answers. The bottleneck the benchmark named —
   held signal per class × era — survives training exactly
   where it stood. EXITED likewise remains a within-year
   fact no body-space fit decides; nothing in this pass
   re-opens either conclusion.

Per-(era × basis × space × model) rows — target precision /
recall, accuracy, fit wall, per-decision time, artifact size
and hash — stand in `mining/forma-training.json`.
