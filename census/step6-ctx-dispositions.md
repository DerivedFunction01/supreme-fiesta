# Step 6 — CONTEXTS top-up lane: dispositions

Scope: the step-4 contexts lane's two named gaps — (1) the alt's
`bert/template/other.py` prose families, unread at step 4 when its venue
SSH route dropped mid-pass, now read first-hand over the venue forwarder
from the acct-cik clone on local-main (`main/old/bert/template/other.py`,
3,309 lines, ~2,800 list items); (2) old2's court-name components from
`defs/legal_data.py`, read first-hand the same way.

**Result: 132 records added** — business 6 → 83 (+77), statements
5 → 29 (+24), benefits 5 → 11 (+6), compensation 5 → 25 (+20),
competitors 4 → 9 (+5); contexts total 69 → 201. Every new record is in
the step-4 contexts form (category `contexts`, `grounds: none`,
`realizes: ["MENTION"]`, typed slots, fixed spans reasoned from the
closed set, era ranges per record, provenance source S3 naming the alt
family). Surface is `phrase` throughout: these populations' bag-of-words
surface is the tagger's non-financial battery (falsepos scope), not a
contexts array.

**Arrays scope exception, named:** `arrays/context-fills.json` is new —
26 arrays, 894 fill entries — because the carried records slot these
fill lists and no other lane owns a contexts fill file (precedent: the
step-4 tables lane's header-arrays extension). Entries are the source
lists verbatim by reviewed extraction, with three named exceptions: one
placeholder-bearing entry dropped (`equity_reasons`: "the public
offering completed in {month} {year}" — array entries carrying
placeholders are refused at load), one exact duplicate dropped
(`accrued_reasons`: "accrued asset retirement obligations" twice), and
12 clause-shaped `vesting_periods` entries dropped (full-clause
variants — "over a period of four years, with 25% vesting on each
anniversary…" — are sentence fragments, not fills for the carried form;
the 13 short forms carry the array).

**Validation (smoke pre-check, plain python3 over the worktree tree):**
all loaders load (674 template records tree-wide, 46 arrays);
`validate.validate_all()` returns **zero findings over the whole data
tree**. No venue gate (the step-6 union gates once at fan-in, per the
lane brief).

**Dual-surface key:** as step 4 — `both` = a tagger battery detects the
population bag-of-words and the templates realize it as phrase series;
`phrase` = phrase-series only. All top-up records are `phrase` (see the
scope note above).

## The court-name gap — no clean entities home exists

Population: the alt's `courts` (39 full court names) and old2
`legal_data.py`'s components — `court_templates` (7 structural
families), `federal_districts` (6), `federal_circuits` (13),
`state_court_types` (4), `states_and_counties` (50 pairs) — plus the
allegation components (`legal_subjects` 26, `legal_actions` 17,
`legal_areas` 8, `legal_verbs` 10; the alt's composed `allegations` 40
and `case_types` 25).

**Finding: the components are not homed, and are not forced into
templates.** The entities loaders are a closed set: `institutions.json`
and `pronouncements.json` load by name; `underlyings/`, `instruments/`,
and `companies/` walk by stem for their own kinds; and
`entity_set_names()` — the entity sets a template slot may resolve
against — is exactly {underlyings stems, instruments, institutions,
pronouncements}. A new `entities/courts.json` would be loaded by
nothing and resolvable by no slot: dead data of the caller-less kind.
Folding courts into `institutions.json` contradicts that file's loader
scope (exchanges, clearing venues, counterparties) and would put court
names in the institutions draw pool class records slot against. The
(state, county) pairs also have no field on `EntityRecord` — the
established form cannot carry the pair structure. A courts home wants
a foundations change (a walked entity directory or an
`entity_set_names` addition), outside this lane's data scope; the gap
stands named here in that form.

No coverage is lost by the naming: the litigation population itself is
carried by the standing proceedings records (step 4, from old2's port
of this same stock), and a representative attested court name rides
inside `proc_derivative_action_notice` under SPECIMEN_LITERAL. The
composed allegation/case-type fills (`allegations`, `case_types`, and
the legal_* components) are carried consolidated with that population —
the proceedings records carry their substance in fixed spans; the
component lists stand named here as the unhomed vocabulary behind
them.

