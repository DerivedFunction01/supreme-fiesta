# Lane 11 (non-use) — seat re-establishment, successor pass 2026-12-02

## Findings

- **Seat re-established.** Successor seat for lane 11; predecessor seat is
  dark and its record stands unamended: passes 1–4
  (`pricing/nonuse-pass1.md` … `nonuse-pass4.md`), the audit spec and
  wave-2 report, the NEAR tranches 1–3, the zero-template tranches, the
  phrase tranches 6–7, the generator-leg construction inventory
  (`pricing/construction-inventory-generator-nonuse.md`), the verb look,
  the gap-chain price, and the source check
  (`mining/nonuse-source-check.md`). No predecessor conclusion is
  re-derived in this pass; the two items below are a re-verification and
  a reception, both priced against that record.
- **The forms in force.** NU-1 express non-use, NU-2 none-outstanding at
  the anchor (instrument-scoped; does not separate INACTIVE from
  EXITED_YE alone — A1/A2), NU-3 NPNS election (now register law as
  R-B9), NU-4 potential-only compound ("may enter into / may use" +
  instrument menu, no position), NU-5 programme / permission / practice
  (R-B5/R-B8 family), NU-6 strategic alternative (compound leg only),
  NU-0 looked-and-absent (the dominant INACTIVE shape; audit-priced).
  ZERO is not a form: rejected at sentence/line scope in pass 2 and
  recorded as register law in R-B3 v2. Own-share forwards are homed by
  R-B10 (A4 closed). Every NU form is class-scoped and combination-
  priced under the lane charter; detectors spot, nothing chains.
- **Owed items standing.** (i) Coverage backfill — INACTIVE heads
  lacking `read.coverage=whole` and the audit's shallow eras, discharged
  by lane 13's audit wave reports; (ii) the two STOP lines in
  `lanes/11-nonuse.md` (fill-1 blind reads, stock exhausted at the
  holding lane; EXITED hunt draw forms (1)–(3), waiting on lane 02's
  `store/efts/` bulk return, which dual-discharges the nonuse family's
  stage-scoring leg). Neither is discharged by this pass.

## Convergence look — re-verification against the current inventory artefact

Standing form: the lane's scoped acct-cik set (`lanes/11-nonuse.md`:
`verb_core`, `verb_regex`, `prefilter_tagging`, `prefilter_evidence`,
`prefiltered_lib`, the five per-class regexes, `derivatives_core`,
`gen_regex`, `trading_regex`; `crypto_regex` and `misc_regex`
excluded), checked against the current inventory artefact,
`harvest/acct-cik-inventory-2026-11-29.md` — still the edition of
record; no successor inventory has landed, and the only hourly diff on
file is `harvest/acct-cik-diffs/diff-2026-11-29.json`. A scripted
source-level check over the scoped modules in the acct-cik tree named
by the inventory (`~/workspace/acct-cik-scout2/main/database_filter/`)
was run at this seat for this pass (authoring-side read only; no EFTS,
SEC, or body-level work).

**Reconciliation line (owner-discoveries checklist, before any novelty
claim):** this pass touches checklist item 1 (permissive/potential-use
language is not present use — NU-4's home, priced in pass 1 at 18 rows
on the corrected basis, and R-B8/R-D4 in the register) and item 6
(every NEAR/search form bounded in the leaf — applied to lane 03's
modal forms in the companion account,
`pricing/nonuse-modal-window-reconciliation.md`). Items 2, 3, 4, 5, 7,
8 are not touched by this pass's forms; item 8's gen class is noted
only where NU-2's gen pairs are composition legs, per the standing
withdrawal record. No novelty is claimed in this account.

**The first look of record does not survive re-verification as
stated.** The 2026-11-29 first look (commit 615285ab) recorded that the
absence + potential-only vocabulary is absent from the acct-cik
inventory. Re-verified:

- As a claim about **acct-cik itself, it is false, and the inventory
  artefact already says so.** The inventory's G-NU-1 addendum (same
  date) carries the verb/negation and prefilter modules in full:
  `verb_core.py` holds NEGATIVE_CONTRACTIONS (17),
  NEGATIVE_AUXILIARY (18), _DENIAL_MODIFIERS (46), SPECULATIVE_PHRASES
  (6), POTENTIAL_SUFFIX_ADVERBS (4), ROUTINE_SUFFIX_ADVERBS (9), and
  `build_negation_prefix_pattern()`; `prefilter_tagging.py` holds an
  explicit _NOT_AUTH set. This pass's scripted check confirms the
  apparatus is present in the current source tree at those names:
  POTENTIAL constructions concentrate in `verb_regex.py` (25 hits,
  with ABSENCE 14 and DID_NOT_HOLD 14), the negation lists in
  `verb_core.py`, ABSENCE/DID_NOT_HOLD/_NOT_AUTH in
  `prefilter_tagging.py`, and NPNS in `cp_regex.py` (6) and
  `prefiltered_lib.py` (3) — and, as the apparatus's shape predicts,
  essentially nothing in the five per-class regexes, `gen_regex`, or
  `trading_regex`. The absence/modal apparatus lives in the
  verb/prefilter layer, not the class layer.
- What the first look actually measured was the **battery extracts'
  top-level list extraction**, which never pulled those modules. That
  narrower claim stands: the extracts were the wrong instrument for
  the question.
- The settled form is already on the record and is adopted here
  without change: `mining/nonuse-source-check.md` — NU-1, NU-2 and
  NU-4 are the apparatus's own constructions (DID_NOT_HOLD_REGEX,
  ABSENCE_REGEX, POTENTIAL_REGEX), inherited, with the register's own
  layer being anchor discipline and class scoping; NU-3, NU-5 and NU-6
  have no apparatus home, divergence deliberate and sourced; the
  immaterial family stays out of the non-use cascade. The two NU-1
  apparatus gaps (the verb "invest" in no verb family; the
  activity-noun object, "hedging activities" denied with no instrument
  target) and the "to date" PRIOR extension remain this lane's to
  price on specimens, unchanged.

**Gap disposition.** No new gap enters lane 13's growth queue from
this look: the scoped set shows no instrument-noun gap inventory-to-
lane, and the absence/modal gap the first look named is closed by the
correction above, not carried forward. The standing growth-queue
entries touching this lane (self-reference "the Bank" / "the Fund";
the termination completion vocabulary) are untouched.

## Seat state, in the coordinator's form

Lane 11 staffed (successor). Standing matter held: the non-use /
absence vocabulary and forms, the INACTIVE side's source of record.
This pass's landed work: this re-establishment account and the
modal-window reconciliation account. Next work, in waiting-tree
order: fill 1 blind reads when lane 13 stocks packets; the EXITED
draw forms on lane 02's return; then this lane's priced follow-ons
(coverage backfill reads; pricing the two NU-1 apparatus gaps and the
"to date" PRIOR candidate on specimens).
