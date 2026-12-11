# Non-use source check — lane 11's mined forms against acct-cik's negation apparatus

Findings first. This discharges the check owed in
`mining/extraction-bakeoff-plan.md` (Form provenance, "Non-use
basis"): lane 11's NU forms (`pricing/nonuse-pass1.md`,
`pricing/nonuse-pass4.md`) checked at source level against
acct-cik's negation apparatus — `defs/verb_core.py` (303 lines) and
`defs/verb_regex.py` (725 lines) in the acct-cik source tree
(`~/workspace/acct-cik-scout2/main/database_filter/defs/`, read
2026-11-29). Source-level reading only; no body was priced and no
form is adopted or amended by this check — form changes route
through lane 11 and lane 13 on read-priced specimens.

## Findings

1. **NU-1, NU-2 and NU-4 are the apparatus's own constructions.**
   Lane 11's three explicit forms are, at source level, the same
   compositions acct-cik builds:
   - NU-1 (express non-use) = `DID_NOT_HOLD_REGEX`:
     `build_negation_prefix_pattern()` (auxiliary + "not" —
     auxiliaries include the passive set are/is/was/were/be —
     plus the contraction inventory don't/doesn't/didn't/won't/
     cannot/haven't/isn't/wasn't…, plus absolute never/neither/
     nor) × `PRE_VERB_GAP` (adverbs, comma-phrases, subject
     inversion: "nor did the company use") × INTENT_VERB ×
     `GAP_CHAIN` × TARGET. The verb families align: NU-1's "use"
     is PRU, "hold" is POSS, "engage in" is ACT.
   - NU-2 (none-outstanding) = `ABSENCE_REGEX` in surface:
     (no|none|neither|nor) × GAP_CHAIN × TARGET, with
     "outstanding" carried both as a denial modifier and as a
     POSS-verb alternative ("(remained|is|are|was|were)
     (open|outstanding|active)").
   - NU-4 (potential-only) = `POTENTIAL_REGEX` nearly verbatim:
     POTENTIAL_INDICATORS (may/might/could/would/will, considers/
     planning, seeks to, intends to, plans to, expects to) ×
     INTENT_VERB × GAP_CHAIN × TARGET, in prefix and suffix-adverb
     forms, plus `POT_MITIGATION_REGEX` for the mitigate-by-using
     shape. Inheritance is therefore carried as inheritance for
     these three forms; the register's additions on top of the
     apparatus are the anchor discipline (finding 3), class
     scoping, and read-level pricing — not the forms themselves.
2. **Two NU-1 gaps in the apparatus, named.** (a) **The verb
   "invest" is in no verb family** — POSS (hold/have/maintain/
   possess/carry/party to), PRU (use/utilize/employ/apply/
   participate/hedge-with/trade), ACT (enter/engage/execute/
   transact/purchase/issue/convert/secure), ACCT (designate/
   choose/retain) checked entire. Lane 11's NU-1 shape names
   "invest in" as a denied verb; an NU-1 statement of the form
   "does not invest in derivative instruments" fires no apparatus
   regex. (b) **The activity noun as object**: NU-1 covers denials
   whose object is "hedging" itself ("do not engage in any hedging
   activities" — the Bonanza Goldfields 1439264 FY2012 specimen's
   second clause). The apparatus reaches "hedging" only as a
   GAP_CHAIN modifier en route to an instrument TARGET, or via
   `STRICT_DO_NOT_MITIGATE_REGEX`'s risk alternation; a denial of
   the activity with no instrument target fires neither. The
   specimen's first clause ("do not hold any derivative
   instruments") fires DID_NOT_HOLD; its twin clause is the
   uncovered form. Both gaps are candidate extensions for lane 11
   to price on specimens, not apparatus defects — acct-cik's
   cascade pairs the verb apparatus with per-class target regexes
   whose coverage this check did not price.
3. **The anchor is the register's, not the apparatus's.** What
   makes NU-2 a register form is its binding to the anchor
   ("outstanding at December 31, YYYY"); no apparatus regex binds
   a denial to a date or year-end. Lane 11's priced ambiguities
   are apparatus-visible: A1 (NU-2 does not separate INACTIVE from
   EXITED_YE) — the separation machinery exists in the apparatus
   but in a different branch (TERMINATION_VERBS,
   STRICT_TERMINATION_REGEXES, EARLY_TERMINATION_REGEX), so a
   cascade reading ABSENCE alone inherits A1 exactly as priced;
   A2 (instrument-scoped, not class-scoped) — ABSENCE_REGEX fires
   per target mention by construction.
4. **NU-5, NU-6 and NU-3 have no apparatus home — divergence
   deliberate, now sourced.** NU-5 (programme / permission /
   practice, R-B5/R-B8) is not a verb-apparatus form; the nearest
   machinery, `ROUTINE_REGEX` (typically/generally/routinely ×
   verb × target), prices stated practice as routine *use* — the
   opposite valence from NU-5's no-anchor-position reading. The
   two separate at read level (an anchor position stated or not),
   and importing ROUTINE_REGEX as an NU-5 spotter would invert
   the form. NU-6 (strategic alternative — risk managed by other
   stated means) is not a negation of derivative use at all; the
   apparatus's mitigation verbs and their negated strict form are
   NU-1-adjacent, not NU-6. NU-3 (NPNS election) is an
   accounting-scope statement no apparatus component addresses —
   consistent with lane 11's A5 (the register itself carries NPNS
   as convention pending R-B9). The earlier settlement G-NU-1
   (absence vocabulary is not absent from acct-cik) stands and is
   now sourced: the absence apparatus is ABSENCE_REGEX +
   DID_NOT_HOLD_REGEX + the immaterial set (finding 5).
