# v2.8 augmentation plan — from the deep-research register (8c517b8b)

Owner direction 2026-12-03 ~21:28 EST: plan what the v2.8 delta lets us augment, then implement. The delta's own build ran on 2 vCPU; the augmentations below are sized to the venue fleet (local-main + azure standing), not to a sample. Source grades are the register's; nothing here re-opens a settled verdict.

## A1 — Pre-2001 body-integrity census (register R-14) — PRIORITY 1
Executor: lane 03 (signature design) → lane 02 (venue run) → lane 13 (record).
The delta found 199 pre-2003 "filings" that were EDGAR index pages trapping 101 active rows. This programme's pre-2001 decided stock — where all 5 definition-only FP-guard cells sit — has never had that census. Signature-match decided pre-2001 accession bodies against the index-page form; any decided key whose body is an index page is named on the census face, its heads suspended pending re-capture, and the finalized classifier does not price off the pre-2001 stock until the census returns. Runs venue-side over banked bodies, split across both venues.

## A2 — Standing exact-precision re-audit of hard-deciding forms (R-09)
Executor: lane 14 (audit list + pricing) → lane 13 (record).
The delta's main v2.8 act — demoting its own beacon locks on exact precision audits — is adopted as a standing method: every hard-deciding form in the cascade (locks, kill pairs, seed shapes) carries a scheduled re-audit on the current register, demotion on failure automatic. First pass covers the forms lane 14's fragments already priced plus the entryverb seed shape and the gentemplate's attested leaves.

## A3 — Split-half admission + pair-rescue census (R-11, R-12)
Executor: lane 14.
Sha1-parity split-half validation becomes the admission test for any conjunction pair entering the J-X gate class (the delta's 60 INACTIVE_KILL pairs were admitted exactly this way; the pairs themselves do not transfer). Pair-rescue census over the programme's singly rejected forms, delta form: 24 of 66 revived at p=1.0 on both halves — the census names which of our rejected singles revive as pairs and which stay rejected on both halves.

## A4 — Gentemplate revision 2 (R-01, R-02, R-03)
Executor: lane 11 (generator) → lane 02 (counts) → lane 14 (pricing) → lane 03 (rating).
Adopt from the delta's compiler: the leaf schema fields (era_scope, slice_id, role, pack_group) and the compile-time validators (Gate-7 anti-bleed token bound, banned bare modal phrases). Add the Wave-5 factored axes B/C (P&L mechanics, AOCI mechanics) as generation axes — the two discourse functions the current template has no counterpart for. Add alias leaves from acct-cik generator2's alias-binding form (the one generation form neither leaf generator models). Cure the revision-1 bare-plural crossing defect in the same revision (attested shape singular+article).

## A5 — Document-form branch flags (R-05)
Executor: lane 13 (register fields) → lane 03 (prevalence pricing).
The delta's era branches are document-form, not calendar: B1 = combined Form 10-K × first-person, B2 = first-person × position evidence. Combined filings are unflagged in this register. Add the two flags as context fields on decided keys; lane 03 prices their prevalence and class/state separation on the current register.

## A6 — Model-level era weighting, programme-side run (register residual)
Executor: lane 03, venue fleet.
The delta comparison could not settle era weighting at model level (its fixed 0.70/0.30 blend is a different object from lane 03's leaf ratings, where no shrunk mixture has won any class). Run it here, full grid over the leaf hit matrix: pooled vs per-era vs shrunk mixtures (k ∈ {25, 100, 400}) at model level, per class, on both venues in parallel — the run the delta's 2 vCPU could not afford. Result prices whether the finalized classifier trains era-branch models or one pooled model with era features.

## A7 — live_open future-era device (R-06) — STAGED, not commissioned
Held for the finalized-classifier build: open future era, heavier regularization, year-lock features zeroed, temporal holdout (fit ≤2019, test 2020–2025). Named here so the classifier assembly inherits it; no lane commissioned until assembly starts.

## Venue form
A1 and A6 are the compute pair: split across local-main and azure per the standing two-venue rule, run records on both. A2/A3 pricing rides lane 02's firing queue. No compute on the Muse VM.
