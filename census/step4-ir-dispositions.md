# Step 4 — IR template lane: per-item dispositions

Scope: `generator2/data/templates/ir/` on `gen2/step4-ir`, over foundations
HEAD `676141804`. **55 records authored**: positions 20, activity 5,
events 6, dedesignation 3, denials 5, consequences 6, tables 6, context 4.
Validation: package loaders load all 55; `validate_all()` over the whole
tree returns **zero findings** (first pass returned 6 fixity findings —
bare "derivatives" is an instrument surface form; the paradigm forms
"issue" / "using" / "designated" and the subject form "us" (inside "US
dollar") stood in fixed spans — all cured by re-slotting or restructuring;
no fixed span in the final tree carries an instrument name, a subject
form, or a conjugated verb outside its reason's license).

Disposition key: **carried literally** (one record, construction intact) ·
**carried consolidated** (split or merged, survivors named) · **dropped**
(reason stated). Surface key: **phrase** = phrase-series (template)
surface; **both** = the population is also scored bag-of-words from the
S4 list data in its source home (this lane authors no arrays — kind
boundary; the array surface is not re-authored here).

## Mined record (S6, `census/mined-templates-ir.md`) — all 20 items

| Item | Disposition | Survivor(s) | Surface |
|---|---|---|---|
| T1 express non-use, quantified balances (pre2001) | carried literally | denials `den_express_nonuse` (balances adjacency carried in-record) | phrase |
| T2 cap as "interest rate protection" + facility pricing (pre2001) | carried consolidated — split by the membership rule | context `ctx_facility_pricing` (pricing lead, no position) + positions `pos_protection_ceiling` (cap via `position_form` slot) | phrase |
| T3 pay-fixed swap conversion (pre2001) | carried literally | positions `pos_pay_fixed_conversion`; its expiry-dating tail also generalizes to events `evt_matured_on_time` | phrase |
| T4 two-way debt mix + basis swap (pre2001) | carried consolidated — split | positions `pos_two_way_mix_policy` + `pos_basis_swap_conversion` | phrase |
| T5 accrual accounting + summary table (pre2001) | carried consolidated — split | positions `pos_accrual_accounting` + tables `tab_swaps_summary_pre133` | phrase |
| T6 SFAS 119 WA-rate table + foreign-curve collar (pre2001) | carried consolidated — split | tables `tab_wa_rates_119` (lead-in built to the era's summary form; the specimen carries no lead-in prose) + positions `pos_foreign_curve_collar` (see gap 1) | phrase |
| T7 SFAS 133 adoption, no transition adjustment (fas133) | **dropped from this scope** — pronouncement-as-subject prose homes in `templates/standards/fas133.json` (standards lane) under the membership test; its programme tail homes in `shared/programme.json` (shared lane). Not an IR class-family form. | — | phrase (in its own homes) |
| T8 CF-hedge OCI mechanics + cross-class split (fas133) | carried consolidated — split | positions `pos_cf_hedge_designated` (IR leg) + consequences `cons_oci_mechanics`; the CP leg is the CP lane's record — the split itself is the `cross-class-split` pattern in intents | phrase |
| T9 terms-and-fair-values table (fas133) | carried literally | tables `tab_terms_fair_values_133` | phrase |
| T10 treasury-lock menu + no-trading tail (fas133) | carried consolidated — split | positions `pos_menu_programme` (MENU subfamily, M19; permission form under R-B8 — `grounds: none`, realizes MENTION, filed in positions per the plan tree) + denials `den_trading_denial` | both |
| T11 AOCI non-occurrence reclassification + portfolio range (fas133) | carried consolidated — split | consequences `cons_reclass_nonoccurrence` + positions `pos_portfolio_designated_range` (the two-class designation sentence's IR leg; FX leg is the FX lane's) | phrase |
| T12 FAS 161 location/FV table, designated split (fas161) | carried literally | tables `tab_location_fv_161` | phrase |
| T13 FV hedge of issued notes + pay-fixed swaps (fas161) | carried consolidated — split (two hedge types, distinct semantics) | positions `pos_fv_hedge_issued_notes` + `pos_pay_fixed_counterparty` | phrase |
| T14 bank customer-accommodation swaps (fas161) | carried consolidated — split | positions `pos_bank_accommodation` + consequences `cons_nondesignated_earnings` (earnings tail, shared with T15) | phrase |
| T15 non-designated IR swap + CCIRS pair (fas161) | carried consolidated — split | positions `pos_nondesignated_pair_ccirs` (CCIRS double-grounding declared on the entity record, R-B1 v3) + `cons_nondesignated_earnings` | phrase |
| T16 per-swap detail table (fas161) | carried literally | tables `tab_per_swap_detail_161`; its no-trading tail rides `den_trading_denial` (shared with T10) | phrase |
| T17 gross/not-offset presentation (offsetting) | carried literally | tables `tab_offsetting_gross` (IR lock-commitment line rides the `rate_lock_commitment` composition) | phrase |
| T18 forward-starting swaps, settled at issuance (offsetting) | carried consolidated — three-way split along the lifecycle | activity `act_forward_starting_entry` (inception) + events `evt_forward_settled_issuance` (on-time exit) + consequences `cons_settlement_amortization` | phrase |
| T19 layered percentage-of-notional swaps (offsetting) | carried consolidated — split | activity `act_increase_layered` + positions `pos_layered_coverage` (effectiveness conclusion rides the positions record) | phrase |
| T20 early settlement, retrospective (offsetting) | carried consolidated — split | events `evt_early_settlement_swap` + consequences `cons_aoci_after_dedesignation` (OCI-reclassification tail, consolidated with the R-D2 residue form) | phrase |

## Other sources of record

| Source item | Disposition | Survivor / reason |
|---|---|---|
| S1 old2 `ir_data.py` swap/cap core (T3/T9 HAS-PARTIAL stock) | carried | `pos_pay_fixed_conversion`, `act_cap_purchase` |
| S1 old2 floor composition | carried | positions `pos_floor_holding` |
| S1 old2 swaption composition | carried | positions `pos_swaption_holding` |
| S1 old2 `DebtMix` / `DebtContextSentence` exposure side | carried | context `ctx_mix_exposure`; its non-use adjacency also feeds `den_absence_mix` |
| S1 old2 policy manufacture path (defect D1: policy prose producing exposure) | **dropped** — a defect, not a form; the state record replaces the truth channel (census S1) | — |
| S4 tagger `TREASURY_RATE_LOCK` (28 forms) | carried | positions `pos_treasury_lock_held` (entry rides the generalized `act_enter_during_year`) |
| S4 tagger `IR_CONTEXT_TERMS` / context sets | carried | context `ctx_benchmark_pricing`, `ctx_refinancing_exposure` |
| S4 tagger verb apparatus, termination builders | carried | activity `act_decrease_partial_termination`, events `evt_unwind_novation` |
| S4 tagger `BENCHMARK_RATES` | carried as entity data (foundations stock, not re-authored) — consumed here as the `rates` entity slot; era gating rides the underlyings' `live_eras` (LIBOR fills die after fas161, SOFR from offsetting) | — |
| S5 `CATEGORY_EXTRAS["IR"]`: "treasury lock contracts" | carried as data (census S5) | `pos_treasury_lock_held` |
| S5 `CATEGORY_EXTRAS["IR"]`: "basis swap" | carried as data | `pos_basis_swap_conversion` |
| S5 `CATEGORY_EXTRAS["IR"]`: "interest rate put optio" | **dropped** — source-side truncated literal, census §2 exclusion 1; no attested IR put carrier exists in the sources (see gap 5) | — |
| S9 lane 11 nonuse construction inventory (absence / did-not-hold builders) | carried | denials `den_did_not_hold`, `den_absence_mix` |
| S9 lane 14 designation event-form inventory (22 leaves) | carried | dedesignation `ded_event_form`, `ded_event_objective_change`, `ded_event_partial` (event forms only, R-B6) |
| S9 / matrix M17 entry-verb constructions | carried | activity `act_enter_during_year` (instrument slot class-filtered to IR — covers inception for every IR composition, incl. locks and FRAs) |
| S3 alt `bert/template/hedges.py` termination family (outputs only, never the expanders) | carried | events `evt_early_termination` |
| S10 / matrix M18 discontinuation construction | carried | events `evt_discontinuation` (realizes DISCONTINUE, in events per the plan tree) |
| Register R-B1 v3 (CCIRS double-grounding) | carried as contract | `pos_nondesignated_pair_ccirs`; the double-grounding itself is declared on the cross-class entity record |
| Register R-B6 (not designated ≠ dedesignated) | carried as contract | not-designated state lives in positions (`pos_nondesignated_pair_ccirs`, `pos_nondesignated_holding`); dedesignation family carries event forms only |
| Register R-B3 v2 (stated zero is not non-use) | carried as contract | no denials record treats a stated zero as a NONUSE leg; zero-quantity forms are quantity forms and are not authored in this scope |
| Register R-B8 (permission is not use) | carried | denials `den_not_authorized`; menu form `pos_menu_programme` grounds nothing |
| Register R-D2 v2 (AOCI residue) | carried | consequences `cons_aoci_after_dedesignation` |
| Census §3 tail-true: FRA | carried | positions `pos_fra_holding` |
| Census §3 tail-true: mortgage-pipeline rate-lock commitments as live positions | carried | positions `pos_rate_lock_commitments` (distinct from the pipeline FP family, which is the falsepos lane's) |
| Census §3 tail-true: forward-starting swap | carried | `act_forward_starting_entry` + `evt_forward_settled_issuance` (attested compound cell on `interest_rate_swap`) |
| Census §3: interest rate spread | carried as a composition **context value only, never a record** — the conversion prose in `pos_pay_fixed_conversion` / `pos_pay_fixed_counterparty` is its carrier; excluded as an instrument per census §3 nonsense class 2 | — |

## Lifecycle completeness — IR (class × stage)

| Stage | Forms | State |
|---|---|---|
| Inception (activity) | `act_enter_during_year` (all eras), `act_forward_starting_entry`, `act_cap_purchase` | covered |
| Holding (positions) | 20 records, all four eras (era-ranged variants in-family: accrual form pre2001-only; designated forms fas133+; menu fas133+) | covered |
| Change (activity) | `act_increase_layered` (offsetting), `act_decrease_partial_termination` (fas133+) | covered fas133+; **pre2001 named gap 3** |
| Exit early (events) | `evt_early_settlement_swap`, `evt_early_termination`, `evt_unwind_novation` | covered fas133+; **pre2001 named gap 4** |
| Exit on-time (events) | `evt_matured_on_time` (all eras), `evt_forward_settled_issuance` | covered |
| Dedesignation (events family) | `ded_event_form`, `ded_event_objective_change`, `ded_event_partial` (fas133+) | covered fas133+; **pre2001 named gap 2** |
| Discontinuation (events) | `evt_discontinuation` (fas133+; no designation language exists pre-2001 by construction) | covered |

## Named gaps (fan-in items)

1. **Entities — no IR collar composition.** `entities/instruments/ir.json`
   carries no collar record, so `pos_foreign_curve_collar`'s instrument
   and `position_form` slots name `interest_rate_collar` with no entity
   record behind them yet. Slot-resolution passes (set-level); step 5's
   inventory resolution will refuse until the entities lane adds the
   record. Attestation stands: old2 `ir_data.py` carries the collar
   composition (mined T6, PARTIAL) and the T6 specimen attests the form.
2. **Dedesignation × pre2001.** R-B6 attests pre-2001 dedesignation
   substance forms exist; no specimen wording for them stands in the
   records readable from this lane. No record authored rather than
   inventing unattested prose.
3. **Change × pre2001.** No attested amendment/increase form in the
   mined set for the accrual era (old2 notionals are whole draws).
4. **Early exit × pre2001.** The mined set's accrual-era forms are
   holding forms (T5); an accrual-era early-termination prose form is
   unattested in the records read. `evt_early_termination` is fas133+
   because its earnings-recognition tail is a post-133 shape.
5. **IR put forms.** The only source literal is census §2's excluded
   truncated "interest rate put optio" (source-side damage). No record
   authored; the exclusion is the disposition, not a silent drop.
6. **Table headers for the SFAS 119 row family.** Foundations
   `headers_positions` carries no weighted-average-rate header set;
   `tab_wa_rates_119`'s row family is authored, its header vocabulary
   is an arrays/tables fan-in item.
7. **Entities observation.** The `interest_rate_swap` forward-starting
   compound cell carries era `fas133` while its mined attestation (T18)
   is a FY2019 specimen; this lane's records cite the mined attestation
   across fas133–offsetting_asu. The cell's era field is the entities
   lane's to reconcile.

## Read limits

The old2 source tree (the acct-cik clone) is not readable from
this VM — it lives on local-main. Old2 items above were taken from the
program's reviewed records (the mined record's HAS/PARTIAL/LACKS
verdicts, the matrix's Intent 4 inventory, census S1's disposition),
never from the disowned build. Every old2-sourced record cites the
record that carries the form; a first-hand old2 read is a fan-in
verification option, not a blocker for this stock.
