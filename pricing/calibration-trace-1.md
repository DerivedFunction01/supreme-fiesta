# Calibration trace 1 — why the stage's wrong cells are wrong (2026-11-30)

Population: stage labels (queue store + batch-2 rollup) vs gold heads.
Scored 3,146 decided cells: 2,961 agree / 185 disagree. Span-score
coverage local for 2,375 scored cells and for 145 of the 151 binary
errors (batch 2's full span set rides its local-main state copy; the
trace completes over it when the cured pass lands).

## Findings

1. **Misses are confident, not borderline.** Of 86 missed-present cells
   (stage INACTIVE, gold ACTIVE_YE), 80 have peak present_use < 0.30 —
   the model never came close to firing; 6 have no spans; **none** sit
   in 0.30–0.70. Lowering the bar buys zero misses. The model does not
   recognize the position's form in the spans it read: a recognition
   (form/vocabulary) failure, not a threshold failure.
2. **False presents are half confident.** Of 65 (stage ACTIVE, gold
   INACTIVE): firing span ≥0.90 in 33, 0.80–0.90 in 15, 0.70–0.80 in
   17. Raising the bar to 0.90 still keeps the 33 worst.
3. **The score is informative but over-confident.** Stage-ACTIVE
   agreement by firing band: 0.70–0.80 → 51.2% (21/41, a coin flip),
   0.80–0.90 → 72.3% (47/65), ≥0.90 → 93.7% (539/575). Monotone, so
   the score ranks risk honestly; but a 0.95 span is right ~94% at
   cell level, not ~99% — the top band carries a real error floor.
4. **The marginal band is a trade, not a fix.** Raising the ACTIVE bar
   to 0.80 converts all 41 cells firing in 0.70–0.80 to residue:
   ~21 right lost to remove ~20 wrong.
5. **EXITED (34) is a separate class** — the stage has no exited form;
   an anchor-dating problem, not calibration.

## Disposition

Calibration (threshold) is not the lever for either error mass. The
next trace is specimen-level: the firing spans of the 33 confident
false presents and the decisive spans of the 80 confident misses,
classified by construction — that names the forms the model misreads
in each direction, which is vocabulary/cascade work.
