# NEAR width / phrase specificity audit — what tuning has actually been done (lane 14, 2026-12-02)

## Findings

**Width tuning as a deliberate pass has never been run.** No leaf in
the programme has ever had its width changed after a stepped-width
price comparison, and no per-leaf or per-family width adoption is
recorded anywhere except one gate-level choice (FX pass 1, below).
What exists instead: width *variation* in four pockets (only one of
them ever priced), family-level widths inherited by convention at
authoring, and a real list of *specificity* adjustments — every one
of them driven by a failure or an owner rule, none by a width price.

## The one priced width comparison

- **FX pass 1 anchor gates (lane 05, body-side over held hit sets):**
  carrier ∧ ≥2 anchor families at NEAR(35) reads panel P .960 /
  R .906 post-2001 and "dominates its w20 twin (P .956 / R .811) on
  every axis"; carrier ∧ any-anchor at w20 is the recall-preserving
  point (P .944 / R .962). Pre-2001 both gates collapse and no gate
  is adopted. This is a width choice made on a priced comparison —
  at the combination/gate level, era-split, post-2001 only. It is
  the sole instance of its kind in the record.

## Width variation that exists but was never priced as tuning

- **Battery nd-pairs (harvest/leaves.json):** the original battery
  was authored with paired widths — ir `"callable swap"` /
  `"constant maturity swap"` forms at NEAR(20) and NEAR(35) over
  {notional, designated, fair value, outstanding}; gen
  `"derivative activities"` and fx `"participating forward(s)"`
  forms at NEAR(8) and NEAR(20). The comparison was never drawable:
  every quoted-operand pair counts 0 at both widths under the
  quoted-operand mechanism (`harvest/NEAR-COUNTS-REPORT.md`), and
  the one bare-operand pair that counts at both widths —
  `swap NEAR(20) notional` 86,226 vs `swap NEAR(35) notional`
  96,052 (master totals) — has no recorded price drawn from the
  pair.
- **Lane 12 NEAR tranche 1 (generation rule, standing):** "NEAR20
  is the priced width for notional/fair-value anchors pre-133,
  NEAR8 where the CP accounts priced it; a width not yet priced
  for a form is undesignated and both widths are counted" — new
  forms are generated at both widths (8 and 20) with adoption
  deferred to a pricing that has not yet been run for them. Tight
  pairs NEAR(2)/NEAR(5) for the VaR phrase's own tokens.
- **Anchored-twins battery (lane 02, SL-33/SL-36):** the 47 bare
  leaves' anchored twins fired at k ∈ {8, 15, 20, 30} (scope and
  anchor enumerations supplied from this seat). Variation for
  comparison by design; the counts stand at lane 02 and no twin
  ids stand in this tree's master (669 counted ids) at audit
  time, and no adoption has been drawn from them.
- **CR ndxv verb pairs (recount family):** the flat-form
  re-expressions of the CDS verb constructions were authored and
  counted at both NEAR(20) and NEAR(30) — 24 stems × 2 widths
  standing in the master (`cr.ndxv_*_20` / `cr.ndxv_*_30`, sg and
  pl). The recount that carried them established non-zero vs
  mechanism-zero; no 20-vs-30 price has been drawn from the pairs.
- **Body-side single-width prices:** CP specifics-context swaps
  priced at NEAR(8) document-side (P 1.000 / R .226); the modal
  window at NEAR(10) (`periodically NEAR(10) contract`, 19 occ /
  15 ACTIVE docs, staging-grade only); CR pass 3's
  `tranche_credit_w30` (3/13, 0/211). Each priced at its one
  width; no second width was ever run beside any of them.
- **ir.cand_* candidates (lane 04):** candidate leaves authored at
  w6 / w10 / w20 across candidates (`ir.cand_forward_agreement_w6`,
  `ir.cand_entered_swap_w10`, `ir.cand_risk_notional_w20`, …) —
  width varies between candidates, never within one form.

## Single inherited widths, never priced against another

Width census of the battery (harvest/leaves.json, 181 NEAR
leaves): NEAR(6) ×1, NEAR(8) ×25, NEAR(10) ×20, NEAR(15) ×20,
NEAR(20) ×71, NEAR(30) ×24, NEAR(35) ×20. By family the standing
conventions, all inherited at authoring and none stepped:

- **cp complex at NEAR(15) — the largest unpriced-width
  population in the programme:** the intake matrix (17 names × 5
  instrument types, 85 leaves) and the commodity generator's
  composition rule (name × 5 types at NEAR(15); multi-word form
  `"name" AND <head token> NEAR(15) <type>`) — 1,910 generated
  leaves at run1, all at the one inherited width.
- **fx:** `currency NEAR(15) swap/forward/contract` (3 leaves) at
  the same convention; the remaining fx NEAR leaves are the
  nd-pairs above.
- **eq tranche 1 (lane 15):** position forms at NEAR(10), the
  context control at NEAR(20) — width by construction class.