5. **One apparatus family must stay out of the non-use cascade.**
   `IMMATERIAL_REGEXES` ("the fair value of the interest rate
   swaps was immaterial", "the notional amount was not
   significant") prices a held-but-trivial position — at read
   level a position, not non-use. It has no NU counterpart, and
   correctly so; any future cascade composition that lets the
   immaterial set spot INACTIVE would manufacture the error the
   NU set exists to avoid. Recorded here as the check's one
   guard-shaped output.
6. **Pass 4's mined candidate is apparatus-composable except its
   distinguishing phrase.** "To date we have not [used]" (fx,
   support 4 filings, 0 ACTIVE; pass 4's one proposal, for the
   NU-1 family): the negation composes — "have not" is in the
   inventory (auxiliary have + not; haven't among contractions)
   and DID_NOT_HOLD fires on the composed sentence. But "to date"
   itself is no apparatus element: SPECULATIVE_PHRASES carries
   "from time to time / periodically / in future periods" and
   PRIOR_INDICATOR carries historically / previously / in the
   past / prior to — neither carries "to date". The candidate's
   cumulative-history force (denies any use ever, stronger than
   NU-1's present tense) lives in exactly that phrase; as a form
   it enters as a PRIOR-family extension, not a negation
   extension.
7. **Apparatus details the register's forms already embody,
   confirmed at source.** The `expects to` POTENTIAL_INDICATOR
   carries a negative lookahead — `expect(?:s|ed)?\s+to(?![-
   ]continue)` — so "expect to continue" (active use) is not
   flagged potential: the apparatus's own priced fix for the
   symmetric error to NU-4's caveat. PASSIVE_VERB_REGEX's
   past-only variant ("swaps were held") plus PRIOR_INDICATOR is
   the apparatus's prior-period possession machinery — the shape
   lane 03's reads price as prior-era evidence (e.g. a swap
   expired in a prior fiscal year grounds no EXITED leg in the
   staged year).

## Disposition

The bake-off plan's provenance entry for the non-use basis is
updated from "divergence, named and owed a check" to the checked
state: NU-1/NU-2/NU-4 inheritance (finding 1) with two named
apparatus gaps (finding 2); NU-3/NU-5/NU-6 divergence deliberate
and sourced (finding 4); the anchor and class-scoping disciplines
recorded as the register's own layer (finding 3). The two NU-1
gaps and the "to date" PRIOR extension are lane 11's to price on
specimens; the immaterial guard (finding 5) is recorded for any
lane composing a non-use cascade.
