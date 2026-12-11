# Boilerplate downgrade ablation — pass 1 (lane 03)

Findings first.

1. **Core-boilerplate removal (rung b) is nearly inert at the
   form-(a) grain.** Under ComplementNB it moves **zero
   decisions on every class in both substrates** (flip rate
   0.000 throughout, P/R identical to rung (a)). Under L1
   logistic regression it moves at most 5 of ~2,200 pricing
   decisions (batch-1 ir), with P/R deltas ≤ .025. The
   PSLRA rung (b-pslra) is **exactly inert everywhere** — zero
   flips under both models on both substrates. Removing lane
   09's priced boilerplate sentences from decided spans does
   not change what the cheap instruments decide: the
   downgrade hypothesis does not price on the sub.
2. **Phrase-series-only (rung c) is the mover, and it trades
   precision for recall.** On batch 1 under logit it flips
   180–521 decisions per class, recall rising sharply
   (ir .595 → .965, fx .508 → .900, cp .272 → .801) while
   precision collapses (ir .783 → .287, fx .772 → .356,
   cp .787 → .480). Under CNB the same direction at smaller
   scale (13–42 flips; fx recall .033 → .242 at precision
   .674). On the pre-2001 gold spans the moves are small
   (≤4 flips) except ir CNB (precision 1.0 → .875, recall
   .286 → .500). The non-series prose in a span carries real
   precision-side signal; a series-only span representation
   is a recall instrument, not an equivalent form.
3. **Bounds of the sub.** cr and eq find no purchase on
   batch 1 under any rung (no positives predicted at (a),
   none at (c)) and the pre-2001 cr/eq span sets are
   one-sided on the derivation half (no split priced). ir
   logit on the pre-2001 spans predicts no positives under
   any rung. Removal incidence (how many sentences rung (b)
   actually removed per span) was not emitted by the
   instruments — the account carries the commissioned
   measures (flips, P/R deltas) only, and the near-inertia
   of rung (b) is stated on those measures, not on a removal
   count.

## Definitions of record

Boilerplate forms are lane 09's priced families as exported
in `pricing/boil-families-export.json` at HEAD 93c97c3
(derived from the modules, not transcribed). Rung (b)'s core
is the export's 8 core forms: boil_std_815, boil_std_cite_other,
boil_std_issuer, boil_std_near (kind token_near: operand_a
`asc|sfa[cs]?|sfas|fasb|asu|eitf|fin`, operand_b
`derivative\w*|hedg\w*`, width 12 tokens, sentence grain),
boil_pol_designation, boil_pol_effectiveness,
boil_pol_ineffectiveness, boil_pol_recognition. A sentence
is removed iff it matches a core form and carries no firing
occurrence; a sentence carrying a firing occurrence is never
removed. PSLRA (cand_pslra) stands as its own rung
(b-pslra), never folded into the core. Representations:
rungs (a)/(b)/(b-pslra) literal text; rung (c) the
normalized token stream (year/amount normalization), firing
series ±2 tokens. Instruments: ComplementNB and L1 logistic
regression over tfidf, CIK-grouped splits, fit on rung (a)
forms, evaluated across rungs against the recorded
decisions (batch 1) or the gold states (pre-2001 spans).
This is the cheap sub only; the confirmatory bounded d1.2
re-decision rung is lane 13's fire on these numbers. No
recorded decision, span of record, or stage contract is
changed by this pass.

## Tables

### Pre-2001 gold spans (data: mining/ablation-sub.json)

| class | n (der/pri) | model | (a) P/R | (b) P/R, flips | (b-pslra) P/R, flips | (c) P/R, flips |
|---|---|---|---|---|---|---|
| cp | 56 (33/23) | cnb | 0.565/1.0 | 0.565/1.0, 0 | 0.565/1.0, 0 | 0.565/1.0, 0 |
| cp | 56 (33/23) | logit | 0.565/1.0 | 0.565/1.0, 0 | 0.565/1.0, 0 | 0.565/1.0, 0 |
| cr | 45 | — | one-sided der | | | |
| eq | 68 | — | one-sided der | | | |
| fx | 51 (32/19) | cnb | 0.474/1.0 | 0.474/1.0, 0 | 0.474/1.0, 0 | 0.5/1.0, 1 |
| fx | 51 (32/19) | logit | 0.474/1.0 | 0.474/1.0, 0 | 0.474/1.0, 0 | 0.474/1.0, 0 |
| ir | 76 (40/36) | cnb | 1.0/0.286 | 1.0/0.286, 0 | 1.0/0.286, 0 | 0.875/0.5, 4 |
| ir | 76 (40/36) | logit | —/0.0 | —/0.0, 0 | —/0.0, 0 | —/0.0, 0 |

### Batch 1 decided spans (data: mining/ablation-batch1.json)

| class | n (der/pri) | model | (a) P/R | (b) P/R, flips | (b-pslra) P/R, flips | (c) P/R, flips |
|---|---|---|---|---|---|---|
| cp | 4657 (2405/2252) | cnb | 1.0/0.029 | 1.0/0.029, 0 | 1.0/0.029, 0 | 0.6/0.066, 13 |
| cp | 4657 (2405/2252) | logit | 0.787/0.272 | 0.765/0.287, 4 | 0.787/0.272, 0 | 0.48/0.801, 180 |
| cr | 115 (51/64) | cnb | —/0.0 | —/0.0, 0 | —/0.0, 0 | —/0.0, 0 |
| cr | 115 (51/64) | logit | —/0.0 | —/0.0, 0 | —/0.0, 0 | —/0.0, 0 |
| eq | 4645 (2404/2241) | cnb | —/0.0 | —/0.0, 0 | —/0.0, 0 | —/0.0, 0 |
| eq | 4645 (2404/2241) | logit | —/0.0 | —/0.0, 0 | —/0.0, 0 | —/0.0, 0 |
| fx | 4474 (2331/2143) | cnb | 1.0/0.033 | 1.0/0.033, 0 | 1.0/0.033, 0 | 0.674/0.242, 39 |
| fx | 4474 (2331/2143) | logit | 0.772/0.508 | 0.747/0.517, 4 | 0.772/0.508, 0 | 0.356/0.9, 232 |
| ir | 4620 (2384/2236) | cnb | —/0.0 | —/0.0, 0 | —/0.0, 0 | 0.548/0.115, 42 |
| ir | 4620 (2384/2236) | logit | 0.783/0.595 | 0.771/0.59, 5 | 0.783/0.595, 0 | 0.287/0.965, 521 |

Instruments: `mining/ablation_sub.py`,
`mining/ablation_sub_batch1.py`. Runs:
derivative-mining-ablation-20261130T074939Z (rc=0, 72 s),
derivative-mining-ablation-b1-20261130T075019Z (rc=0, 99 s),
hp-envy.
