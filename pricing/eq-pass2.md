# EQ cascade — pass 2: the growth queue priced, the tree re-priced (lane 15)

## Findings

- **The EQ growth queue is priced; EQ draws can now size against the set.** Of the 8 acct-cik seed families, one prices as a clean contract leaf (`index_instrument`, the market-index family's combination form), three price as contract-complex spotters that ground only in combination (call spreads, capped calls, ASRs), two price as issuer-side vocabulary that never grounds eq (conversion option liability, call/put warrants — the literal forms are near-dead in this population), one prices as convertible-complex context (bifurcated conversion forms, under R-B7), and one is eliminated as eq evidence (margin loans — dealer/borrowing context in both gold specimens).
- **Two literal acct-cik forms fire zero times in 675 bodies**: `conversion option liabilit*` and `call/put warrants?` (0 population hits, 0 gold hits, every era). They are dead vocabulary as leaves; the families they name live in other surface forms, priced below.
- **The register's growth since pass 1 changes the tree's price.** Pass 1 priced against 10 EQ specimens with zero contract ACTIVE; this pass prices against 232 gold EQ rows present in the corpora (27 ACTIVE_YE / 193 INACTIVE / 3 EXITED_YE / 9 UNRESOLVED). `equity_swap` is the cleanest keep (gold ACTIVE 7, INACTIVE 0, concentrated pre-2001); pass 1's anchoring caveat on `conv_hedge` stands (ACTIVE 1, INACTIVE 2); two pass-1 keeps take their first INACTIVE-side gold fires (`fwd_own_shares`, `purchased_options_stock` — both on the same specimen, §4).
- **Equity-comp is confirmed as context at filing scope, in every era.** The battery's comp composite fires on **675/675 bodies (100%)** — vacuous as a measure, exactly as pass 1 found on the 1,000. `share_based_comp` fires on 24/27 ACTIVE gold rows and 162/193 INACTIVE gold rows; no comp form separates. This is the filing-scope companion to lane 11's eq-window price (92/184 INACTIVE heads vs 4/27 ACTIVE on eq evidence): at either scope the set is a context component, never evidence, and lane 11's eq-window n-grams remain boilerplate specimens (lane 11 pass 4 §B), not candidates.
- **Route of record: local-main (MSI), venue-only.** Pass of record: run `derivative-eq-pass2-20261129-20261129T160632Z`, exit 0. Execution record in §7.

## 1. Basis

- **Gold**: `register/knowns.csv` EQ rows as uploaded with the job — 244 rows by accession, 232 present in the corpora (12 missing, named in the results file). Gold by era × state (present rows): pre-2001 10 ACTIVE / 66 INACTIVE / 1 EXITED; FAS 133 4 / 34 / 0 (+7 UNRESOLVED); FAS 161 1 / 31 / 0 (+2 UNRESOLVED); offsetting 4 / 31 / 1; ASU 8 / 31 / 1. Every cell is below the SPEC §4 floor on the ACTIVE side except none — all prices below are **specimen readings**, named as such; no verdict is calibrated against them.
- **Population**: the gold corpora union — 675 bodies deduped by accession (lane 06's register-bodies store 222, lane 13's seg stores +64 new, lane 02's pre-2001 store +389 new). Era mix is pre-2001-heavy (455 / 675) by construction, so population rates are **not** comparable to pass 1's 1,000-fixture rates; pass 1's population counts stand for shared forms. The 1,000-fixture copy venue-side has been trimmed (both this pass and lane 14's pass 2 record it); the main1000 adoption failed its integrity route and the pass proceeded on the gold corpora, as lane 14's did.
- **Forms priced**: 35 — 16 growth-queue forms across the 8 families (bare acct-cik literals, combination/NEAR variants, and the R-B7 negative leg), 10 pass-1 kept contract forms re-priced, 4 NEAR combinations, the comp context set (3 forms + the battery composite). Script: `pricing/eq_pass2.py`; counts: `pricing/eq-pass2-results.json`.
- **eq.issuer split**: each gold row's `eq.issuer` payload classified present unless its value opens with a found-absent/none form (the register records found-absent under the same key) — 97 of the 232 present gold rows carry issuer instruments present. The split is descriptive: issuer instruments co-occur with contract use (convertible-hedge complexes), so an issuer-present fire is not by itself an error; the family's disposition is what the split informs. Method note in the results file (the run's own key-presence counter was defective and is superseded by this join).

## 2. The growth queue, family by family (gold fires read ACTIVE / INACTIVE / EXITED)

**F1 — Conversion option liability → eliminated as an eq leaf; routed to `eq.issuer` spotting.**
The literal `conversion option liabilit*` fires **0/675** (all eras). The broader `conversion options?` fires on 15 bodies; gold 3 ACTIVE / 4 INACTIVE / 0 EXITED, with 6 of its 7 gold fires on issuer-present rows. The ACTIVE fires are dealer/hedge-complex filings (1047469 FY2010, the FAS 161 era's sole ACTIVE — its grounding is the Note 6 position tables, not a conversion option). Under R-B2/R-B7's carve-out the form names the firm's own issued conversion feature: issuer vocabulary, not a contract the firm enters. **Disposition: eliminated from the eq tree; retained as an `eq.issuer` payload spotter.**

**F2 — Bifurcated conversion forms → carried as convertible-complex context (R-B7); the negative leg eliminated at filing scope.**
`bifurcated conversion options?` fires 1/675 (ASU; gold INACTIVE, issuer-present — an own-note conversion, eq.issuer side under the R-B7 carve-out). `embedded conversion (option|feature|derivative)` fires 8/675; gold 2 ACTIVE / 4 INACTIVE — both ACTIVE fires (1434621 FY2023, 1560327 FY2019) ground on the convertible-note **hedge contracts entered alongside** the embedded feature, not on the feature itself. `no_bifurcation` (the R-B7 non-usage leg) fires 6/675 and on **4 ACTIVE gold rows** — firms with live books state no-bifurcation for other features — so the negative leg is sentence-scoped evidence only and **eliminated as a filing-scope non-use form**. **Disposition: the family spots the convertible complex; it grounds eq only in combination with an entered-contract form (conv_hedge / capped_call / call_spread), never alone.**

**F3 — Call/put warrant instruments → eliminated as leaves; held-warrant spotting stays a read form (R-D6).**
Both literals fire **0/675** in every era. The combination probe `warrant NEAR (held|asset|investment)` @20 fires 140/675; gold 12 ACTIVE / 42 INACTIVE / 3 UNRESOLVED — it does not separate a held warrant (R-D6's present_use leg, specimen 1581760 FY2024) from issued-warrant and plan prose. **Disposition: no leaf; the held/issued distinction remains reader/stage work under R-D6, as the register already prices it.**

**F4 — Call spreads → kept as a contract-complex spotter (thin).**
Fires 2/675, both ASU era; gold 1 ACTIVE / 0 INACTIVE — 1434621 FY2023, whose grounding is its convertible note hedge (a purchased call on own stock): the spread fires inside the hedge complex it belongs to. **Disposition: kept, combination-priced with the convertible complex; specimen-thin (n=1 gold) and named as such.**

**F5 — Capped calls → kept (cleanest queue family after index).**
Fires 5/675 (ASU 4, offsetting 1); gold 1 ACTIVE / 0 INACTIVE — 1560327 FY2019, where the capped calls **are** the filing's eq grounding (entered with counterparties in connection with the note offering; the filing's "not accounted for as derivatives" label does not remove them, per the register's note). **Disposition: kept as a contract leaf, era profile ASU/offsetting only on this basis.**

**F6 — Accelerated share repurchases → kept as a contract spotter; completion/outstanding variants eliminated (R-B10).**
Bare ASR fires 9/675; gold: ACTIVE 1, INACTIVE 3, **EXITED 2 — both EXITED gold specimens in the corpora** (26172 FY2016 Cummins, 60667 FY2024 — entered and settled in-year, the draw specification's completion-vocabulary hunt form). The ACTIVE fire (874766 FY2013) is a permission-only mention ("permitted-method statement", per its register note) inside a filing ACTIVE on index contracts — the bare form spots the family, the anchor read decides the state, exactly R-B10's form. The priced variants fail: `asr_completed` fires 1/675 on an INACTIVE row and on **neither** EXITED specimen (their completion language is table-stated, not completion-verb prose); `ASR NEAR outstanding` fires 3/675, gold 0 ACTIVE / 2 INACTIVE. **Disposition: bare ASR kept; both variants eliminated. For the EXITED hunt, ASR draws ride the bare form + blind read, not the completion leaf** — priced back to lane 13's draw specification (§6).

**F7 — Margin loans → eliminated as eq evidence.**
Fires 5/675 across four eras; both gold fires are one dealer CIK (720005): FY2007 INACTIVE (margin loans inside a dealer's trading/borrowing prose; the filing's derivative tables are other classes) and FY2017 ACTIVE — whose eq grounding is a restricted-stock-unit obligation in its derivative table, **not** the margin loan. `margin loan NEAR derivative/hedge` @20 fires only on the FY2017 dealer body (co-occurrence mass in a derivative-dense filing). No gold specimen grounds eq on a margin loan. **Disposition: eliminated from the eq tree; the form is borrowing/dealer context, available to context sets if a lane wants it.**

**F8 — Market-index forms → bare eliminated to context; the instrument combination kept (R-B12).**
Bare index names fire 336/675 (49.8%); gold 23 ACTIVE / 107 INACTIVE / 2 EXITED — vocabulary mass, context only, as acct-cik itself tiers it (`context_soft`). The combination `index_instrument` (index name + option/future/swap/forward) fires 31/675; gold **5 ACTIVE / 1 INACTIVE / 0 EXITED** — pre-2001 ACTIVE 3 (the 5272/70040 index-futures population), FAS 161 ACTIVE 1 (1047469's position tables), offsetting ACTIVE 1 (874766 — equity index swaps and options are its actual grounding). `index NEAR derivative/hedge` @20 fires 43/675; gold 11 ACTIVE / 8 INACTIVE — a weaker combination, carried as context for the leaf, not a leaf itself. **Disposition: `index_instrument` kept as a contract leaf (the queue's one clean new leaf); bare and NEAR forms are context.**

## 3. The tree re-priced (pass-1 keeps, enlarged register; gold ACTIVE / INACTIVE / EXITED)

| form | pop (675) | gold A/I/E | reading |
|---|---|---|---|
| equity_swap | 25 | 7 / 0 / 0 | cleanest keep; 23/25 pop pre-2001 — the prose-era form |
| equity_derivative | 20 | 4 / 1 / 0 | kept |
| equity_contract | 12 | 6 / 1 / 0 | kept |
| trs | 5 | 2 / 1 / 0 | kept, thin |
| equity_hedge | 2 | 1 / 0 / 0 | kept, thin (its gold fire is FAS 161) |
| conv_hedge | 3 | 1 / 2 / 0 | kept with pass 1's year-anchoring caveat — INACTIVE fires are the subsequent-event/complex-context mechanism |
| fwd_own_shares | 1 | 0 / 1 / 0 | kept with a priced error (§4); R-B10's anchor read is its gate |
| purchased_options_stock | 2 | 0 / 1 / 0 | carried, not kept — its only gold fire is the §4 specimen; needs a positive specimen before it spots |
| variance_vol_swap | 0 | — | carried unpriced on this basis (pass 1: 1/1,000, no specimen fires) |
| own_share_derivative | 0 | — | carried unpriced on this basis (pass 1: 1/1,000, no specimen fires) |

**The EQ tree as it now stands** (detectors per class, combinations as the priced unit): kept leaves — `equity_swap`, `equity_derivative`, `equity_contract`, `trs`, `equity_hedge`, `capped_call`, `index_instrument`; combination spotters (ground only with an entered-contract companion or an anchor read) — `call_spread`, `asr` (bare), the bifurcated/embedded conversion family, `conv_hedge` (anchored); context components (never evidence) — equity-comp set, bare index names, `index NEAR derivative`, caption forms (pass 1); issuer spotters (payload only) — conversion-option and warrant-liability families (pass 1 §3 + F1/F3 here).

## 4. Priced error of record

71824 FY2000 (accession 0000927356-01-000391, eq INACTIVE, looked-and-absent) fires both `fwd_own_shares` and `purchased_options_stock`: the filing's equity-linked content is employee stock options and an issued convertible preferred — the phrases occur in comp/issuer context with no entered contract. This is the two forms' first INACTIVE-side gold fire (pass 1: 0/8 on both) and it prices the R-B12/R-B10 gate: own-share forward and purchased-option phrases spot only with class context (an entered-contract companion or a counterparty/anchor statement); bare, they are carried, not kept. No register row changes — the register already reads the filing correctly; the error is the forms', priced here.

## 5. Context component (equity-comp), per era

Gold fire rates for `share_based_comp` by era (ACTIVE vs INACTIVE heads present): pre-2001 8/10 vs 50/66 · FAS 133 3/4 vs 31/34 · FAS 161 1/1 vs 28/31 · offsetting 4/4 vs 26/31 · ASU 8/8 vs 27/31. `stock_option_bare` and `black_scholes` read the same way (gold totals in the results file). The component's priced role stands as commissioned: the largest INACTIVE-side context family in every era, a combination input (pass 1's Layer-2 derivative-proximity requirement is its working form), never evidence in either direction.

## 6. What this discharges, and what it prices back

- **The EQ growth-queue precondition is discharged**: every queue family now carries a per-(term × era) price and a disposition, so lane 13's draw specification can size EQ draws against the set. Sizing basis for the named FAS 161 ACTIVE cell (stands at 1): the era's gold ACTIVE fired `index_instrument` and `equity_hedge`; the era's draw rides those leaves plus the kept set, 30/100 form, with the paired feature-negative/unselected strata as the specification requires.
- **Priced back to lane 13's draw specification**: the EXITED hunt's completion-vocabulary leaf for equity (its hunt form 2) does not price — `asr_completed` fired on neither EXITED specimen. The stratum's ASR leg should ride the bare ASR form with blind reads; the specification's amendment is lane 13's to make, the price is recorded here.
- **Carried, not closed**: `purchased_options_stock` (needs a positive specimen), `variance_vol_swap` / `own_share_derivative` (unpriced on this basis — the gold corpora carry no body that fires them; pass 1's population rates stand), `equity_linked` adjudication from pass 1 §7 (still owed; its bodies are in the main1000 population, not in these corpora).
- **Convergence line**: inventory of record `harvest/acct-cik-inventory-2026-11-29.md`; this lane's relevant set is recorded in its lane file (jointly with lane 13). Gaps found by this pass against that set: none new — the 8 queue families were the gap, and they are priced above. The queue's CSV rows stand as the queue's record; their disposition is this report.

## 7. Execution record (venue-only)

Job `derivative-eq-pass2-20261129`, caller `derivative-user:eq-pass2`, shape local → local-main (MSI). No compute ran on the Muse VM.

- Run `…T154707Z` — **failed, exit 2**: the venue-side pre-2001 bodylabel copies lane 14's pass 2 adopted have been trimmed; `NO PRE2001 COPY PASSED`. Cure: the pre-2001 store now uploads with the job (`store/pre2001/fixture.sqlite`).
- Run `…T155038Z` — **failed, exit 1**: script defect (extractor `handle_endtag` signature). Fixed in the script of record.
- Run `…T155502Z` — **failed, exit 1**: script defect (context composite missing from the kinds map) after full corpus assembly (675 docs, 232 gold present — the basis figures above are that run's assembly, identical in the pass of record). Fixed.
- Run `…T160632Z` — **complete, exit 0 — the pass of record.** Its results stand at `pricing/eq-pass2-results.json` (venue output tail, RESULTS_JSON line, collected at this seat; the eq.issuer join of §1 applied at assembly and noted in the file).
- The main1000 corpus was unavailable in every run (pass-1 venue copy trimmed); the adoption route reports it and the pass proceeds on the gold corpora — the same disposition lane 14's pass 2 recorded.

## 8. Limits

- All gold prices are specimen readings: no ACTIVE era × eq cell reaches the §4 floor (largest: pre-2001 at 10), and FAS 161 ACTIVE is a single specimen. Kept/eliminated dispositions rest on population behaviour + the gold fires named; a kept leaf with n=1 gold (call_spread, capped_call, equity_hedge) is a spotter with a priced specimen, not a calibrated leaf.
- Population rates are gold-corpus rates (675 bodies, pre-2001-heavy), not the 1,000-fixture population's; cross-pass population comparisons go through pass 1's counts for shared forms.
- 12 gold EQ rows have no body in the corpora (named in the results file) and are unpriced by every form here.
