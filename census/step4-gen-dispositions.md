# Step 4 — GEN + SHARED template lane: dispositions record

## Findings

- **74 template records authored**: GEN scope 28 records over 9 family files; SHARED scope 46 records over 9 family files. Every record is in template form from the first record — skeleton + typed named slots (subjects always state slots, verbs always paradigm slots, instruments always entity slots), fixed spans only with a named reason from the closed set.
- **Validation: zero findings.** `templates.load_templates()` loads all 74 records; `validate.validate_all()` over the whole worktree data tree returns zero findings (all five validators: no-bare-literal incl. the fixity discipline, slot-resolution, attestation, name-form, category membership). Smoke pre-check only, per the step's form — the union gates once at fan-in. (pytest is not installed in this shell; the loader + validator pass is the specified pre-check.)
- **Extraction basis.** Reviewed extraction only; no automated regex-stripping anywhere (provenance sources name census populations S1–S10 and register rules, never a transform). The acct-cik tree is not mounted on this VM, so old2/tagger items were extracted from the first-hand records that inventoried them (redo census, matrix, tagger-guard inventory, register) rather than re-read at the source — named here so the basis is checkable.
- **Gen lifecycle completeness**: inception ✓ (activity), holding ✓ (positions), early-exit ✓ (events: termination prior to maturity), on-time-exit ✓ (events: settlement at maturity + the none-at-anchor attestation component), change ✗ **named gap** (below). Dedesignation, denials, consequences, tables, context, and glue families all carry forms.

## Records authored, per family

| File | Records | Carries |
|---|---|---|
| `templates/gen/positions.json` | 4 | generic present-use holding: plain hold, notional-anchored outstanding form, fair-value-recorded form, M19 menu (list slot) |
| `templates/gen/activity.json` | 3 | generic initiation: plain enter, opener enter, risk-purpose enter |
| `templates/gen/events.json` | 3 | early exit (terminated prior to maturity), on-time exit (settled at maturity), none-at-anchor attestation |
| `templates/gen/dedesignation.json` | 3 | generic dedesignation event (fas133+), discontinuation form, pre-2001 substance variant |
| `templates/gen/denials.json` | 4 | NONUSE in generic form: did-not-hold, absence ×2, denial |
| `templates/gen/consequences.json` | 2 | generic AOCI: live reclassification, discontinued residue (R-D2) |
| `templates/gen/tables.json` | 3 | generic table caption + position row + location row (safe plural forms) |
| `templates/gen/context.json` | 2 | generic risk-context prose claiming no position (MENTION, grounds none) |
| `templates/gen/glue.json` | 4 | Intent 21 configurations: glue-true, glue-elsewhere, glue-absent, menu-assigns (list slot) |
| `templates/shared/designation.json` | 7 | cash-flow / fair-value / net-investment designation, hedge-accounting election, documentation, not-designated state form (R-B6), pre-2001 variant |
| `templates/shared/valuation.json` | 5 | effectiveness method, FV-hierarchy inputs, credit valuation adjustment, FV-changes location, valuation model |
| `templates/shared/policy.json` | 4 | policy-of-use, authorized (permission), not-authorized, no-permit policy — all grounds none (R-B8) |
| `templates/shared/programme.json` | 3 | programme-may (potential-only), when-appropriate (R-B5), authorized ceiling with specificity (R-D4) |
| `templates/shared/frame.json` | 6 | subject-prefixed frames: enter, opener-use, passive-held, as-of hold, during-year enter, employ |
| `templates/shared/classification.json` | 5 | no-bifurcation (R-B7), not-subject-to-derivative-accounting, pre-2001 single-unit variant, equity classification, regular-way exception |
| `templates/shared/settlement.json` | 5 | net basis, net cash settlement, physical delivery, clearing, cash-settlement election (STL_MECH) |
| `templates/shared/time.json` | 6 | anchor-date, year-ended, months-ended, tenor/maturity, remaining-term, maturity-date forms |
| `templates/shared/stance.json` | 5 | held-for-trading, speculative entry, dealer stance, trading-denial, no-trading manner form (R-B11, M11) |

Conventions recorded once for the whole lane:

