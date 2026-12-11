# Step 4 — CR template dispositions

Scope: `generator2/data/templates/cr/` on `gen2/step4-cr`, built over foundations HEAD `676141804`. Sources of record: `census/mined-templates-cr.md` (S6, 32 templates), `census/generator2-redo-census.md` (step-1 dispositions and bars), the gold register (S8: R-B3 v2, R-B6, R-B8, R-B15, R-D2), the tagger-side records (S4: `cr_regex`, `verb_core`, `COUNTERPARTY_REGEX`, the guard inventory), and the lane inventories (S9: lane 11 nonuse NU-1/NU-2, lane 14 designation event forms, lane 10 term forms). Reviewed extraction only; the acct-cik clone was not reachable from this seat (it lives on the local venue), so extraction ran over the mined record — itself the reviewed extraction of the fixture stores — plus the census, register, and guard records. No automated regex-stripping was used anywhere.

## Findings

- **53 records authored, 9 family files**: positions 12, protection 10, events 6, denials 6, consequences 5, tables 5, context 4, dedesignation 3, activity 2.
- **Validation: the package loaders load all 53 records and `validate_all()` over the whole worktree tree returns zero findings** (plain `python3` smoke pre-check, per the step-4 brief; the union gates on the venue at fan-in). No pytest exists on the agent shell, so the package test suite was not run locally — named here, not skipped silently.
- **All 32 mined templates are dispositioned below**: 4 carried literally, 24 carried consolidated (survivor records or survivor scopes named), 2 dropped in part with reasons (T12 whole, T19's index leg), the remainder split across scopes under the membership cascade with the split named per item.
- **Protection bought vs sold is carried by distinct records, never by prose accident**: bought — `cr_pos_bought_protection`, `cr_prot_participation_bought`; sold — `cr_pos_sold_protection`, `cr_prot_participation_sold`, `cr_prot_seller_max_payments_prose`, `cr_prot_insured_max_payments`; both directions stated — `cr_prot_both_directions_use`, `cr_con_spread_direction`; the bought/sold split is also the row structure of `cr_tab_purchased_protection_row` / `cr_tab_sold_protection_row`.
- **No record treats a stated zero as non-use** (R-B3 v2): the denials family carries no amount slot at all; the one record whose source specimen carries a zero bought side (T28) grounds ACTIVE_YE on the sold book.
- **Lifecycle**: inception, holding, change (decrease), early exit, on-time exit, dedesignation, discontinuation, non-use, and consequences cells all carry forms. Four cells stand as named gaps (increase, activity-side decrease, novation/unwind verb forms, NONUSE absence) — §4.
- **Two inventory divergences flagged, not fixed** (entities are outside this lane's scope) — §5.

## 1. Mined-template dispositions (S6, `mined-templates-cr.md`)

Surface key: **P** = phrase-series (template record), **B** = both surfaces (the tagger also carries the population as bag-of-words sets; the array-side stock is the foundations'/arrays home, cross-referenced here, not authored in this scope).

| Item | Disposition | Survivor(s) | Surface |
|---|---|---|---|
| T1 bought CDS on bond holdings + event definition | carried consolidated (one passage decomposed into five records sharing provenance) | `cr_pos_bought_protection_bonds`, `cr_act_began_using`, `cr_prot_credit_event_definition`, `cr_prot_put_at_par`, `cr_tab_class_row` | P |
| T2 class-level credit-derivative hedge | carried literally | `cr_pos_class_level_position` | P |
| T3 issued CLN, contingent reduction | carried consolidated | `cr_pos_issued_cln_holding`, `cr_evt_no_credit_event_reduction` | P |
| T4 name-specific CDS reducing a credit book | carried consolidated | `cr_pos_book_reduction`, `cr_tab_rating_distribution_row` | P |
| T5 dealer product-line mention | carried consolidated — survivor scope: `templates/gen/` (menu/mention family; the four-class product-line conjunction is a gen-scope form, grounds nothing for CR) | gen scope | P |
| T6 loan-agreement "Credit Event" false friend | carried consolidated — survivor scope: `templates/falsepos/` (wrong-sense family; a borrowing event, not an ISDA credit event) | falsepos scope | B (tagger strict-tier exclusion) |
| T7 loan-assignment definitional reference | carried consolidated — survivor scope: `templates/falsepos/no-state/` (definitions/references family) | falsepos scope | P |
| T8 related-party transactions incl. CDS | carried literally | `cr_pos_related_party` (instrument list slot under the `multi-class-conjunction` pattern; the StateRecord's ListSlotProof obligation rides it) | P |
| T9 FSP FAS 133-1 seller-disclosure standards prose | carried consolidated — survivor scope: `templates/standards/` (pronouncement-as-subject per the membership test) | standards scope | P |
| T10 CDS in the OTC netting/collateral list | carried consolidated — survivor scope: `templates/shared/` (benign counterparty corroborator family; the CDS is a named member of the netting set and grounds nothing) | shared scope | B (`COUNTERPARTY_REGEX` family) |
| T11 investment-policy permission (R-B8) | carried consolidated — survivor scope: `templates/shared/policy.json` (permission prose grounds nothing; NU-5's home) | shared scope | P |
| T12 TRS referencing ABS, protection product | **dropped with reason**: no composition with a credit/ABS underlying stands in `entities/instruments/` — the sole TRS record is `equity_trs` (underlying equity), and a template whose instrument slot cannot resolve to the priced composition is not admitted. Named inventory gap, §5 | — | — |
| T13 impairment-sense "credit events" | split under the membership cascade, two records sharing provenance: the false-friend form to `templates/falsepos/` (wrong-sense); the clean ABS exposure statement carried here | `cr_ctx_abs_collateral_exposure` (+ falsepos scope) | P |
| T14 negated credit-contingent feature | carried literally | `cr_prot_contingent_feature_negated` (R-B15's family in negated form; grounds nothing, realizes MENTION) | P |
| T15 TRS on a foreign equity security | carried consolidated — survivor scope: `templates/eq/` (classing by underlying, R-B15's mirror: the composition is `equity_trs`) | eq scope | P |
| T16 canonical credit-derivative definition | carried literally | `cr_prot_definition` (definitional text under TERM_OF_ART spans: substitution would invent non-existent defined terms; the credit-event enumeration rides inside it — LACKS item 1 closed) | P |
| T17 per-class purpose prose | carried literally | `cr_act_purpose_modify` | P |
| T18 seller-of-protection tabular split | carried consolidated | `cr_tab_purchased_protection_row`, `cr_tab_sold_protection_row`, `cr_tab_max_potential_row`; prose-side holding `cr_pos_sold_protection` | P |
| T19 basket / index / single-name CDS | carried consolidated in part: `cr_pos_basket_holding`, `cr_con_valuation_change_split`. **Index leg dropped with reason**: no index-CDS composition stands in the inventory — CDX/iTraxx entities are context-role underlyings only, and the mined record's own method note attests CDX as a valuation benchmark, never a held position | survivors named; index leg dropped | P |
| T20 swap participations, bought and sold | carried consolidated | `cr_prot_participation_bought`, `cr_prot_participation_sold` (an IR-hosted instrument that grounds CR — the mirror image of the creditdq context forms) | P |
| T21 downgrade-trigger contingent collateral (creditdq) | carried consolidated — survivor scope: `templates/falsepos/modality/counterparty.json` (the cited-context trap form; the benign corroborator split is the shared family's) | falsepos scope | B (creditdq family) |
| T22 counterparty exposure net of CVA | carried consolidated — survivor scope: `templates/shared/valuation.json` (valuation context, grounds nothing) | shared scope | B (`COUNTERPARTY_REGEX` family) |
| T23 ASU 2010-11 embedded-credit scope prose | carried consolidated — survivor scope: `templates/standards/` (pronouncement-as-subject; the R-B7 bifurcation gate in its credit-specific form) | standards scope | P |
| T24 CDS as litigation subject | carried consolidated — survivor scope: `templates/contexts/proceedings.json` (legal-proceedings mention; grounds nothing) | contexts scope | P |
| T25 CDS mechanics paragraph, both directions | carried consolidated | `cr_prot_mechanics`, `cr_prot_both_directions_use`, `cr_evt_credit_event_settlement_bought`, `cr_evt_credit_event_settlement_sold` | P |
| T26 spread-direction sensitivity pairing | carried literally | `cr_con_spread_direction` (direction recoverable only from the pairing; both legs carried in one record so the pairing cannot be split apart) | P |
| T27 insured credit derivatives (guaranty form) | carried consolidated | `cr_prot_insured_max_payments`, `cr_pos_insured_holding` | P |
| T28 modern seller disclosure, bought side at zero | carried consolidated | `cr_prot_seller_max_payments_prose`, `cr_pos_sold_protection` (the record grounds on the sold book; the zero bought amount is a state fill, never a non-use read — R-B3 v2) | P |
| T29 CVA in the valuation-policy block | carried consolidated — survivor scope: `templates/shared/valuation.json` | shared scope | B (`COUNTERPARTY_REGEX` family) |
| T30 TRS on deferred-compensation equity liabilities | carried consolidated — survivor scope: `templates/eq/` (composition `equity_trs`) | eq scope | P |
| T31 glossary definitions | carried consolidated — survivor scope: `templates/falsepos/no-state/definitions.json` (glossary mass names instruments and claims no position; distinct from T16's in-note definition paragraph, which is the protection family's mechanics statement) | falsepos scope | P |
| T32 CECL-era "credit event" (allowance sense) | carried consolidated — survivor scope: `templates/falsepos/` (wrong-sense family, offsetting-era form) | falsepos scope | P |

Mined LACKS list closure: item 1 (credit-event enumeration) → T1/T16/T25 records; item 2 (basket/index) → basket carried, index dropped with reason; item 3 (seller tabular split) → tables family; item 4 (insured form) → protection family; item 5 (participations) → protection family; item 6 (credit-contingent forms) → `cr_pos_credit_contingent` + `cr_prot_contingent_feature_negated`; items 7–8 (loan-agreement and CECL false friends) → falsepos scope; item 9 (related-party) → positions; item 10 (TRS by underlying) → eq scope for the equity legs, T12 dropped with reason; item 11 (credit standards prose) → standards scope; item 12 (litigation mention) → contexts scope.

## 2. Records built from the register, tagger, and lane inventories (non-mined)

| Record(s) | Source | Note |
|---|---|---|
| `cr_pos_not_designated` | S8 R-B6 | the not-designated **state** lives in positions; it can never realize DEDESIGNATE (validator-enforced family split) |
| `cr_pos_designated_cash_flow` | S6 T1 + S9 lane 14 | the designated counterpart holding |
| `cr_dd_event_form`, `cr_dd_forecast_no_longer_probable` | S9 lane 14 (22-leaf event-form inventory) | event forms only, eras fas133+ (designation language) |
| `cr_dd_pre2001_substance` | S8 R-B6 / census §3 | the attested pre-2001 shape: substance, not the FAS 133 term of art |
| `cr_evt_discontinued_hedge_accounting` | S4 verb_core (M18) | "discontinued hedge accounting" contiguous construction; DISCONTINUE, not DEDESIGNATE |
| `cr_evt_terminated_early`, `cr_evt_matured_on_time` | S4 verb_core + S9 lane 10 | exit legs; the EXITED_YE state's none-at-anchor attestation is a separate plan component, per the EXIT semantics in `intents/actions.json` |
| `cr_den_do_not_hedge_credit_risk` | S4 `CR_DO_NOT_MITIGATE_REGEX` | NONUSE:denial; surface **B** (the do-not-mitigate set is also a bag-of-words carrier) |
| `cr_den_does_not_use_credit_derivatives` | S9 lane 11 NU-1 | NONUSE:denial, express form |
| `cr_den_none_outstanding` | S9 lane 11 NU-2 | NONUSE:did_not_hold; **instrument-scoped** per lane 11's ambiguity A2 — the record's instrument slot carries the scope, so a class-level INACTIVE read requires the slot's composition to be the class's whole book, a composer-side condition named here |
| `cr_den_did_not_hold_during_year` | S4 verb_core did-not-hold apparatus | NONUSE:did_not_hold, period form |
| `cr_den_not_authorized` | S8 R-B8 (tagger side) | NONUSE:denial — the not-authorized subform |
| `cr_den_trading_denial` | S4 stance apparatus | NONUSE:denial — the class instance of the trading-denial form (its stance-axis home is `shared/stance.json`) |
| `cr_con_aoci_live_deferral` | S8 R-D2 | AOCI corroborates present use only for a live hedge — grounds ACTIVE_YE |
| `cr_con_aoci_residue` | S8 R-D2 v2 | the residue signature (reclassification runoff, no position at the anchor) — grounds EXITED_YE; distinguished from NU-2 by the reclassification leg it carries |
| `cr_con_reclass_to_earnings` | S8 R-D2 | live-hedge reclassification as the hedged transaction affects earnings |
| `cr_ctx_loan_book_exposure`, `cr_ctx_customer_credit_exposure` | S4 cr_regex context sets | credit in its risk roles (lending book, customer receivables), no position claimed; surface **B** |
| `cr_ctx_counterparty_exposure` | S4 `COUNTERPARTY_REGEX` | counterparty credit exposure as context; the corroboration **fact** is recorded by the composer on the StateRecord — this record is the prose, not the ground |

## 3. Authoring conventions (deliberate, stated for the fan-in reviewer)

- **Verbs**: a verb in the paradigm inventory is always a paradigm slot (`enter`, `hold`, `use`, `purchase`, `issue`, `terminate`, `settle`, `designate`, `dedesignate`, `discontinue`, `reclassify`, the negation apparatus). A verb outside the inventory (hedge, writes, allows, began, sold, assumed) rides inside an ATTESTED_ONLY fixed span cited to its mined/tagger source — never invented, never silently fixed. Paradigm slots pin `filters.form` where the skeleton's grammar fixes the inflection for every subject (past-tense narrative, gerund after "began", base after negation/modals); present-tense subject-agreeing slots (`hold`, `use` in statement position) leave the form unpinned — agreement is the engine's.
- **Fixity**: fixed spans are declared per segment in order; definitional and disclosure vocabulary rides TERM_OF_ART (the credit-event enumeration, purchased/sold protection, the FAS 161 maximum-payments measure, "credit derivatives" as the class noun); attested mined phrasing rides ATTESTED_ONLY with its `mined:T<n>` citation; GRAMMAR_FRAME spans carry function words and punctuation only.
- **Era variants live in the family file**, never in era folders: era-scoped records (designation language fas133+, seller-disclosure forms fas161+, the insured guaranty form offsetting-only, the pre-2001 dedesignation substance form) carry their era ranges on the record.
- **Subjects** are always the `subjects` array slot. Two mined forms name a subsidiary subject (T2, T3); no subsidiary state field exists on the composer-state schema, so the subject slot carries them — named here as a step-5 seam, not papered over in the data.
- **Table rows** (`tables.json`) are row-family records: label + the notional cell slot. Remaining cells (fair value, maturity) are the table engine's cell machinery at step 5; the row records carry the class's row vocabulary, which is this family's office.

## 4. Lifecycle completeness (CR × stage)

| Stage | Home | Forms |
|---|---|---|
| Inception | activity | `cr_act_began_using`, `cr_act_purpose_modify` |
| Holding | positions | 12 records incl. designated / not-designated states, bought / sold protection, basket, insured, issued CLN, credit-contingent, related-party |
| Change — decrease | positions | `cr_pos_book_reduction` (realizes DECREASE) |
| Change — increase | — | **named gap**: no CR increase-in-period construction is attested in the mined record or the tagger's CR sets; the class's attested change direction is the T4 reduction. Not manufactured. |
| Change (activity family) — decrease | — | **named gap**: the attested reduction form (T4) is a positions statement (the book at the anchor, after reduction); an activity-family decrease sentence is not separately attested |
| Exit — early | events | `cr_evt_terminated_early`, `cr_evt_credit_event_settlement_bought`, `cr_evt_credit_event_settlement_sold` |
| Exit — early, novation/unwind verb forms | — | **named gap**: no CR novation or unwind construction is attested in the sources (the termination builders carry `terminate` only); not borrowed cross-class without attestation |
| Exit — on-time | events | `cr_evt_matured_on_time`; exercise-at-term does not exist for credit contracts (no exercise leg in the class) — the on-time exits are maturity and credit-event settlement, both carried |
| Dedesignation | dedesignation | `cr_dd_event_form`, `cr_dd_forecast_no_longer_probable`, `cr_dd_pre2001_substance` |
| Discontinuation | events | `cr_evt_discontinued_hedge_accounting` |
| Non-use | denials | did_not_hold ×2, denial ×4; **absence — named gap by construction**: absence is realized by omission (the composer draws no CR leg and the StateRecord proves the class unspoken-of); any prose record claiming absence would be a did-not-hold or denial form, which is exactly Intent 6's distinction. NU-4/NU-5 (potential-only, permission/programme) are not denials-family forms — their homes are `shared/programme.json` and `shared/policy.json` |
| Consequences | consequences | AOCI live / residue split (R-D2), reclassification, valuation-change split, spread-direction pairing |
| Risk context | context | loan book, counterparty, customer receivables, ABS collateral — no position claimed in any |

## 5. Inventory divergences flagged for the foundations home (not fixed here)

1. **`credit_linked_note` eras**: `entities/instruments/cr.json` carries eras fas133+ for the CLN composition, but its mined attestation (T3) is FY1996/FY1997 — pre2001. The template records (`cr_pos_issued_cln_holding`, `cr_evt_no_credit_event_reduction`) follow the mined attestation and include pre2001; the composition record's era set should be widened at its home or the divergence stands as a render-time refusal for pre2001 CLN draws.
2. **`cds_basket_ftd` eras**: the composition carries fas133+, but the only mined attestation of first-to-default forms in the record is T19 (FY2010, fas161). The template records are scoped fas161+ on the attestation; the composition's fas133 claim is unevidenced in S6 as filed.
3. **No credit/ABS-underlying TRS composition** exists (see T12): if the inventory gains one by attestation, T12's protection-product construction is the template owed.
4. **No index-CDS composition** exists (see T19): CDX/iTraxx stand as context-role underlyings only, per the mined record's benchmark finding.