- **cp tranche 1 (lane 06):** spot-deferred legs at NEAR(10),
  context forms at NEAR(15) — "its width pricing the
  interruption" is the authoring rationale recorded; no second
  width was counted for any of the 13.
- **gen families:** significance forms `recognized/recorded/…
  NEAR(8) earnings/income/equity` (21 leaves) at NEAR(8); zero
  forms at NEAR(10); tail forms at NEAR(10); reclassification /
  dedesignation forms at NEAR(20).
- **cr:** anchor-set NEAR forms at NEAR(20) (cds_phrase ∧
  notional / fair value, priced 2/0 and 2/0) and NEAR(30)
  (participation ∧ credit protection / swap, priced 4/0 and 4/0)
  — each priced at its authored width only; crgen1 tranche 1
  (26 leaves) authored at NEAR(15) ×9 / NEAR(20) ×9 (+ phrases),
  unfired.
- **designation family (this seat):** 22 leaves with NEAR widths
  {10 ×6, 15 ×6, 20 ×2} assigned per construction at authoring;
  unfired as desig14.
- **termination family (lane 10):** anchored re-expressions at
  NEAR(10) / NEAR(15), widths carried from the struck originals
  (see specificity list) — the operand changed, the width did not.
- **vocabulary intake:** 85 cp leaves at NEAR(15) (the matrix
  above) and 4 at NEAR(20); the 12 ir locks are phrase forms.

## Specificity adjustments actually made, with their evidence

1. **Anchor-rule re-expressions (owner rule, 2026-11-30):** 6
   counted tranche-1 termination leaves unmarked and re-expressed
   anchored; 23 class-general `"<form> NEAR(10) outstanding"`
   pairs struck pre-fire and re-expressed with `derivatives` as
   first operand (`pricing/term-near-anchored-corrections.md`).
   Evidence: the rule itself; the struck forms measured generic
   populations.
2. **Spot-deferred substitution (same rule):** `spot NEAR
   deferred` struck uncounted (neither token an anchor) and
   replaced by `spot NEAR forward` / `deferred NEAR forwards`
   at the same width, NEAR(10) (lane 06, cp tranche 1).
3. **Commodity bare-name exclusions (generator composition):**
   bare `oil`, bare `gas`, bare `power` take no leaves, marked
   `excluded_at_composition`; the specific names (crude oil,
   natural gas, electricity, gasoline, …) carry the leaves.
   Evidence: the bare forms "would price the noise"
   (`pricing/commodity-generator-spec.md`).
4. **Commodity multiword form cure (failure-driven):** the
   quoted-phrase NEAR form form-failed entire on lane 03's
   attestation (a quoted phrase in a NEAR operand returns empty
   on EFTS by construction); cured to the flat form `"natural
   gas" AND gas NEAR(15) futures` — AND-phrase plus head-token
   NEAR. Attestation after cure: multiword attested 22 / thin
   23 / unattested 7.
5. **Quoted-operand re-expression entire (mechanism):** 118
   battery NEAR leaves and the 48 cr.nd3l leaves re-expressed to
   the flat bare-token form after the NEAR-COUNTS-REPORT
   established the mechanism (6095133 recount; one true zero).
   Form changed; widths carried.
6. **Phrase-first re-expressions (owner rule, 2026-11-30):**
   constructions contiguous in their specimens moved from NEAR
   to exact phrase leaves — cp tranche 1's written call(s),
   basis swap(s), costless collar(s); the bare `gen.designation`
   leaf dropped from the designation family on the same rule.
   Evidence: the specimens' contiguity; NEAR retained only for
   interrupted constructions.
7. **CDS acronym era split (priced):** the bare CDS acronym
   prices 1/3 overall but 0/3 pre-133 — recorded as a stripper
   candidate for the pre-133 era, never a carrier (CR anchor
   set, this seat). Specificity by era, on specimen prices.
8. **Present-usage lock (owner rule, 2026-11-30):** a contiguous
   phrase is locked only with the filing's own year in the date
   position or a present-usage word; tranche 1's eight phrase
   leaves all stand unlocked as population leaves. A specificity
   slot named per leaf; the locked forms are not yet composed.
9. **Modal-window bounds (lane 03):** modal forms carry their
   bound in the leaf (`periodically NEAR(10) contract` bounded
   by the generic contract term; `may NEAR(10) future` named a
   weak bound on its face) under checklist item 6 — specificity
   recorded at authoring, priced on occurrences at the one
   width.

## What this leaves for the tuning pass (scope named, not priced)

The families standing at a single inherited width with live
populations and no stepped price: the NEAR(15) cp complex (intake
matrix + generator leaves), fx `currency NEAR(15)` forms, eq
tranche-1 NEAR(10) forms, gen significance NEAR(8) family, cr
NEAR(20)/NEAR(30) anchor forms, and — before they fire — the
crgen1 and designation-family widths. The battery nd-pairs and
the twins battery already carry multi-width counts in part; the
quoted-operand pairs among them measure nothing and would need
flat-form re-expression before any stepped price is drawable.