- **Grounds on the dedesignation family is `none`**: a dedesignation realization proves the DEDESIGNATED flag (an event fact on the state record), not a position state; the family's `realizes` carries DEDESIGNATE as the category validator requires.
- **Support families carry `realizes: []`** (documentation, valuation, policy, programme, classification, settlement, time): these records realize no action-plan leg — they qualify, corroborate, or frame positions other records place. The alternative (tagging them HOLD) would manufacture legs the prose does not carry.
- **Paradigm-stock gap, named**: the seed paradigm stock (15 lexemes) carries no assess / measure / recognize / document / manage / expose lexemes. Records therefore put every subject-agreeing verb in a paradigm slot, and carry non-paradigm verbs only as base/gerund complements of a paradigm main verb inside ATTESTED_ONLY connective spans (e.g. "in assessing the effectiveness of", "in measuring the fair value of"). No conjugated non-paradigm verb form stands in any fixed span. Growing the paradigm stock with attested lexemes for these verbs is a fan-in item for the paradigm data, not something this lane papers over with SPECIMEN_LITERAL.
- **Era variants, never era folders**: designation language is fas133+ (the era register's `designation_language` is false pre-2001) with the pre-2001 substance variant inside `shared/designation.json`; bifurcation classification is fas133+ with the pre-2001 single-unit variant inside `shared/classification.json`; gen dedesignation likewise carries its pre-2001 substance variant in-family.

## Per-item dispositions — GEN scope

Surface key: **phrase** = phrase-series surface (templates + patterns); **both** = the same population is also scored on the bag-of-words surface (arrays / battery leaves).

| Source item | Disposition | Survivor / home | Surface |
|---|---|---|---|
| `gen_regex` GEN_DERIVATIVE_PATTERNS (S4) | carried, decomposed into the gen family split | gen/positions, gen/activity, gen/events, gen/denials records | both |
| old2 GEN category constructions (S1) | carried consolidated | gen_act_enter_opener, gen_pos_hold, gen_act_enter | phrase |
| old2 GEN category map (five-category map) | **dropped** — superseded by the register's six-class vocabulary (matrix M6 correction); the gen truth is carried, the map is not | — | — |
| `gen_regex` RISK_MANAGEMENT_TERMS (S4) | carried | gen/glue records, gen_ctx_market_risk, shared/programme forms | both |
| `gen_regex` HEDGING_CONTEXT_TERMS (S4) | carried | gen_ctx_topic, sh_des_pre2001_hedge_form | phrase |
| `gen_regex` SOFT_GEN_TERMS (S4) | carried consolidated — present-use forms survive; mention-only soft forms are falsepos/no-state office, cross-named to that lane, not carried here | gen_pos_hold, gen_pos_outstanding | both |
| GENERIC_RISK_GLUE + `shared_context.build_risk_managment_phrase` (M23) | carried | gen/glue.json (glue-true / glue-elsewhere / glue-absent / menu-assigns) | phrase |
| `gen.outstanding` priced form (R-B12 provenance) | carried literally | gen_pos_outstanding | both |
| Register gen states (GENERIC-CLASS: trio + DEDESIGNATED flag) | carried | the gen family split mirrors the trio; flag in gen/dedesignation | phrase |
| Bare-notional mention (`NOTIONAL_REGEX` as mention) | not carried in this scope — mention office is `falsepos/no-state/mentions` (another lane); the anchor form is carried at gen_pos_outstanding | cross-scope | — |
| M19 instrument-menu family, gen form | carried | gen_pos_menu (list slot under the generic-glue-assigns pattern; ListSlotProof obligation rides the record) | phrase |
| NU forms in generic form (FEATURES nonuse; Intent 6 apparatus) | carried | gen/denials: did_not_hold, absence ×2, denial | phrase |
| Filer-stated ZERO as a non-use form | **dropped** — R-B3 v2: a stated zero is not a non-use form and never generates as absence | — | — |
| Generic change forms (INCREASE / DECREASE) | **named gap** — no attested generic change form in the sources read, and `intents/actions.json` scopes INCREASE/DECREASE to the five classes; the gen × change lifecycle cell stands empty by name, not by silence | — | — |
| Gen dedesignation substance (R-B6) | carried | gen/dedesignation (2 fas133+ event forms + pre-2001 substance variant) | phrase |
| Gen AOCI forms (R-D2) | carried | gen/consequences (live reclassification + residue) | phrase |
| Gen table forms (`build_table_regex` safe plurals) | carried | gen/tables (caption + 2 row forms; plurals ride the position_form state slot) | phrase |

## Per-item dispositions — SHARED scope

| Source item | Disposition | Survivor / home | Surface |
|---|---|---|---|
| GEN_HEDGES designation boilerplate (S9 guard inventory) | carried | shared/designation: cash-flow / fair-value / net-investment hedge forms | phrase |
| Hedge documentation terms (`acct_std`, HEDGE_DOC_TERMS) | carried | sh_des_documentation, sh_des_elect_hedge_accounting | phrase |
| `manner.designation` | carried consolidated | shared/designation family; the not-designated state form is sh_des_not_designated (class lanes carry class-specific forms in their positions families) | phrase |
| Pre-2001 designation substance (era register: no designation language pre-2001) | carried as era variant in-family | sh_des_pre2001_hedge_form | phrase |
| Intent 5 policy classes (PolicySentence, AccountingPolicySentence, GeneralHedgingPolicy) | carried | shared/policy (sh_pol_policy_use) | both |
| Permission and not-authorized forms (R-B8) | carried | sh_pol_authorized, sh_pol_not_authorized, sh_pol_no_permit — permission office, grounds none. The gen-scope not-authorized *denial reading* consolidates here (survivor: sh_pol_not_authorized): its office is permission under R-B8; the gen denial family carries the direct denial form | phrase |
| Mitigation / programme language (Intent 5; R-B5, R-D4) | carried | shared/programme (programme-may, when-appropriate, authorized-ceiling) | phrase |
| Hypothetical / potential apparatus (Intent 7) | carried in governed form only — modals ride inside programme/settlement records over paradigm verbs; bare modal mass **dropped for this scope** (never bare modals; its home is `falsepos/modality/modal`, another lane) | sh_prg_programme_may, sh_stl_elect_cash | phrase |
| Frame forms / subject-prefixed verb templates (Intents 4, 16; M17 entry-verb constructions) | carried | shared/frame (6 records) | phrase |
| Classification statements (org-gaps G7; NON_DERIVATIVE_TREATMENT_REGEX) | carried | shared/classification (5 records incl. pre-2001 single-unit variant) | phrase |
| Settlement mechanics (STL_MECH; org-gaps G12) | carried | shared/settlement (5 records) | phrase |
| Time forms (Intent 15; stage-3 REM_TERM / MAT_FUT; M22) | carried | shared/time (6 records; the time arrays hold only fill values) | phrase |
| Stance forms (R-B11; M11; TRADING_DENIAL_SIMPLE; SPECULATIVE_PHRASES) | carried | shared/stance (5 records; trading-denial and the no-trading manner form are the family's denial subforms, `realizes: NONUSE:denial`) | both |
| Valuation forms (effectiveness, FV hierarchy, credit adjustment, VALUATION_MODELS) | carried | shared/valuation (5 records) | phrase |
| CounterpartyRiskSentence / counterparty sets (Intent 5, M15 creditdq.context) | not carried in this scope — no shared family file is named for it in the plan's tree; its office is host-book corroboration (the StateRecord's Corroboration fact): benign prose homes with the host class's context family (CR lane), trap forms in `falsepos/modality/counterparty` (falsepos lane). Named here so the item is not silently dropped | cross-scope | — |
| old2 `ExposureEvidence` manufacture path (defect D1) | **dropped by name** — policy prose manufacturing exposure is the defect; the state record is the only truth channel | — | — |
| GENERATION_PROBABILITIES / archetype weights (S1) | **dropped** — synthetic priors are shelved, never intake (plan ruling) | — | — |
| `clean_terms` / `plural()` outputs; LOOSE_GEN_REGEX as generation stock | **dropped** — named non-sources and matching machinery respectively; the generation-side obligation LOOSE_GEN priced is R-B12, carried as the gen/glue configurations | — | — |

## Notes for fan-in

- `intents/actions.json` scopes EXIT, NONUSE, and DEDESIGNATE realizations to the five classes, omitting gen — but the register's gen states mirror the trio plus the flag (GENERIC-CLASS §2–§3), and gen rows are evidence-carried for exit and express non-use in generic form. The gen events/denials/dedesignation records are authored under the register, which governs; the actions vocabulary's scope lists are the divergence, priced as a fan-in cure in the intents data (another lane's tree), not as a reason to leave gen lifecycle cells empty.
- Gen context is thin by construction (2 records): most generic risk prose files by genre under `contexts/` (the membership cascade's world test); gen/context carries only the forms whose generic derivative vocabulary is itself the subject.
- The `.gitkeep` placeholders in `templates/gen/` and `templates/shared/` were removed; the folders now carry real files.
