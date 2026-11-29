# CP extraction — pass 2: optimized path, result-preservation proven (lane 06)

The optimization direction applied to this lane's extraction path:
repeated pre-training computation hoisted and shared — bodies are
decompressed, tokenized and n-gram-counted **once per basis**,
parallel over worker processes, and every stage (naive census,
seed-anchored census, shortlists) reads the shared counting
instead of re-deriving it. The counting is the manual
document-frequency form throughout; no vectorizer is involved at
this base size, and the hoisting is where the time was.

Optimized path: `pricing/cp_extract_opt.py`; run of record
`derivative-cp-extractopt-20261129-20261129T145353Z`, MSI, exit 0;
data `pricing/cp-extract-opt-results.json`.

## Result-preservation (the proof burden)

Against the pass-1 record (`cp-extract2-results.json`,
`cp-extract3-results.json`, and the naive census summary):

- Stage A (naive): 26,096 candidates; union identical
  (45 tp / 26 fp / 0 fn, P .634 / R 1.000).
- Stage B (anchored): all 843 full-base and 845 split candidates
  **field-identical** (derivation counts, seed/instrument tags,
  and tp/fp/fn/tn + precision + recall on each of the in-sample,
  holdout and full-register pricings — 5 priced lists compared
  row by row, zero differing fields).
- Stage C (shortlists): 38 + 22 candidates, field-identical;
  every union price identical.

Verdict: **identical candidates and prices** — the optimized
path replaces the three-script path for this lane's extraction
work from here.

## Wall time, before / after

Before: three separate fires, each paying the full basis
computation plus upload/venv overhead — run-record durations
≈90 s (extract1) + ≈84 s (extract2) + ≈112 s (extract3) ≈
**286 s total**, the basis paid three times. (The pass-1 scripts
did not instrument internal walls; the before figures are the
run-record totals, named as such.)

After: one fire, run-record duration ≈51 s, of which the script
itself is **6 s**: basis (load + tokenize + count, 213 docs,
parallel) 4.5 s paid once; stage A 0.5 s; stage B 0.6 s; stage C
<0.1 s. The remaining record time is the same upload/venv
overhead the before figures also carry. Successor derivations
inherit the shape: a new stage costs its census arithmetic, not
a re-tokenization.

## The small-scale A/B, in the test-first form

The same comparison run as a small-scale side-by-side, on the
specimen the direction names — one small priced basis, the
pass-1 derivation years (FY1996–98, 41 docs; holdout FY1999–2000,
30 docs) — current counting path vs hoisted path in one run
(`pricing/cp_extract_ab.py`; run
`derivative-cp-extractab-20261129-20261129T150010Z`, MSI, exit 0;
data `pricing/cp-extract-ab-results.json`):

- Path A (serial per-stage, as pass 1 ran it): **3.61 s**.
- Path B (hoisted basis, parallel workers, shared counting):
  **1.12 s** — ≈3.2× at this scale, before the per-stage
  re-derivation the full path also removes.
- **845 candidates priced on the holdout; candidates and prices
  identical** between the paths (full priced lists compared in
  the run itself).

The full-scale proof above and this small-scale pair agree; the
small form is the one successor extraction work tests with first.

## Named while running it: the register grew past the basis

The optimized run's first fire failed on a register row with no
packed body — the register has grown since the pass-1 basis pack:
**22 priced CP accessions added** (235 priced CP rows now vs 213
at pass 1), six of them pre-2001 (two ACTIVE FY1997, INACTIVE
FY1998/FY1999/FY2000×2, one FY2000-era row at the era edge). The
result-preservation proof above runs on the pass-1 basis, with
the 22 rows excluded and named in the run output and in
`cp_extract_opt.py`'s basis-restriction note. Consequence for
this lane, entered as an owed item: repack bodies for the 22
rows and reprice the standing sets on the grown base — the
pre-2001 floor cell grows with them, and every standing price in
passes 1–6 is a price on the 213-accession basis until that
reprice lands.

**Reconciliation line (standing form):** lane 02's acct-cik
module-list inventory re-checked, first edition dated 2026-11-29
(unchanged). Gaps found: none new.
