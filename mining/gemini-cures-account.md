# Gemini port — divergence cures, delta account

Findings first. **The literal-form cure moves 3 of 1,246
verb-peel rungs** — all in the "use" family, all created by
the -s collapse ("uses" → "use"): "company use" 2 TP / 4 FP
→ 0/0, "the company use" 1/3 → 0/0, "we use interest rate
swap" 1/0 → 0/0. The entered-ladders are unchanged to the
count (inflect_light never touched "entered"); the negated
firings on the ladder stand as real text in both passes (871
on the degenerate rung "the company"). Staged candidates
move 352 → 364 in literal form. **The section anchors price
for the first time in their cured form** (the pass-1 anchor
output never existed — its coral leg died at setup): all 14
anchors fire in all five classes; the cured 3-way a01 reads
ir .648, fx .636, cp .660 pooled over eras; the strongest
anchors are a11_counterparty (ir .778, fx .810) and
a06_oci_equity (ir .704) — context-grade, as their role
holds. cr and eq anchors price low throughout (≤ .21), the
standing pattern for those classes.

## The cures (master 173dc4a)

1. Verb-peel prices literal surface forms: the
   `inflect_light` call on the Gemini ladder stock is out;
   rungs match bodies as written. Re-run: `verb-peel2.json`
   beside pass 1's `verb-peel.json`.
2. Section anchors: bare "power" is out of the CP prefix
   set (the package's own token hygiene — voting/buying
   power bleed), and `has_triple_near` is the package's
   3-way pairwise conjunction (pfx NEAR5 inst, inst NEAR18
   slot, pfx NEAR22 slot); the same-inst span form my pass
   carried is the package's separate `has_span_coloc`.
   First pricing: `section-anchors.json`.

## Defect exposure, as directed

- The "power" defect was CP-only: neither the cr nor the eq
  derived set carries the token, and ir/fx sets are the
  package's own.
- The 2-leg triple-near rode a01 in EVERY class (it is the
  shared helper), so the cured a01 supersedes any pass-1
  form programme-wide — there being no pass-1 anchor data,
  nothing priced stands corrected retroactively.
- The inflection defect rode only the Gemini ladder stock
  (the one call site); window and long-phrase stock enters
  the peel in its own mined form in both passes.

## Label basis (point 3)

Per lane 13's ruling the loader is re-keyed to (cik,
fiscal_year, risk_class), last row in file order per key
(master 316c4ac), and the bounded re-run runs as the peel2 /
peel3 diff: rungs whose numbers move are the affected set.
That account lands with peel3's return.