## Per-family dispositions — alt `bert/template/other.py`

Dispositions are per source list. "Carried literally" = the item
stands as (or inside) a named new record in its attested form,
placeholders re-expressed onto the tree's slot vocabulary (subjects,
self-reference, anchor/fiscal-year dates, notional-sourced numerics).
"Carried consolidated" names the survivor record. "Carried elsewhere"
names the owning scope. Counts are source-list lengths.

### Carried into business.json

- `revenue_recognition_templates` (15): literal 7 —
  `biz_rev_control_transfer`, `biz_rev_five_step`, `biz_rev_over_time`,
  `biz_rev_multiple_obligations`, `biz_rev_variable_consideration`
  (the constraint clause re-expressed to its not-probable form),
  `biz_rev_agent_net`, `biz_rev_returns`. Consolidated 6 — point-in-time
  recognition and license timing → `biz_rev_over_time`;
  subscription-ratable → `biz_rev_over_time`; milestone payments →
  `biz_rev_variable_consideration`; advance payments →
  `biz_defrev_advance`. Dropped 2 with reasons — the long-term
  construction input-method form (its cost-to-cost method vocabulary
  has no fill home in the tree) and the shipping/handling
  fulfillment-cost election (a policy-election form; shared/policy
  scope, named here).
- `deferred_revenue_templates` (12): literal 4 — `biz_defrev_balance`,
  `biz_defrev_advance`, `biz_defrev_contract_liabilities`,
  `biz_defrev_expected_recognition`. Consolidated 7 — service/contract
  balances and the current/non-current split → `biz_defrev_balance`;
  advance-billing composition and invoiced-amounts forms →
  `biz_defrev_advance`; the increase form → `biz_defrev_contract_liabilities`;
  beginning-balance recognition and satisfaction-consistent recognition
  → `biz_defrev_expected_recognition`. Dropped 1 — the
  billings-vs-recognition change narrative (its two-balance structure
  has no second anchor in the genre form).
- `inventory_templates` (11): literal 4 — `biz_inv_method`,
  `biz_inv_total_reserves`, `biz_inv_provisions`, `biz_inv_writedown_market`.
  Consolidated 5 — the two commodity-slotted NRV forms and the
  consists-of form → `biz_inv_nrv` (the generic form carries them; the
  commodity parameterization routes with the CP family, below); the
  periodic-review form → `biz_inv_provisions`; the reserves-against-total
  form → `biz_inv_total_reserves`. Dropped 2 — the standard-cost variant
  (its variant rides the `inventory_methods` array's "standard cost"
  fill at `biz_inv_method`) and the purchase-cost/manufactured
  cost-composition form (manufacturing-filer specific; no composition
  fill home).
- `inventory_methods` (7): carried literally as the `inventory_methods`
  array.
- `inventory_writedown_templates` (13): literal 2 —
  `biz_inv_writedown_charges`, `biz_inv_reserves_increase`.
  Consolidated 10 into those two survivors and `biz_inv_total_reserves`.
  Dropped 1 — the write-downs-partially-offset-by-recoveries form (the
  recovery offset is a distinct event form; the charge population is
  carried).
- `ppe_templates` (10): literal 8 — `biz_ppe_cost_basis`,
  `biz_ppe_depreciation_expense`, `biz_ppe_net_total`,
  `biz_ppe_accumulated_depreciation`, `biz_ppe_repairs`,
  `biz_ppe_leasehold`, `biz_ppe_disposal`, `biz_ppe_cip`.
  Consolidated 1 — the capitalizes-CIP form → `biz_ppe_cip`. Dropped 1 —
  the methods/useful-lives review boilerplate (policy-review form;
  shared/policy scope, named here).
- `capex_templates` (8): literal 2 — `biz_capex_spend`,
  `biz_capex_invested`; consolidated 6 into those survivors.
- `capex_purposes` (32), `asset_types` (18): arrays, literal.
- `impairment_templates` (11): literal 3 — `biz_impairment_charge`,
  `biz_impairment_indicators`, `biz_impairment_cash_flow_revision`;
  consolidated 8 into those survivors.
