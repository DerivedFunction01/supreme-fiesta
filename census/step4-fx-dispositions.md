# Step 4 — FX template dispositions

Scope: `generator2/data/templates/fx/` on `gen2/step4-fx` (base `676141804`).
Build: 50 template records across the eight FX families — positions 15,
activity 7, events 6, dedesignation 2, denials 6, consequences 6, tables 3,
context 5. Verification: package loaders load all 50 records;
`validate_all()` over the worktree tree returns **zero findings** (smoke
pre-check, plain python3; the union gates once at fan-in per the step form).

Disposition vocabulary: **carried literally** (the item stands as its own
record, form preserved) / **carried consolidated** (the item's substance
stands inside the named surviving record) / **dropped** (explicit reason).
Surface vocabulary (plan, dual detection surfaces): **phrase** = the
template/phrase-series surface (built here); **BoW** = the bag-of-words
array surface (the tagger's role-tagged sets are its carriers; the array
build is the arrays scope's lane, from the same S4 sets); **both** where
the sources work the population both ways.

## 1. Mined FX templates (S6, `census/mined-templates-fx.md`, T1–T20)

| Item | Disposition | Survivor / home | Surface |
|---|---|---|---|
| T1 pre2001 deferral forwards | carried literally, split by family per the membership cascade | `fx_pos_pre2001_outstanding` (holding) + `fx_act_pre2001_deferral` (entry + settlement outcome) | phrase |
| T2 "Swap Contract" definition enumeration | dropped from this scope, reason named | homes in `falsepos/no-state/definitions.json` (a definition/mention form, grounds nothing; the FX class is grounded only as one enumerated member) — cross-scope pointer for the falsepos lane | phrase (falsepos scope) |
| T3 translation / CTA rollforward prose | carried literally | `fx_ctx_translation_cta` (context; the rollforward's tabular realization is the tables kind tree's, step 5) | phrase |
| T4 natural-offsets-only statement | carried literally | `fx_den_natural_offsets` (denials; realizes `NONUSE:absence` — the form certifies no FX derivative use, its truth being the mechanism) | phrase |
| T5 guidelines + natural hedging + dated none-in-place | carried consolidated | the dated none-in-place leg survives as `fx_den_none_open_at_anchor`; the guideline enumeration is FX policy prose, homed in `shared/policy.json` (cross-scope pointer for the shared lane); the three-part co-occurrence is a composer-level pattern, not a record | phrase |
| T6 whole-class non-party non-use | carried consolidated | the FX class form stands as `fx_den_not_party`; the whole-class (all-classes-at-once) record itself homes in the `gen` scope — cross-scope pointer for the gen lane | phrase |
| T7 designation split in one class | carried consolidated | designated leg `fx_pos_designated_cashflow`; undesignated leg `fx_pos_not_designated_fv_offset` (fas133 variant); the split as a single-document co-occurrence is a composer pattern over the two records | phrase |
| T8 forwards vs firm contracts, bank-quote valuation | carried consolidated | `fx_pos_forward_firm_contracts` (position + valuation-source clauses); the 10%-sensitivity denial clause homes in `contexts/market-risk.json` (cross-scope pointer) | phrase |
| T9 receive/pay schedule by functional currency | carried literally | `fx_tab_receive_pay` (tables family); the expected-maturity bucket rows as `fx_tab_maturity_rows` | phrase |
| T10 forwards vs receivables, none open at anchor | carried consolidated | the none-at-anchor leg stands as `fx_den_none_open_at_anchor`; the in-year entry leg folds into `fx_act_enter_forwards`; the pair is the R-A1 form — either half alone misreads, and the composer joins them | phrase |
| T11 parent hedges subsidiaries' remittances | carried literally, with one component split out | `fx_act_parent_on_behalf`; the offsetting-contract close-out practice stands as its own record `fx_act_offsetting_closeout` (the class's DECREASE form). The percent-of-exposure measure is abstracted: the mined record's percent figure has no composer-state field, so the record carries the substantial-portion form and the buy/sell notional split carries the measure | phrase |
| T12 long-term intercompany loans as net-investment analog | carried literally | `fx_cons_cta_intercompany` (consequences; grounds `none` — a non-derivative instrument carrying the FX result routing). The EX-13 document-set carriage homes in the documents/docsets scope — cross-scope pointer | phrase |
| T13 no-exposure denial | carried literally | `fx_den_no_exposure` (denials; `NONUSE:denial` of the exposure itself, distinct from instrument non-use). The currency slot the form wants (USD) does not exist in `entities/underlyings/currencies.json` — the reporting currency is not an axis record — so "U.S. dollars" rides as a `SPECIMEN_LITERAL` span cited to T13; named gap, §4 | phrase |
| T14 may-use permission statement | dropped from this scope, reason named | permission prose grounds nothing (R-B8) and homes in `shared/policy.json` — cross-scope pointer for the shared lane; no FX record carries it | phrase (shared scope) |
| T15 acquisition forward, realized prior-year gain | carried literally | `fx_evt_acquisition_forward_realized` (events, on-time exit with its result stated) | phrase |
| T16 not-designated forwards, earnings offset | carried literally, split by family | position form `fx_pos_not_designated_earnings`; the offset clause as its own consequence record `fx_cons_earnings_offset`; the two-date notional comparative folds into `fx_pos_notional_outstanding` | phrase |
| T17 exposure-only, immateriality-qualified | carried literally | `fx_ctx_exposure_only` (context; the word "cross-currency" in the exposure's name grounds nothing — the record's `grounds` is `none`) | phrase |
| T18 subsidiary-placed forwards, forecasted inventory | carried literally | `fx_act_subsidiary_placed` (per-country notional splits ride repeated realization under the section composer; the record carries the aggregate form, the tenor cap, and the dealer-quote valuation clause) | phrase |
| T19 CCIRS + collars + forwards, ship construction | carried consolidated | forwards leg `fx_pos_designated_cashflow`, collar leg `fx_pos_collar_held`, CCIRS leg `fx_pos_ccirs_floating`; the average-notional measure as `fx_act_average_notional`. The single-skeleton compounded-list form is **not built**: no same-class list conjunction pattern exists in the step-3 `intents/patterns` stock (its seven patterns are cross-class/evidence forms), and a `list` slot may name only an existing pattern — named gap, §4 | phrase |
| T20 fixed-to-fixed CCIRS, net investment hedge | carried literally, as a framing pair | `fx_pos_ccirs_fixed_fixed_framed` (rate framing present — the T20 form) beside `fx_pos_ccirs_fixed_fixed_unframed` (R-B1 v3's fx-only configuration, priced on the Dana 26780 specimen in the rule); the pair is the rule's discrimination made generatable | phrase |

Mined-record LACKS components, all homed above: definition enumeration
(T2, falsepos pointer), translation prose (T3), parent-on-behalf (T11),
no-exposure denial (T13), may-use permission (T14, shared pointer), CCIRS
double-grounding (T19/T20 — the double-grounding itself is declared on
the `ccirs` entity record's `grounds` and projected by the state record;
the FX records carry `classes: [fx]`, the ir position being the
projection's, per R-B1), receive/pay leg schedule (T9), receivables
balance exposure (T10 — the exposure shape rides the purpose clauses of
the positions/activity records), subsidiary-as-actor placement (T18),
collar combinations and average-notional measures (T19).

## 2. Old2 FX stock (S1, `fx_data.py` — Intent 4 per-class realization)

The acct-cik clone stands on local-main and was not readable from this
machine; verdicts run against old2's FX stock as censused in
`census/generator2-matrix.md` (Intent 4) and the redo census — the same
basis the mined record itself used.

| Item | Disposition | Survivor / home | Surface |
|---|---|---|---|
| `FXInstrument` frames (enter/hold/increase constructions) | carried consolidated | `fx_act_enter_forwards`, `fx_act_increase`, `fx_pos_notional_outstanding` | phrase |
| `ForeignCurrencyHedgedItem` shapes (forecasted sales/purchases, royalty receipts, forecasted capex, intercompany loans, net investment) | carried consolidated | the shapes name the purpose-clause fills across the positions/activity records (T11 royalties, T18 forecasted purchases, T19 forecasted capex, T20 net investment, T12 intercompany loans); they are exposure compositions (persona/intent side), not template records of their own | phrase |
| `CurrencyExposure` forms | carried consolidated | `fx_ctx_denomination_debt`, `fx_ctx_translation_operations`, `fx_ctx_markets_sales` (the underlyings' declared context roles: denomination / translation / operations / markets) | both — the tagger's FX context sets score the same population |
| `FXContextSentence` frames | carried consolidated | the three context records above; document-frame forms home in `shared/frame.json` (cross-scope pointer) | both |
| `Currency` (entity list) | already homed, no FX-lane act | `entities/underlyings/currencies.json` (step 3); prefixed names are realizations of the instrument records' `prefix_axis`, never records (the "EUR/USD cross-currency swap" form is the `ccirs` record realized with a currency-pair fill) | — |
| S5 `CATEGORY_EXTRAS` FX (non-deliverable forward, deal-contingent forward) | carried literally as use forms | `fx_pos_ndf_held`, `fx_pos_deal_contingent_held` (the instrument records themselves were homed at step 3 in `entities/instruments/fx.json`). The source's one truncated literal is IR-side and excluded at census §2; no FX literal was damaged | phrase |

## 3. Tagger FX apparatus (S4, `defs/fx_regex.py` — guard inventory)

| Item | Disposition | Survivor / home | Surface |
|---|---|---|---|
| `FX_DO_NOT_MITIGATE_REGEX` ("we do not hedge currency risk") | carried literally | `fx_den_do_not_mitigate` | both — the set itself is the BoW carrier |
| FX context / strict / soft term sets | carried as attestation | cited as evidence on the context and positions records; the sets' BoW surface is the arrays scope's build | BoW |
| `CURRENCY_TERM` crypto/digital/virtual/single-"currency" guards | dropped from this scope, reason named | wrong-sense refusals — home in `falsepos/wrong-sense/` (cross-scope pointer); FX carries no FP mass | phrase (falsepos scope) |
| Forward-rate-agreement block (an IR instrument) | dropped from this scope, reason named | IR scope's instrument; named here so the FX forward forms are never read onto it | — |
| Net-investment-hedge policy-phrasing guard | dropped from this scope, reason named | the policy-phrasing FP form homes in `falsepos/`; the NIH position forms themselves are T20's pair in positions | phrase (falsepos scope) |
| Termination builders / stage regexes (`verb_core`) | carried as attestation | evidence for the events family: `fx_evt_terminated_early`, `fx_evt_settled_early`, `fx_evt_novated`, `fx_evt_matured_on_time` | phrase |

Register rules carried as record law: R-B1 v3 (the CCIRS configurations,
§1 T19/T20), R-B3 v2 (no stated-zero record stands in denials — a filer-
stated zero is not a non-use form, so no zero-quant denial record was
authored), R-B6 (the not-designated state lives in positions —
`fx_pos_not_designated_*`; the dedesignation family carries the event
forms only, plus the pre-2001 substance form `fx_dedesig_pre2001_substance`),
R-B8 (permission is not use — T14), R-B15 (classing by underlying — no FX
record classes by book label), R-A1 (the T10 in-year/none-at-anchor pair),
R-D2 (the AOCI pair `fx_cons_aoci_reclass` / `fx_cons_aoci_residue`).

## 4. Named gaps (named, not filled)

1. **No same-class list conjunction pattern** in the step-3
   `intents/patterns` stock, so no FX record carries a `list` slot; the
   T19 combination and any compounded instrument list for FX wait on a
   patterns-stock addition at the patterns home (step 3 stock, another
   lane's scope).
2. **No USD record** in `entities/underlyings/currencies.json` (the
   reporting currency is not an axis fill), so T13's single-currency
   form carries "U.S. dollars" as a cited `SPECIMEN_LITERAL` span
   instead of a currency entity slot.
3. **Validator interaction (foundations home, out of this lane's
   scope):** the no-bare-literal scan's allowed-key set for
   `templates/` is `{skeleton, caption, heading}` — a declared fixed
   span's `text` is not exempt, so any span the check's own test reads
   as prose-shaped (≥30 chars, sentence-final punctuation) is flagged
   even though spec §4.1 makes the span a declared part of the
   skeleton. This build tiles such segments as head + short-tail span
   pairs under one reason and citation (the tiling rule's standing
   multi-span form); the cure at the validator's home is to exempt the
   `text` key of `fixed_spans` entries. Recorded here so fan-in sees it
   priced, not worked around silently.
4. **Percent-of-exposure and per-country notional measures** (T11/T18)
   ride state slots the contracts do not yet carry (no percent field;
   one notional per position); the records carry the attested aggregate
   forms and the measures land when the state schema grows the fields.

## 5. Lifecycle completeness — FX (plan step 4 check)

| Stage | Cell | Forms |
|---|---|---|
| inception | activity / INITIATE | `fx_act_enter_forwards`, `fx_act_pre2001_deferral`, `fx_act_parent_on_behalf`, `fx_act_subsidiary_placed` |
| holding | positions / HOLD | 15 records, every era carried (pre2001: `fx_pos_pre2001_outstanding`, `fx_pos_combined_surface_pre2001`, `fx_pos_currency_swap_plain`, `fx_pos_futures_held`) |
| change | activity / INCREASE, DECREASE | `fx_act_increase`; `fx_act_offsetting_closeout` |
| exit — early | events / EXIT | `fx_evt_terminated_early`, `fx_evt_novated`, `fx_evt_settled_early` |
| exit — on-time | events / EXIT | `fx_evt_matured_on_time`, `fx_evt_acquisition_forward_realized` |
| dedesignation | dedesignation / DEDESIGNATE | `fx_dedesig_event`; pre-2001 substance form `fx_dedesig_pre2001_substance` |
| discontinuation | events / DISCONTINUE | `fx_evt_discontinued` |
| non-use | denials / NONUSE | absence `fx_den_natural_offsets`; did-not-hold `fx_den_none_open_at_anchor`; denial `fx_den_not_party`, `fx_den_no_exposure`, `fx_den_do_not_mitigate`, `fx_den_trading_denial` |

No FX lifecycle cell stands as a gap. The EXITED_YE proof form is the
priced combination (spec §3.3): an events EXIT record plus the separate
none-at-anchor component (`fx_den_none_open_at_anchor`) — no events
record declares NONUSE, per the category validator's family rule.
`fx_den_trading_denial` carries `grounds: none` by design: it is the
stance family's trading-denial form riding the class's denials family
under the plan's stance ruling, and a trading denial proves no class
state (positions held for hedging stand beside it, T1's own form).

Era axis: era variation is by era-ranged record variants inside the
family files (the pre2001 deferral pair, the fas133 not-designated
variant, the fas161 tabular rows), never by era folders; designation
vocabulary appears in no pre2001 record (era register
`designation_language: false` honored).
