# Step-6 lane R3 dispositions — recurrence stock breadth (EQ + GEN + SHARED + FALSEPOS + patterns)

Base `cdfe01668` (686 loaded template records). Lane adds 40 template records and 2 patterns, and cures 2 standing records' unbindable slot (G-15). After: 726 loaded template records, 10 patterns. Files touched are the lane's scope only.

## Measure (local smoke form of census/step6_coverage_harness.py's replicated-draw path, seed 20261206, same script before and after)

| measure | before | after |
|---|---|---|
| exact-sentence recurrence | 0.4203 | 0.4074 |
| masked recurrence | 0.6223 | 0.6065 |
| sentences in more than 2 documents | 373 | 359 |
| repeated-sentence doc-mass, eq scope | 267 | 177 |
| repeated-sentence doc-mass, falsepos scope | 74 | 88 |

The panel draws the five classes plus the falsepos arm; gen and shared records do not render in panel class draws, so this lane's panel-visible levers are EQ and FALSEPOS. EQ repeated mass fell by a third; the falsepos arm's mass is intrinsic to specimen prose (falsepos records are largely fully fixed by design) and rose slightly as the arm's stock grew. The dominant repeaters (ir, fx, cp, cr, tables scopes) belong to the sibling step-6 lanes; the ≤0.010 bar is a program-level target the fan-in re-measurement prices over the union. Fan-in re-measurement is the verdict.

## G-15 cure (in scope)

The measurement record's G-15 named one record; the defect class has two instances. Both carried a `state:notional` slot no falsepos render can bind (the engine binds notional only from placed-position leg facts, and the falsepos surface places none):

- `falsepos/wrong-sense/cap:market_capitalization`
- `falsepos/proximity/contextual:pnl_quant_chain`

Cure: the slot takes the amounts array with the notional context (the standing amounts binding renders in any context). Proof: `generate_panel("recurrence-panel", ...)` raised `UnresolvedReference` on the first before this lane and completes after; the falsepos surface over 1,200 draws (300 seeds × 4 eras) renders both records with zero errors.

## Records added

Provenance codes per the step-1 census: S1 old2 generator, S3 acct-cik alt (w_emb), S4 tagger, S6 mined templates, S10 matrix/design records.

### EQ (11) — issuer records carry grounds `eq.issuer` only; no issuer record carries a position ground

Denials (+3; family 5 → 8):
- `eq-den-no-positions-held` — NONUSE:absence; S1 NO_INSTRUMENTS_TEMPLATES no-positions form.
- `eq-den-not-a-party` — NONUSE:did_not_hold; S1 NO_INSTRUMENTS_TEMPLATES not-a-party form.
- `eq-den-do-not-mitigate` — NONUSE:denial; S4 EQ_DO_NOT_MITIGATE_REGEX (the tagger's strict do-not-mitigate builder), distinct from the standing generic `gen_den_do_not_mitigate` by its equity-price-risk object.

Context (+3; family 3 → 6), all MENTION/none, S1 eq_data investments forms:
- `eq-ctx-strategic-investments`, `eq-ctx-investments-fair-value`, `eq-ctx-unrealized-on-securities`.

Issuer (+4; family 18 → 22), all S1 eq_data warrants_and_options / capital_structure forms:
- `eq-iss-warrant-exercise-proceeds` — EXIT, fas133 and later.
- `eq-iss-warrant-exercise-cashless` — EXIT, fas133 and later.
- `eq-iss-shares-reserved` — MENTION, all eras.
- `eq-iss-warrant-terms-modified` — HOLD, fas133 and later.

Events (+1; family 5 → 6):
- `eq-evt-swap-matured-rolled` — EXIT/EXITED_YE, fas133 only, consistent with the standing own-share swap records' era discipline; S6 mined-templates-eq T7 (the specimen's note reference decomposed out — no note-number fill home in the stock).

### GEN (20) — no gen record claims a class (R-B12)

Activity (+3; family 3 → 6):
- `gen_act_earnout_recorded`, `gen_act_earnout_assumed` — INITIATE, fas161 and later (ASC 805 contingent-consideration regime); S3 w_emb earnout forms. Decomposition: the specimen's acquisition-target name fill is dropped — the stock has no company-name fill home; the frame carries the earnout fact without it.
- `gen_act_initiated_use` — INITIATE, all eras; S1 initiated-use form.

Positions (+3; family 4 → 7):
- `gen_pos_earnout_remeasured` — HOLD, fas161 and later; S3.
- `gen_pos_deriv_liabilities_consist` — HOLD, fas161 and later (Level 3 hierarchy language is a FAS 157-era form); S3 deriv_liability_general, carried fully fixed as attested.
- `gen_pos_hold_aggregate` — HOLD, all eras; S1 aggregate-holdings form.

Consequences (+2; family 2 → 4), both fas133 and later:
- `gen_cons_deriv_liability_fv_change` — HOLD; S3 deriv_liability_general.
- `gen_cons_fv_change_recorded` — HOLD; S1 gain/loss detail form.

Events (+3; family 3 → 6):
- `gen_evt_earnout_settled` — EXIT, fas161 and later; S3.
- `gen_evt_earnout_paid` — EXIT, fas161 and later; S3. Decomposition: the specimen's second year fill ("in 2016 and 2015") renders as "prior years" — the stock's year fills are single-year state values.
- `gen_evt_reached_maturity` — EXIT, all eras; S1.

