# Step 6 — EQ top-up dispositions (the `w_emb.py` residual)

Scope: the residual named in `census/step4-eq-dispositions.md` — the alt's `w_emb.py` warrant/embedded generator families, which the step-4 EQ lane dispositioned only through the mined record because the source was unreachable from its seat. This pass read the source first-hand: the acct-cik tree's `main/old/bert/template/w_emb.py` on local-main (acct-cik HEAD lineage, S3), reached read-only over the venue forwarder and read in full (1,200 lines). Census basis: the mined record's EQ forms (T1–T20) and the standing `templates/eq/` stock at base `4b10c309f` (48 records).

**Result: the residual is not empty.** Of the alt's 47 component lists, 16 were not carried in any form by the mined record or the standing stock and are carried here as **12 new EQ template records**; 10 lists were already carried in substance and are consolidated against named survivors; 21 lists route to their owning scopes; the 11 full-disclosure sequence generators are compositions of dispositioned legs (no sequence-level records, per the census's S3 rule: decompose the outputs, never import the expanders); the expander machinery is dropped as machinery. Dropped forms: **0**.

## Records added (12) — EQ stock 48 → 60

| Record | Family | Grounds | Eras | w_emb source lists |
|---|---|---|---|---|
| `eq-act-warrant-liability-issuance` | activity | ACTIVE_YE | fas133, fas161, offsetting_asu | warrant_issuance_actions × warrant_issuance_connectors × warrant_classification_reasons |
| `eq-pos-warrant-liability-fv` | positions | ACTIVE_YE | fas133, fas161, offsetting_asu | warrant_fv_determination × warrant_fv_timing |
| `eq-pos-warrant-liability-down-round` | positions | ACTIVE_YE | fas161 | down_round_features |
| `eq-iss-embedded-identified` | issuer | eq.issuer | fas133, fas161, offsetting_asu | embedded_identification |
| `eq-iss-embedded-types` | issuer | eq.issuer | fas133, fas161, offsetting_asu | embedded_type_descriptions |
| `eq-iss-convertible-bifurcation` | issuer | eq.issuer | fas133, fas161, offsetting_asu | convertible_debt_issuance × convertible_bifurcation_outcome |
| `eq-iss-embedded-fv` | issuer | eq.issuer | fas133, fas161, offsetting_asu | embedded_fv_measurement × embedded_fv_timing |
| `eq-iss-embedded-fv-change` | issuer | eq.issuer | fas133, fas161, offsetting_asu | embedded_fv_change_recognition |
| `eq-iss-embedded-settled` | issuer | eq.issuer | fas133, fas161, offsetting_asu | settlement_phrases (+ convertible_redemption_patterns consolidated) |
| `eq-iss-embedded-past-settled` | issuer | eq.issuer | fas133, fas161, offsetting_asu | embedded_past_patterns (+ exit forms of emb_no_longer_outstanding) |
| `eq-evt-warrant-liability-past` | events | EXITED_YE | fas133, fas161, offsetting_asu | warrant_past_patterns (+ elimination_phrases) |
| `eq-evt-warrant-liability-extinguished` | events | EXITED_YE | fas133, fas161, offsetting_asu | warrant_extinguishment_patterns (+ extinguishment_phrases) |

Grounds discipline, applied literally:

