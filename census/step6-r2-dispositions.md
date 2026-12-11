# Step 6 — R2 dispositions: recurrence stock breadth, CP + CR

Scope: `generator2/data/templates/cp/` and `generator2/data/templates/cr/`
only, on `gen2/step6-r2` over base `cdfe01668`. Act: gap register G-17
(recurrence stock breadth), CP/CR portion — broaden the template stock
so generated frames genuinely vary (skeleton structure, clause order,
voice, paradigm selection), not merely in fills. Sources of record:
S1 (old2, read first-hand on local-main over the venue forwarder, in
the acct-cik clone's `main/old/old2/` tree — `defs/template_definitions.py`,
`defs/cp_data.py`), S6 (the mined-template records), S4 (tagger-side
sets), S8 (register rules). Reviewed extraction only; no automated
regex-stripping anywhere.

## Findings

- **58 records added**: CP 62 → 96 (+34), CR 53 → 77 (+24), over 17
  family files. Every new record differs from its family siblings in
  frame — amount-lead and instrument-lead openings, passive voice,
  historical/inception/comparative forms, fronted conditionals,
  class-lead purpose frames — and carries provenance naming its source
  (S1 list + key, or the mined T-number).
- **Recurrence, harness method over CP/CR specimens** (persona-first
  draws, classes (cp,), (cr,), (cp,cr) × 4 eras × 60 seeds, seed base
  20261206 + 70000; the harness's sentence splitter and exact + masked
  forms; local smoke form — the fan-in re-measurement on the standing
  panel form is the verdict):

  | Scope | Exact before | Exact after | Masked before | Masked after |
  |---|---|---|---|---|
  | CP | 0.504 | **0.401** | 0.574 | **0.512** |
  | CR | 0.162 | **0.132** | 0.653 | **0.569** |
  | CP+CR | 0.218 | **0.191** | 0.554 | **0.479** |

  Every scope improves on both forms. The measure remains far above
  the ≤0.010 bar: the residual over CP/CR specimens is dominated by
  (a) table caption/header blocks rendered from the `tables/` tree —
  the CP worst-repeat list is almost entirely table renders, outside
  this lane's files; (b) shared-scope frames drawn into class books
  (the deferral-accounting policy sentence is the standing example);
  (c) standing single-record legs that remain single (CP dedesignation
  is now 2 per era, CP increase/decrease 2 each; several CR legs are
  still single-record families by attestation, §3).
- **Validation: loaders load all 173 CP/CR records;
  `validate_all()` over the whole tree returns zero findings**
  (no-bare-literal incl. fixity tiling and citation resolution,
  slot-resolution, attestation, name-form, category membership). No
  venue gate, per the brief — the step-6 union gates at fan-in.
- **Render-agreement check**: 600 CP/CR specimens scanned for
  subject–verb agreement breaks at fixed present-tense verbs. This
  lane's records produce none. Nine records drafted with fixed
  present-tense lexical verbs after a subject slot ("receives",
  "records", "sources", "seeks", "anticipates", "monitors",
  "manages") were reframed to passive or object-position forms before
  landing, because a fixed present-tense verb cannot agree with both
  "we" and "the Company" — paradigm slots or past-tense/passive
  frames are the build's only agreement-safe forms, and the sources'
  frames were realized accordingly (each such record's provenance
  names the realization).

## 1. Records added, by family

### CP (+34)

| Family | Records | Frames / sources |
|---|---|---|
| positions +5 | `pos-amount-lead`, `pos-had-outstanding`, `pos-historical-remains`, `pos-designated-fair-value`, `pos-menu-pair` | NOTIONAL summary / continuing / historical_individual frames (S1); fair-value designation from hedge_designations + hedge_types (S1); pair-menu from cp_data CPInstrument menu forms (S1) |
| activity +6 | `act-inception-year`, `act-passive-entry`, `act-partial-settlement`, `act-settlement-outcome`, `act-use-from-time-to-time`, `act-increase-book-standing` | NOTIONAL inception / new_individual (passive) / partial_settlement (S1); T6 two-branch settlement outcome, passive realization (S6); opener-fronted programme use (S4); increase with the decrease sibling's attested standing tail (S1) |
| events +3 | `evt-reached-maturity`, `evt-passive-termination`, `evt-net-cash-settlement` | NOTIONAL terminated_individual (S1); OPTIONAL_DETAIL settlement_payment (S1) |
| denials +3 | `den-no-such-outstanding`, `den-not-a-party`, `den-npns-election-upon` | NO_INSTRUMENTS_TEMPLATES (S1); NPNS election statement in denials per the ratified R-B9 routing, T7's would-otherwise frame (S6) |
| consequences +3 | `con-net-gain-loss`, `con-recorded-gain-loss`, `con-ineffectiveness-measured` | OPTIONAL_DETAIL gain_loss frames ×2 (S1); hedge_ineffectiveness_policy frames (S1) |
| context +8 | `ctx-exposure-operating-results`, `ctx-exposure-profitability`, `ctx-procurement-cost`, `ctx-procurement-mix`, `ctx-inventory-valuation`, `ctx-impact-results`, `ctx-pricing-adjustment`, `ctx-anticipated-volatility` | cp_context_templates exposure / procurement / inventory / impact / pricing_strategy / market_prices (S1); POLICY_CONTEXT_TEMPLATES[CP] (S1) |
| dedesignation +2 | `ded-may-dedesignate`, `ded-no-longer-effective` | hedge_discontinuation_templates (S1) — the family was 1 record per fas133+ era, the panel's joint-worst CP repeater |
| stance +2 | `sta-prohibits-speculation`, `sta-hedging-solely` | hedge_no_trading_templates (S1); R-B11 poles remain separate records, as ratified |
| npns +2 | `npns-applicability`, `npns-delivery-accrual` | T11 non-statement forms at grounds none, per the ratified R-B9 routing (S6) |