- `lease_templates` (9): literal 4 — `biz_lease_portfolio`,
  `biz_lease_rou`, `biz_lease_adoption_842`, `biz_lease_expense`.
  Consolidated 3 — the present-value measurement basis →
  `biz_lease_discount_rate`; short-term/variable expense →
  `biz_lease_expense`; finance-lease assets in PP&E →
  `biz_lease_portfolio`. Carried elsewhere 1 — the short-term/variable
  exclusion election (shared/policy scope). Dropped 1 — the
  no-significant-guarantees/covenants absence assertion (no genre home
  in contexts; named here).
- `lease_commitment_templates` (8): literal 3 — `biz_lease_commitments`,
  `biz_lease_weighted_term`, `biz_lease_discount_rate`. Consolidated 3 —
  five-year payments, undiscounted-total-with-present-value, and
  finance-lease obligations → `biz_lease_commitments`. Dropped 1 — the
  maturities schedule (table kind; tables/maturity scope, named here).
  Carried elsewhere 1 — the renewal-options reasonably-certain form
  (election form; shared/policy scope).
- `goodwill_templates` (4): literal 2 — `biz_goodwill_balance`,
  `biz_goodwill_no_impairment`; consolidated 2 — the annual-test form
  (its quarter slot has no state home; the annual-test clause rides
  `biz_goodwill_balance`) and the reporting-unit allocation form →
  `biz_goodwill_no_impairment`.
- `intangible_templates` (4): literal 3 — `biz_intangibles_composition`,
  `biz_intangibles_amortization`, `biz_intangibles_net`. Dropped 1 —
  the weighted-average remaining-life form (a measure whose fill is
  carried by no record in this family; named here).
- `intangible_types` (24), `tax_sources` (5), `guarantee_types` (5),
  `restructuring_purposes` (11), `restructuring_expense_types` (4),
  `acquisition_purposes` (6), `acquisition_funding` (24): arrays,
  literal.