- **Liability-classified freestanding warrants are positions** (R-B2 v2; the step-4 lane's T16/T20 line): their issuance lands in `activity` (ACTIVE_YE, INITIATE), their fair-value and down-round classification forms in `positions` (ACTIVE_YE), their past/extinguishment forms in `events` (EXITED_YE). None of them sits in `issuer`.
- **Own-issued embedded features are issuer-side** under the R-B7 carve-out (the T10/T15 line): identification, type, bifurcation-at-issuance, fair-value, fair-value-change, settlement, and past-settlement legs all carry `grounds: "eq.issuer"` in the `issuer` family — including the EXIT legs, per the T5 precedent (`eq-iss-prides-settlement`). No issuer record realizes a position state and no position record carries an embedded form; the families do not cross.
- **Stated zero never joins the non-use forms** (R-B3 v2): w_emb's zero wordings ("was reduced to zero upon warrant exercises", "resulting in zero derivative liability balances", "with no remaining warrant liabilities") are exit legs of positions that existed, and are carried only inside the events/issuer-exit records above. No denials record was added or touched.

Era calls, named: the generic warrant-liability forms run fas133+ (the EITF 00-19 / SFAS 133 liability-classification regime); the embedded forms run fas133+ (the SFAS 133 bifurcation regime); the **down-round record is fas161 only** — the defeating-provision prose is the EITF 07-5 window, and ASU 2017-11 removes the down-round feature's defeating effect, so an offsetting_asu variant would misstate the classification.

Form notes: every fixed span carries a reason from the closed set with a resolving citation (`specimen:w-emb-*` for the alt's attested wording, `rule:R-B2`/`rule:R-B7` for the classification and bifurcation terms of art, `tagger:valuation-models` for the Black-Scholes span per the T12 precedent). Five spans were re-formed at validation under the license rule (instrument/verb forms are licensed only by SPECIMEN_LITERAL or TERM_OF_ART): the elimination span carries SPECIMEN_LITERAL; "embedded derivatives" stands as its own TERM_OF_ART span under R-B7 in three records; "settled" in the extinguishment record is a paradigm slot (`settle:transaction`), not a fixed span. No automated regex-stripping was used anywhere; every carried form was hand-decomposed from the source lists above.

## Carried consolidated (10 lists — survivor named)

| w_emb list | Survivor |
|---|---|
| warrant_classification_reasons | `eq-pos-warrant-liability-fixed-for-fixed` (T16) and `eq-pos-warrant-liability-change-of-control` (T20) carry the provision-specific reasons; the generic ASC 815 / ASC 815-40 reason wording rides the classification sentence of the new `eq-act-warrant-liability-issuance` |
| warrant_liability_reasons | T16/T20 records — the not-indexed and potential-cash-settlement reasons are their substance |
| warrant_remeasurement | `eq-con-fv-earnings` (standing; T20's remeasurement clause) — the six alt variants differ in cadence and earnings-location fills only |
| ccr_bifurcation_required | `eq-iss-bcf-bifurcated` (T15) for the attested EQ host; the new `eq-iss-embedded-identified` carries the bifurcation-required conclusion for the generic own-issued host |
| elimination_phrases | legs of the new `eq-evt-warrant-liability-past` — exit-state wording (EXITED_YE), never a denial form |
| extinguishment_phrases | fills of the new `eq-evt-warrant-liability-extinguished` |
| convertible_redemption_patterns | the new `eq-iss-embedded-settled` — host conversion/redemption with embedded derecognition is one construction; the induced-conversion form is a manner modifier of it, not a separate record |
| emb_no_longer_outstanding (exit forms) | closing legs of the new `eq-iss-embedded-past-settled` (the settled/converted/matured wordings) |
| gain_loss_indicators | the fixed "gain or loss" span in `eq-iss-embedded-fv-change` and `eq-iss-embedded-settled` (the standing form for the alternation; IR consequences precedent) |
| change_directions | the comparative timing variants of `eq-iss-embedded-fv` |

## Routed to owning scope (21 lists — scope named)

| w_emb list | Owning scope |
|---|---|
| time_periods | shared/time (time forms and opener fills) |
| valuation_models | foundations array stock (already the citation home — `tagger:valuation-models` — in standing records) |
| fv_change_locations | foundations array stock (earnings-location fills; the attested location form stands in `eq-con-fv-earnings`) |
| valuation_assumptions | shared/valuation |
| assessment_verbs | foundations paradigm stock (verb fills) |
| warrant_events | foundations array stock (financing-event fills); the debt-financing fill is realized in `eq-act-warrant-liability-issuance` |
| earnout_recording, earnout_settlement_terms, earnout_settlement_phrases, earnout_past_patterns | **gen** — contingent consideration's underlying is acquisition performance, which is no risk class; classless derivative-liability forms home in gen (R-B15, classing by underlying) |
| host_contracts | foundations entity/array stock (host fills); the EQ-attested hosts (convertible debt instruments, convertible notes) are realized as TERM_OF_ART spans in the new embedded records; the convertible-hedge hosts are T14's overlay vocabulary |
| embedded_types | cross-class fills: foreign-currency-linked → fx, commodity escalation → cp, interest-rate reset → ir; the EQ types (conversion / contingent conversion features) are carried as the fixed type span in `eq-iss-embedded-types` |
| ccr_bifurcation_not_required | falsepos/no-state — a clearly-and-closely-related conclusion grounds no state |
| ccr_assessment_neutral | falsepos/no-state — assessment mention with no conclusion and no state |
| embedded_fx_identification | **fx** (R-B15: the underlying is the exchange rate) |
| embedded_valuation_method | shared/valuation |
| expiration_exercise | foundations paradigm/array stock (exit-verb fills; the attested forms stand in the events records) |
| embedded_past_actions | foundations paradigm/array stock (exit-action fills) |
| convertible_redemption_actions | foundations paradigm/array stock (redemption-action fills) |
| emb_no_longer_outstanding (absence forms) | gen denials — "No amounts related to embedded derivatives are recorded…" and "does not have any contracts requiring bifurcation…" are classless absence statements over the embedded family, not EQ non-use (embedded features are not EQ instruments) |
| deriv_liability_general | **gen** (classless derivative-liability general forms), except: the fair-value-hierarchy table lead-in form → tables; the valuation-judgment form ("management judgment and pricing inputs from observable and unobservable markets") → shared/valuation |
| additional_standalone | standards — SFAS 155 adoption and fair-value-option election forms are pronouncement-conditioned and phase-carrying |

## Sequences and machinery

- The 11 full-disclosure generators (warrant, embedded, convertible, warrant-historical, earnout, embedded-FX, embedded-types, embedded-valuation, settlement, earnout-historical, convertible-redemption) are **compositions of the legs dispositioned above**, realized by the step-5 composer over the leg records; no sequence-level records were authored, per the census's S3 disposition (decompose the outputs, never import the expanders). The earnout and embedded-FX sequences compose legs routed to gen and fx respectively.
- **Dropped with reason:** the generation machinery — `placeholder_map`'s ten empty slots (`{term_result}`, `{frequency}`, `{termination_verb}`, `{comparison}`, `{trend}`, `{purpose}`, `{no_replacement}`, `{dedesignation_action}`, `{state}`, `{pay_result}`), `_expand_pattern`, and `run_parallel_generation`. Machinery, not forms; the S3 disposition bars importing the expanders. No prose form in w_emb.py was dropped.

## Validation

Package loaders load all 554 templates (EQ: 60, including the 12 new records); `validate_all()` over the whole worktree tree returns **zero findings**. No venue gate, per the lane brief — the step-6 union gates at fan-in.
