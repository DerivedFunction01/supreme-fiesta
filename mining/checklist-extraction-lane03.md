# Checklist extraction — mining / rating domain (lane 03)

For lane 13 successor 2's assembly of `register/CHECKLIST.md`
(plan `pricing/programme-checklist-plan-2026-12-04.md`,
7211337b). Every line: item, intent, state, price, register
basis at pricing, source commit. **Current register at
extraction: 39,469 decided cells / 7,056 decided keys.**
Staleness is stamped against that count; every rating
fragment below is > 1,000 decided cells stale and enters
the re-test queue — the prices stand as recorded, the
flag is the queue's, per the plan.

## Standing pattern — feature-rating weighting (context/stratum)

- **Weighting pattern across families** — state: standing.
  Leaf level: era-level ratings win most classes in every
  rated family; global takes cr in two of three families
  where a winner is claimable; **no shrunk mixture
  (k ∈ {25, 100, 400}) has won any class in any family**.
  Model level (A6): one pooled model with era features.
  Source: the four fragments + A6 readout below.

## Family lines

- **chain anchors (6 leaves)** — intent: usage realization.
  State: rated. Price: ir anchor separation **.469** on
  1,313 register accessions (corrected basis); cr anchor
  **.657** own-class, .569 cross-class on ir anchor.
  Weighting: era wins ir/fx/cp, global wins cr/eq; 5 era
  inversions, all late-era cross-class. Basis: 30,030
  decided cells. **STALE (Δ 9,439 cells).** Source:
  mining/rating-chain-fragment.md at **7c7b4b32** (the
  corrected fragment; fb667b91 superseded in full — its
  64-accession basis was a dash-format join artifact,
  cured in the instrument).
- **beacon-b absence forms (n1a/n1b, 31 leaves)** —
  intent: non-use attestation, **inverted on the
  evidence**. State: rated; consumed as programme-presence
  markers, never nonuse evidence. Price:
  n1b_cr_not_outstanding × cr separation **.413**,
  precision .645 (197 accessions);
  n1b_ir_not_outstanding × ir .260 / × cr .332 (751);
  the only against-active form,
  n1a_gen_no_derivative_financial_instruments, at
  −.004…−.010 (50). Weighting: era wins ir/fx/cp/eq,
  global wins cr; 43 inversions, concentrated in
  cross-class cr readings in asu. Basis: 31,375 decided
  cells. **STALE (Δ 8,094 cells).** Source:
  mining/rating-beacon-b-fragment.md at **2c8e7921**.
- **entryverb-b fence leaf (ev_fence_force)** — intent:
  guard/fence. State: rated; carried as a **guard feature
  by construction** (NOT-leg form; its price is a
  combination price the per-leaf rating cannot give —
  lane 14 prices it in combination). Price: fires on 4
  register accessions, below the support floor;
  separation ≈ 0 in every class and variant; **no variant
  winner claimed** (the machine output's shrunk25 winner
  is a scoring-form artifact at this support, named on the
  fragment's face). Basis: 31,375 decided cells.
  **STALE (Δ 8,094 cells).** Source:
  mining/rating-entryverb-b-fragment.md at **19724d79**.
- **gtrev2a — gentemplate rev2 shard-A (93 leaves)** —
  intent: usage realization. State: rated. Price:
  precision instruments — gt2_ir_uses_interest_rate_swaps
  × ir precision **.884** / separation .069 (138
  accessions); gt2_fx_uses_foreign_currency_swaps × fx
  precision **.950** (20); gt2_cr_uses_credit_default_
  swaps × cr precision **.917** (12); separation is
  recall-bounded (.01–.07) family-wide — the leaves
  confirm, they do not find. cp leaves price near zero
  on the register. One duplicate pair at Jaccard 1.0
  (gt2_cp_purchase_commodity_futures ~
  gt2_cp_purchase_commodity_futures_contracts — carry
  one). Weighting: **era wins all five classes** (first
  sweep); 31 inversions. Basis: 34,610 decided cells.
  **STALE (Δ 4,859 cells).** Source:
  mining/rating-gtrev2a-fragment.md at **5c9fa2b8**
  (carried in that commit; content at the named paths).

## A6 — model-level era weighting (context/stratum)

- **Pooled model with era features** — state: settled
  (classifier training form). Price (AUC, split-half both
  directions, 30-leaf banked matrix): pooled ir **.8168**
  / cp **.7912** win outright; per-era branches win no
  class (cp −.0086 vs pooled); shrunk400 nominal wins
  fx/cr/eq at ≤ +.0065, at the k nearest pooled. The
  delta's fixed 0.70/0.30 blend is not reproduced at any
  k. Basis: per-class binary supports 6,220–6,363 cells
  on the register of 2026-12-04T03:13Z. **STALE** (the
  register has since grown past the gtrev2a basis of
  34,610 cells; re-run owed when entryverb-a / v27 /
  decomposition matrices bank, per the readout's own
  inversion condition). Source: mining/a6-model-era-
  weighting.md at **c6c0cd91**.

## Pre-2001 pass 3 (era: pre-SFAS 133 regime)

- **Pre-2001 chain-head re-run, pass 3** — state:
  discharged. Corpus figures (not register prices):
  487 documents, 0 failures, 26,446,727 tokens, FY
  1996–2000 distribution as filed, panel 218/269; carrier
  table identical to pass 2, whose published figures the
  pass-3 method re-derives exactly. Register-priced
  figures: **211 leaves priced** against the current
  census (1,662 single-active cells) vs pass 2's 1,394
  knowns lines. Basis: 35,520-line knowns snapshot at
  staging. **STALE (Δ ≈ 3,949 cells)** on the priced
  figures only. Source: mining/pre2001-pass3.md +
  mining/pre2001-pass1.md (pass-3 update section) at
  **1101103c**.

## Definitional emit (definitional burden)

- **Definition-only cells, pre-2001** — state: FP-guard
  specimens (not prices), per lane 13's pricing at
  87f33424. Price: exactly **5 definition-only cells**
  over 150,754 instrument sentences (1,580 definitional)
  on the distinct-accession basis, all pre-2001:
  0000317187-98-000004 (cp 2, cr 2), 0000912057-99-001712
  (cr 1), 0000950144-97-013535 (cp 1, cr 1). None stands
  in the register. Source: mining/defflags-pass1.md at
  **20471f5e**; detector is acct-cik's DEFINITION_
  INDICATORS unmodified. Corpus-basis item — no
  staleness stamp applies; the A1 index-page census
  (in flight at lane 02) covers the same stock's body
  integrity.