### CR (+24)

| Family | Records | Frames / sources |
|---|---|---|
| positions +6 | `cr_pos_amount_lead`, `cr_pos_outstanding_lead`, `cr_pos_sold_amount_lead`, `cr_pos_basket_amount`, `cr_pos_insured_amount`, `cr_pos_designated_fair_value` | NOTIONAL amount frames (S1); T28 seller amount-lead, sold book only (S6); T19 basket amount form (S6); T27 insured holding + maximum-payment measure (S6); fair-value designation over T1 bond holdings (S6/S1) |
| activity +3 | `cr_act_class_lead`, `cr_act_inception_year`, `cr_act_passive_entry` | T17 class-lead purpose frame, active and passive realizations (S6); NOTIONAL inception (S1) |
| events +3 | `cr_evt_reached_maturity`, `cr_evt_passive_termination`, `cr_evt_net_cash_settlement` | NOTIONAL terminated_individual (S1); OPTIONAL_DETAIL settlement_payment (S1) |
| consequences +3 | `cr_con_net_gain_loss`, `cr_con_fv_location`, `cr_con_ineffectiveness` | OPTIONAL_DETAIL gain_loss (S1); hedge_accounting_policy fair-value recording (S1); hedge_ineffectiveness_policy (S1) — CR carried no ineffectiveness form |
| context +3 | `cr_ctx_counterparty_ratings`, `cr_ctx_counterparty_diversification`, `cr_ctx_counterparty_monitoring` | hedge_counterparty_templates (S1) — counterparty credit in its risk roles, no position claimed |
| protection +3 | `cr_prot_credit_event_extended`, `cr_prot_premium_leg`, `cr_prot_seller_fv` | T16 full credit-event enumeration and premium leg as standalone drawable forms (S6); T18 seller fair-value disclosure (S6). Protection bought vs sold remains carried by distinct records — every protection addition is direction-specific or direction-paired by construction, never a prose accident |
| denials +2 | `cr_den_no_such_outstanding`, `cr_den_not_a_party` | NO_INSTRUMENTS_TEMPLATES (S1) |
| dedesignation +1 | `cr_dd_may_dedesignate` | hedge_discontinuation_templates (S1) |

Discipline held across both classes: R-B3 v2 (no record reads a
stated zero as non-use; the T28-derived record grounds on the sold
book only and carries no bought-side amount), R-B6 (not-designated
state forms stay in positions; dedesignation records are event forms
only), R-B14 (no new crypto record — the standing flagged
offsetting-era futures record is the class's whole attested crypto
stock in template form).

## 2. Validator cures during authoring (5, all in this lane's records)

`validate_all` named five fixity findings on the first pass; each was
cured in the record, none by weakening a check: a standalone "it"
(self-reference object form) removed from an ineffectiveness span;
"use"'s gerund "using" replaced in an inventory span; the NPNS
election record's noun "purchase" became the purchase paradigm slot,
mirroring its sibling election record; the generic class noun
"Derivatives" licensed TERM_OF_ART in the no-trading policy frame;
"discontinued" in the CR dedesignation record became the discontinue
paradigm slot.

## 3. Exhaustions — attested variant stock spent, named not invented

- **CR increase**: no increase-in-period construction is attested in
  the mined record or the tagger's CR sets (the step-4 named gap).
  No record authored; the gap stands.
- **CR activity-side decrease**: the one attested reduction form
  (T4) is a positions statement and is carried there; no
  activity-family decrease sentence is attested. Not manufactured.
- **CR novation / unwind verb forms**: unattested in the sources
  (the termination builders carry `terminate` only). The step-4 gap
  stands; the passive termination and reached-maturity frames added
  here are the attested exit breadth.
- **CP costless-collar text breadth**: T4's construction is carried
  by `act-collar-basis-pair` and `tab-collar-open-caption`; no
  further attested collar frame exists in S1/S6 beyond those forms.
- **Comparative none-at-anchor with a prior-year balance** (old2
  NOTIONAL comparative_no_outstanding): not carried — the frame's
  prior-balance leg binds a notional the NONUSE leg's StateRecord
  does not carry, so the record would refuse at render. A
  state-binding exclusion, named here, not an attestation gap.
- **CP context amount frames** (old2 inventory value, sensitivity
  percentages, per-unit prices): not carried — the context render
  carries no notional/percent state for those slots to bind; the
  qualitative frames of the same categories are carried instead.

## 4. Observed standing-stock defects (not cured — outside this act)

- `cp/positions.json` `pos-long-short-book` carries the fixed
  present-tense verb "seeks" after the subject slot: drawn with the
  "we" subject form it renders "we seeks to mitigate risks…"
  (21 occurrences in this lane's 600-specimen agreement scan). Same
  mechanism this lane reframed out of its own nine drafts; the cure
  belongs to the standing record's home (a paradigm realization or a
  possessive-lead reframe), named here for the fan-in.
- The panel's worst CP repeats after this act are table
  caption/header blocks from the `tables/` tree (e.g. "Commodity
  futures purchased and sold / Notional amount | Fair value | …" in
  14 of 240 CP specimens). Table-kind breadth is the tables home's
  act, not this lane's files.