- `tax_templates` (4): literal 3 — `biz_tax_provision`,
  `biz_tax_rate_comparison`, `biz_tax_deferred_assets`. Consolidated 1 —
  the NOL carryforward expiry-range form → `biz_tax_deferred_assets`
  (its `tax_sources` fill carries the carryforward population; the
  range's second year has no state source).
- `uncertain_tax_templates` (4): literal 3 — `biz_tax_unrecognized`,
  `biz_tax_interest_penalties`, `biz_tax_recognition_window` (the one
  SPECIMEN_LITERAL span in the lane: the FIN 48 "it is reasonably
  possible" lead clause is priced wording). Consolidated 1 — the
  reconciliation-increase form → `biz_tax_unrecognized`.
- `purchase_commitment_templates` (4): literal 2 —
  `biz_purchase_commitments` ("purchase commitments" tiled as a
  TERM_OF_ART span — the paradigm verb form rides inside the term of
  art), `biz_purchase_obligations`; consolidated 2.
- `guarantee_templates` (4): literal 3 — `biz_guarantees`,
  `biz_warranty_obligations`, `biz_warranty_expense`; consolidated 1 —
  the warranty accrual-basis form → `biz_warranty_obligations`.
- `restructuring_templates` (4): literal 4 — `biz_restructuring_plan`,
  `biz_restructuring_charges`, `biz_restructuring_savings`,
  `biz_restructuring_liability`.
- `acquisition_templates` (4): literal 4 in name-free form —
  `biz_acquisition_consideration`, `biz_acquisition_funding`,
  `biz_acquisition_purpose`, `biz_acquisition_goodwill`. The source's
  `{company2}` target-name slot is dropped with reason in all four: no
  second-company name source exists in the tree (the EDGAR population
  serves the filer persona only); the acquisition population is
  carried without it.
- `analyst_coverage_templates` (6): literal 1 — `biz_analyst_coverage`.
  Consolidated 4 into it and `biz_credit_ratings_ig`'s family.
  Dropped 1 — the consensus-estimates form (its source slots are
  mangled — a price target priced in a company placeholder; the
  coverage population is carried).
- `credit_rating_templates` (6): literal 1 — `biz_credit_ratings_ig`.
  Consolidated 3 into it; dropped 2 with reason — the agency-and-rating
  named forms (no rating/agency vocabulary home in the tree; see the
  vocabulary drop below).
- `dividend_policy_templates` (7): literal 4 — `biz_dividend_declared`,
  `biz_dividend_none` (its negation is a paradigm slot, per the form),
  `biz_dividend_payout_ratio`, `biz_dividend_policy_review`.
  Consolidated 3 — consecutive-dividends, free-cash-flow return
  target, and annual-dividend yield forms → `biz_dividend_declared` /
  `biz_dividend_payout_ratio`.
- `insurance_templates` (6): literal 5 — `biz_insurance_coverage`,
  `biz_insurance_self_insured`, `biz_insurance_program`,
  `biz_insurance_recoveries`, `biz_insurance_reserves`; consolidated 1 —
  the retention-review form → `biz_insurance_coverage`.
- `stock_price_templates` (7) + `trading_volume_templates` (4):
  literal 4 — `biz_shares_outstanding`, `biz_market_cap`,
  `biz_stock_price_range`, `biz_trading_volume`. Consolidated 4.
  Dropped 3 with reasons — the exchange/ticker form (no stock-exchange
  entity home; `exchanges` named in the vocabulary drop below), the
  closing-price comparison form and the price-change form (their
  two-price structure rides `biz_stock_price_range`'s population; the
  forms themselves are not carried), and the volatility-level trading
  form (`volatility_levels` has no record that slots it).

### Carried into statements.json

- `balance_sheet_change_templates` (5): literal 4 —
  `stmt_bs_payables_change`, `stmt_bs_receivables_change`,
  `stmt_bs_inventories_change`, `stmt_bs_accrued_change`; consolidated
  1 — the prepaid/other-current-assets form → `stmt_other_current_assets`.
- `working_capital_templates` (4): literal 2 — `stmt_wc_level`,
  `stmt_wc_change`. Dropped 2 with reasons — the
  changes-in-operating-assets form whose source text is garbled
  ("resulted in a {amount2} of {amount}" — a noun-less placeholder,
  a source-side defect) and the net-changes-used-cash form (its only
  verb is a paradigm lexeme in fixed position; the indirect-method
  caption population is carried at `stmt_cfo_used`).
- `ar_templates` (5): literal 3 — `stmt_ar_total`, `stmt_ar_allowance`,
  `stmt_ar_bad_debt`; consolidated 1 → `stmt_ar_total`; dropped 1 —
  the days-sales-outstanding measure form (its day-count fill has no
  slot home distinct from the balance forms; named here).
- `ap_templates` (5): literal 2 — `stmt_ap_balance`,
  `stmt_ap_terms_extension`; consolidated 2; dropped 1 — the
  days-payable-outstanding measure form (same reason as DSO).
- `accrued_liabilities_templates` (4): literal 2 —
  `stmt_accrued_compensation`, `stmt_accrued_total`; consolidated 2 →
  `stmt_bs_accrued_change`.
- `other_current_assets_templates` (4): literal 2 —
  `stmt_other_current_assets`, `stmt_other_receivables`; consolidated 2.
- `other_liabilities_templates` (4): literal 1 — `stmt_other_liabilities`;
  consolidated 1; carried elsewhere 2 — the current-liabilities and
  total-liabilities totals forms (statement totals are table kind;
  tables/statements scope, named here).
- `retained_earnings_templates` (4): literal 2 —
  `stmt_retained_earnings_change`, `stmt_accumulated_deficit`;
  consolidated 1; carried elsewhere 1 — the retained-earnings total
  (tables/statements scope).
- `stockholders_equity_templates` (4): literal 2 — `stmt_equity_level`,
  `stmt_equity_reason`; consolidated 2.
- `cash_flow_statement_templates` (5): literal 4 — `stmt_cfo_total`,
  `stmt_cfo_used` and `stmt_cfi_used` (their "cash used in…"
  caption clauses tiled as TERM_OF_ART spans), `stmt_fcf`;
  consolidated 1 — the generated-cash form → `stmt_cfo_total`.
- Reason arrays, literal: `balance_sheet_reasons` (72),
  `accrued_reasons` (58 → 57, one exact duplicate dropped),
  `other_asset_reasons` (56), `liability_reasons` (38),
  `equity_reasons` (32 → 31, one placeholder-bearing entry dropped),
  `cash_flow_reasons` (from `cfs_reasons`, 56).

### Carried into benefits.json

- `pension_templates` (4): literal 4 — `ben_pension_funded_status`,
  `ben_pension_expense`, `ben_pension_net_liability`,
  `ben_pension_contribution`.
- `opeb_templates` (4): literal 2 — `ben_opeb_obligation`,
  `ben_opeb_cost`; consolidated 2 — the provides-postretirement form →
  the standing `ben_postretirement` (step 4), the unfunded-plans form →
  `ben_opeb_obligation`.

### Carried into compensation.json

- `stock_comp_templates` (4): literal 3 — `comp_expense_amount`,
  `comp_grant_options` ("stock options" tiled as a TERM_OF_ART span,
  the standing compensation practice), `comp_unrecognized_cost`;
  consolidated 1 — the grants-to-employees form → the standing
  `comp_grants` (step 4).
- `stock_comp_valuation_templates` (4): literal 1 —
  `comp_valuation_model` (its verb is a `use:usage` paradigm slot, per
  the form). Consolidated 2 — the RSU closing-price basis and the
  grant-date fair-value forms → `comp_valuation_model` /
  `comp_grant_options`. Dropped 1 — the Black-Scholes assumptions form
  whose source text is defective on its face ("estimated using the
  with assumptions" — the model name is missing in the source); the
  valuation population is carried by `comp_valuation_model`.
- `stock_option_plan_templates` (36): literal 4 — `comp_plan_reserve`,
  `comp_exercise_price_fmv`, `comp_no_grants`, `comp_rsu_terms`.
  Consolidated 21 into those survivors and `comp_committee`,
  `comp_expense_amount`, `comp_unrecognized_cost`,
  `comp_valuation_model`, `comp_metric_award`, `comp_severance_cic`.
  Carried elsewhere 7 — the option-activity rollforward (table kind;
  tables scope), two agreement-terms forms (documents scope), four
  award-lifecycle event forms (modification, pool return,
  cancellation, forfeiture value; EQ class scope). Dropped 4 — the
  exhibit-reference forms ("Form of … (Incorporated by reference to
  Exhibit 10.x)"): exhibit-index forms, not prose; documents scope
  owns exhibit forms and they are not carried as templates here.
- `ceo_compensation_templates` (4): literal 1 — `comp_ceo_total`;
  consolidated 2; dropped 1 — the component-breakdown form (it binds
  one amount placeholder to three different referents — salary, bonus,
  equity — which the single notional slot cannot carry honestly; the
  total population is carried).
- `executive_compensation_templates` (4): literal 1 —
  `comp_neo_aggregate`; consolidated 3.
- `equity_grant_templates` (4): literal 2 — `comp_ceo_grant`,
  `comp_metric_award`; consolidated 2.
- `performance_metrics` (52): array, literal. `vesting_periods` (25):
  array carries the 13 short forms; 12 clause-shaped entries dropped
  (see the scope exception above).
- `severance_templates` (4): literal 1 — `comp_severance_cic`;
  consolidated 3.
- `employment_agreement_templates` (4): literal 1 —
  `comp_employment_terms` (re-expressed with "maintains": the source's
  verb is a paradigm form and its possessive a subject form, neither
  carryable in a fixed span); consolidated 3.
- `compensation_committee_templates` (4): literal 1 — `comp_committee`;
  consolidated 2; dropped 1 — the consultant-engagement form (its
  actor, an outside firm, has no name source; the committee population
  is carried).
- `say_on_pay_templates` (4): literal 1 — `comp_say_on_pay`;
  consolidated 3.
- `deferred_comp_templates` (4): literal 1 — `comp_deferred_plan`;
  consolidated 3.
- `perquisites_templates` (4): literal 2 — `comp_perquisites_total`,
  `comp_perquisites_types`; consolidated 2. `perq_types` (63): array,
  literal.
- `clawback_templates` (4): literal 1 — `comp_clawback`; consolidated 3.

### Carried into competitors.json

- `competition_templates` (7): literal 5 — `cpt_characterized`,
  `cpt_competes_based`, `cpt_market_share`, `cpt_pressures`,
  `cpt_advantages`. Consolidated 1 — the principal-competitors form →
  the standing `cpt_other_participants` (its named-competitor slots
  drop with it: no second-company name source). Dropped 1 — the
  named-party consolidation form (same name-source reason).
- Arrays, literal: `competitive_characteristics` (8),
  `competitive_factors` (40 — the source's effective list; its first
  definition, 32 items, is shadowed by the second in the source itself
  and is dead there — dropped with that reason),
  `competitive_pressure_reasons` (48) as `competitive_pressures`,
  `competitive_advantages` (37).

### Carried elsewhere — owning scope named, no records here

- **IR class context** (`templates/ir/context.json`): `debt_templates`
  (26), `debt_covenant_templates` (7), `debt_types_list` (58). The
  alt's own noise key for the family is IR, and the step-4 membership
  cascade routed debt-only prose to IR context. Named source defect:
  `debt_types_list` fuses two entries ("mortgage loans" /
  "lease obligations") through a missing comma in the source.
- **FX class context** (`templates/fx/context.json`):
  `foreign_currency_exposure_templates` (5, effective definition),
  `foreign_currency_translation_templates` (7),
  `foreign_currency_transaction_templates` (5),
  `functional_currency_templates` (5), `fx_impact_on_results_templates`
  (6), `intercompany_fx_templates` (4) — currency in its denomination /
  translation / operations roles is the class-context population.
  The name's first definition (5 commodity items) is byte-identical to
  `commodity_price_exposure_templates` and shadowed in the source
  itself — dropped with that reason.
- **CP class context** (`templates/cp/context.json`):
  `commodity_price_exposure_templates` (5),
  `commodity_cost_impact_templates` (6),
  `commodity_inventory_valuation_templates` (6 — its generic
  write-down form is the inventory family's population, carried at
  `biz_inv_writedown_charges`), `commodity_pricing_strategies_templates`
  (5), `commodity_supply_risk_templates` (5),
  `commodity_exposure_quantification_templates` (4),
  `physical_commodity_operations_templates` (5),
  `commodity_contracts_templates` (5).
- **CR class context** (`templates/cr/context.json`): `risk_templates`
  (8), `risk_items_derivative` (12), `risk_items_other` (11) —
  counterparty credit-risk prose and its non-derivative sibling.
- **EQ class scope + documents scope**: `equity_warrant_templates`
  (13), `equity_warrant_activity_templates` (13), `warrant_events`
  (26), `stock_debt_issuance_templates` (6),
  `warrant_debt_issuance_templates` (12),
  `warrant_amortization_templates` (8),
  `warrant_adjustment_templates` (5), `fair_value_snapshot_templates`
  (5), `share_reservation_templates` (5),
  `outstanding_options_templates` (5), `dilution_concern_templates`
  (6), `capital_raising_impact_templates` (4),
  `market_impact_templates` (6), `non_cash_settlement_templates` (4),
  `financing_types` (6), `service_types` (24) — eq/positions,
  eq/activity, eq/issuer, eq/programs own the warrant and share forms;
  `registration_statement_templates` (5) routes to documents scope
  (the two registration risk sentences standing in risk-factors came
  from eq_data at step 4, a different source).
  `share_repurchase_templates` (6) → eq/programs.
- **Standards + shared scope** (std lane; `shared/policy`,
  `shared/frame`): the `shared_*` families (13 lists, 75 items),
  `general_policy_templates` (4), `general_descriptions` (8),
  `general_additional_features` (5), `hedge_change_policy_templates`
  (4), `hedging_descriptions` (3), `hedging_additional_features` (5),
  `shared_purposes` (11), `adoption_impacts` (5). `other_topics` (15)
  is the family's topic vocabulary, routed with it. `other_standards`
  (12) → the entities/pronouncements population; `shared_issuers` (7)
  → the entities/institutions population (standard-setter names are
  institution records by kind) — both named here, neither built in
  this lane.
- **Standards scope** (per the step-4 ruling on the tagger's regul.py
  population): `regulatory_templates` (7), `regulators` (4),
  `regulatory_areas` (41), `regulatory_approvals` (5),
  `regulatory_matters` (5).
- **Falsepos/no-state + contractual scope**: `hedge_definition_templates`
  (2), `hedge_additional_definition_templates` (9) — definition prose
  grounds no state.
- **Documents scope** (gap-census routing for ownership/exhibit
  forms): `institutional_ownership_templates` (8),
  `insider_ownership_templates` (4), `insider_actions` (6),
  `sec_forms` (3).
- **Tables scope**: `balance_sheet_list` (48) — statement line-item
  vocabulary is the tables/statements kind's substrate.
- **EQ/entities vocabulary**: `stock_list` (15) — equity instrument
  vocabulary rides entities/instruments and the eq scope.

### Already carried at step 4 — the alt lists are the port source

- LAW family: `litigation_templates` (7),
  `litigation_assessment_templates` (6 in the alt; old2's port carries
  7, adding the change-noun item), `specific_lawsuit_templates` (4),
  `case_types` (25), `allegations` (40), `courts` (39) — carried
  consolidated into the standing proceedings records (step-4 S1
  dispositions govern the item-level account); the court/allegation
  vocabulary is the gap treated in the finding above.
- Business identity / forward-looking stock:
  `company_description_templates` (8), `industries` (94),
  `mission_statements` (51), `segment_examples` (45),
  `forward_looking_templates` (10), `forward_looking_topics` (54),
  `forward_looking_words` (28), `risk_factors_examples` (55),
  `safe_harbor_templates` (4) — carried consolidated into the standing
  business / safe-harbor / risk-factors records; old2's
  `prose_definitions` dicts are this same stock in grouped form, and
  the step-4 S1 dispositions govern.
- Document furniture: `headers` (6), `sec_toc_patterns` (32),
  `sec_phrases` (24) — carried consolidated → the standing
  `stmt_filer_forms` (the statements genre's furniture population,
  carried at step 4 from FILINGS vocabulary).

### Dropped with reasons — remaining items

- Rating/agency/exchange vocabulary: `credit_agencies` (3),
  `credit_ratings` (8), `rating_outlooks` (4), `rating_actions` (4),
  `exchanges` (5), `volatility_levels` (5) — name fills with no entity
  or array home in the tree and no carried record that slots them
  (institutions.json carries market venues by kind, not rating
  agencies or stock exchanges); the ratings prose population is
  carried at `biz_credit_ratings_ig`. Named here so the drop is not
  silent.
- `ppe_list` (93) — component vocabulary for the alt's tabular
  builder, not prose; its prose population is carried by the
  `ppe_templates` records and the `asset_types` array. No carried
  record slots it; named here.
- The `noise_templates` dict (20 keys) and `other_templates` (276)
  are derived populations — the dict is the alt's own routing index
  (its keys corroborate the routings above: IR for debt, EQ for the
  warrant/stock families, STD for the shared/policy families, LAW for
  litigation, CP for the commodity families) and `other_templates` is
  its flattened non-excluded pool. Every constituent list is
  dispositioned above; the derived pools carry no separate disposition.

## Era notes

Era variation is by record `eras`, never folders. ASC 606 vocabulary
(control, performance obligations, transaction price, contract
liabilities) is `offsetting_asu` only; the generic revenue forms are
all-era. ASC 842 forms (right-of-use, finance leases, weighted-average
term/rate) are `offsetting_asu` only; the pre-842 minimum-lease-payments
caption is `pre2001`/`fas133`/`fas161`. Goodwill non-amortization and
the impairment-indicators form are `fas133` onward (SFAS 142 / 144);
unrecognized tax benefits `fas133` onward (FIN 48, 2007); the
Black-Scholes valuation form `fas133` onward (SFAS 123R); say-on-pay
`fas161` onward (2011); the clawback form `offsetting_asu` (the SEC
rule era); net-realizable-value inventory phrasing `offsetting_asu`
(ASU 2015-11) against all-era lower-of-cost-or-market forms.