Denials (+4; family 4 → 8):
- `gen_den_embedded_absence` — NONUSE:absence, fas133 and later; S3 embedded absence form (the EQ top-up lane's routing of emb_no_longer_outstanding absence forms to gen).
- `gen_den_no_bifurcation_contracts` — NONUSE:absence, fas133 and later; S3 embedded absence form.
- `gen_den_not_a_party` — NONUSE:did_not_hold, all eras; S1.
- `gen_den_there_were_none` — NONUSE:absence, all eras; S1 none-outstanding form.

Glue (+3; family 4 → 7), all HOLD/ACTIVE_YE:
- `gen_glue_commodity`, `gen_glue_equity`, `gen_glue_credit` — the S4 GENERIC_RISK_GLUE construction is class-parameterized by design (the tagger builds the same frame per risk class); these three carry the commodity, equity, and credit parameterizations of the identical construction that already grounds the standing interest-rate record `gen_glue_true`. Attestation is the parameterized construction itself, stated once here rather than per record.

Context (+2; family 2 → 4), both MENTION/none, S1 POLICY_CONTEXT_TEMPLATES[GEN]:
- `gen_ctx_normal_course`, `gen_ctx_market_risk_definition`.

Routed to gen by sibling lanes and closed here: the earnout family (5 records across activity/positions/events — contingent consideration's underlying is acquisition performance, no risk class, R-B15), the deriv-liability-general forms (positions + consequences), and the embedded-absence denials.

### SHARED (5)

- `sh_sta_used_solely_hedging` — stance, NONUSE:denial/INACTIVE; S1 no-trading templates.
- `sh_pol_prohibits_speculative`, `sh_pol_policy_prohibits_use` — policy, realizes []/none per R-B8 (permission and prohibition are not use); S1 policy templates.
- `sh_val_level_inputs` — valuation, MENTION, fas161 and later (FAS 157 hierarchy era discipline, matching the tables lane's call); S10.
- `sh_stl_settlements_occur` — settlement, HOLD; S1 OPTIONAL_DETAIL_TEMPLATES settlement form, frequency as an array fill.

### FALSEPOS (4) — every record keeps `grounds: fp-only`, its `defeated_by` authority, and its first-kill placement

No-state / mentions (+3; file 4 → 7):
- `ccr_bifurcation_not_required` — MENTION, fas133 and later, defeated_by R-B7; S3 w_emb verbatim form (the EQ top-up lane's routing).
- `ccr_assessment_neutral` — MENTION, fas133 and later, defeated_by R-B7; S3 w_emb verbatim form.
- `hedge_accounting_not_applicable` — MENTION, all eras, defeated_by the tagger's exclusion guard ("(hedge|derivative) (classification|accounting) does not apply"); S4 exclusion_regex.

Modality / immaterial (+1; file 2 → 3):
- `immaterial_notional_dismissal` — MENTION, all eras, defeated_by R-D7; S4 verbatim specimen ("The notional amount was immaterial").

## Patterns added (2)

The patterns stock carried the same-class conjunction pattern for FX only (step-4 fan-in, `3ff901c6f`). Separate records per class rather than extending the FX record's legs — extending would falsify the FX record's attested form.

- `same-class-list-conjunction-cp` — legs [{class: cp, presence: position}]. Attested source: S6 mined-templates-cp T6 (swaps, floors and collars compounded in one construction) with the tagger's multi-base apparatus (S4).
- `same-class-list-conjunction-eq` — legs [{class: eq, presence: position}]. Attested source: S6 mined-templates-eq T8/T10 (EQ list and menu forms) with the tagger's EQ triple-base test case "equity options, warrants and futures" (S4).

What the F10 same-class proof still needs beyond this stock: a position-side list-slot carrier record per class whose slot names the pattern. CP carriers are outside this lane's files. For EQ, no attested position-side same-class list sentence exists in the sources read (the standing EQ list record is issuer-side and grounds-gated); named as exhaustion below rather than invented.

## Exhaustion (searched; no distinct attested form found — not invented)

- Falsepos wrong-sense **futures** and **floor** families beyond the standing stock: the sources' remaining forms duplicate standing records' frames.
- Falsepos wrong-sense **hedge** beyond the standing stock.
- Falsepos proximity **glue-spans** third form: two attested glue-span frames exist and both already stand.
- EQ position-side same-class list carrier (see Patterns).

## Routed out of scope (named, not dropped)

- old2 eq_data stock-compensation forms → `templates/contexts/compensation.json` (contexts scope, another lane's files).
- Dilution-risk and registration-statement forms → contexts genre files.
- "Total stockholders' equity was …" balance forms → `templates/contexts/statements.json`.

## Verification

- Loaders: 726 templates load (686 + 40); patterns 10 (8 + 2).
- `validate_all()` over the whole tree: **zero findings**. (First pass returned 7 findings against the new records — quoted prose inside three provenance evidence strings, and four fixed spans carrying instrument or content forms beyond their declared reason's license; all cured by re-expressing the evidence strings and correcting the span reasons to the license the form actually carries, no refusal weakened.)
- Targeted render proof: all 33 new EQ/GEN/SHARED records render through the one engine in isolation (single-record form, as the suite's list proofs do); all 4 new falsepos records render on the falsepos surface; the 2 G-15-cured records render.
- The generator2 test suite was not run locally: pytest is not installed on the agent VM and the brief assigns the gate to the step-6 union at fan-in. A templates-stock count pin in the suite moves with the merged stock at fan-in under the standing precedent.
