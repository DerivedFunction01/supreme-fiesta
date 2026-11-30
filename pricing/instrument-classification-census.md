# Instrument-classification census — first verdicts (lane 13, 2026-11-30)

Owner direction 2026-11-30: for every instrument family in the inventory and battery, two
verdicts — (1) is it a derivative at all under the programme's frame, and (2) is its class
the class of its underlying risk. The verdicts land here, in the register's rules/specimen
record. A family failing (1) leaves the battery as a detector and carries as context only;
a family failing (2) is reclassed at the leaf level, with the stage's class attribution
noted where they diverge. The inventory-wide completion follows this file's first verdicts
in the same form: per family — derivative yes/no, class of record, class verdicted,
specimen refs.

**The general rules the verdicts instance.** Classification is by underlying risk, not by
legal form, managing book, or stated purpose (R-B15, stated there as the general rule it
is). An instrument's phrasing class follows its underlying; a second class grounds only
where a construction rule says so (the R-B1 form: a fixed-to-fixed cross-currency swap is
fx by its phrasing, and grounds ir only where the filing frames the contract in
interest-rate terms — the ir grounding is the construction question, never the phrasing's
own class; recorded at lane 11, af2d3e4).

## Named first verdicts

- **Margin loans — NOT a derivative.** A margin loan is a collateralized receivable: a
  loan, not a derivative contract; it exchanges no underlying-contingent settlement and is
  not a usage instance of any class. Seeded under eq in acct-cik; the family **leaves the
  battery as a detector and carries as context only**. Lane 15's eq seed counting under
  the gold-variety commission excludes margin-loan leaves (notified at lane 15's seat
  before its counting, 2026-11-30).
- **NPNS-elected physical forwards — derivative in form, non-usage in the frame.** The
  forward contract is a derivative in form; the NPNS election scopes it out of derivative
  accounting and, under Campbell's frame as the register applies it (R-B9), the election
  prices non-usage: the family stays in the battery as a **nonuse detector** (it detects
  the election), never as a usage grounding. Where it appears as context, its class is its
  underlying commodity's (cp).
- **Own-share forms — the family splits by the filing's classification (the R-B2 line).**
  Freestanding own-share instruments the filing **liability-classifies** are derivatives
  of the issuer for the register and ground eq (R-B2 v3; specimens: Xos 1819493 FY2023,
  corrected at entry; 1005284 FY2009's down-round warrants, catch-up 53).
  **Equity-classified** own-share instruments are the issuer's equity, not its derivative —
  context and `eq.issuer` payload only, never an eq grounding. **Purchased** own-share
  instruments follow the same classification-governs line (R-B2 v4; specimen: Rapid7
  1560327 FY2019). **Silence is not classification** (26172 FY2016: the unclassified ASR
  prices on its stated form under R-B10).
- **Market-index forms — an index is an underlying, not a class.** Index derivatives
  class by the index's underlying risk: equity index → eq; credit index → cr (specimen:
  1628280 FY2018's CDX/CMBX positions, wave-2 adjudication); commodity index → cp; the
  dollar index → fx (specimen: PowerShares DB 1383151 FY2008, DX futures entered fx
  ACTIVE). No leaf classes to "index"; a leaf whose class of record is the index itself
  reclasses to the underlying at the leaf level.
- **Credit-contingent note forms (the R-B15 instances) — derivatives, class cr.** A
  credit-linked note and a bond put whose payout is credit-contingent are credit positions
  in note form: derivative yes, class cr, whatever book holds them or purpose is stated
  (specimens: AIG 5272 FY1997's credit-linked notes, $503.4M, lane 12's hunt keeper;
  Lincoln National 59558 FY1998/FY1999's credit-concern puts). The ASC 815
  credit-risk-contingent-features apparatus is NOT this family — it is corroboration over
  a host book, never a position (lane 12's closure, standing).
- **Currency swaps — fx.** The phrasing's class follows the underlying (fx); an ir
  grounding is the R-B1 construction question only (see the general rules above).

## Completion

The inventory-wide rows (per family: derivative yes/no, class of record, class verdicted,
specimen refs) assemble from `harvest/acct-cik-inventory-2026-11-29.md` and
`harvest/leaf-provenance.json` against the verdicts above and the standing rules; contested
families carry specimen refs, uncontested families carry the rule they instance. On the
census's completion, any leaf-level reclasses it names are entered in the register's record
with the stage's attribution noted where they diverge.

## Completion — inventory-wide rows (assembled 2026-11-30)

One row per instrument family across the battery (`harvest/leaf-provenance.json`, 433 leaves
grouped by stem) and the inventory (`harvest/acct-cik-inventory-2026-11-29.md`, including
its function-level decomposition and the G1–G7 gap families). Columns: family; sources;
derivative verdict under the programme's frame; class of record (the class the
inventory/battery carries it under — both named where they disagree); class verdicted (by
underlying risk); basis — specimen refs where contested, otherwise the standing rule the
row instances. Rows verdicted "context only — leaves the battery as a detector" fail
verdict (1). Apparatus rows are carried so the census is the inventory entire: they are
not instrument families and take no class.

### Interest rate (ir)

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| Interest rate swaps (incl. pay-fixed / receive-fixed leg forms) | battery ir.swap, ir.irs*, ir.swap_agreement(s), ir.near_ir_swap, ir.near_swap_*, ir.nd_swap_near35_*; inventory ir_regex | Yes | ir | ir | Underlying is a rate; the swap_agreement leaves are the documentation form of this family (see contract-form row) |
| Basis swaps | battery ir.basis_swap, ir.tail_basis_swap(s) | Yes | ir | ir | Both legs rate underlyings |
| Amortizing swaps | battery ir.tail_amortizing_swap(s) | Yes | ir | ir | Rate underlying; amortization is a term, not a class |
| Forward-starting swaps | battery ir.forward_starting*, ir.tail_forward_starting_swap* | Yes | ir | ir | Rate underlying; start date is a term |
| Callable swaps | battery ir.nd_callable*, ir.nd_callables* | Yes | ir | ir | Rate underlying; the call is an embedded option on the same underlying |
| Constant maturity swaps | battery ir.nd_cm_*, ir.nd_cms_* | Yes | ir | ir | Rate underlying (a tenor rate) |
| Interest rate caps | battery ir.cap, ir.ircap(s) | Yes | ir | ir | Rate underlying |
| Interest rate floors | battery ir.floor, ir.irfloor(s) | Yes | ir | ir | Rate underlying |
| Interest rate collars | battery ir.collar, ir.ircollar(s) | Yes | ir | ir | Rate underlying |
| Swaptions | battery ir.swaption, ir.tail_swaption(s) | Yes | ir | ir | Option on a rate swap; underlying is the rate |
| Forward rate agreements | battery ir.fra | Yes | ir | ir | Rate underlying |
| Interest rate futures | battery ir.ir_futures | Yes | ir | ir | Rate underlying |
| Interest rate contracts, generic | battery ir.ir_contracts, ir.interest_rate (glue) | Yes | ir | ir | R-B12: prices only with class context, which the ir retrieval supplies |
| Treasury locks, rate locks, lock agreements | battery ir.treasury_lock(s), ir.treasury_rate_lock(s); intake lock family (rate lock(s), lock agreement(s), interest rate lock(s), interest rate lock commitment(s)) | Yes | ir | ir | Underlying is a Treasury yield / rate; lock family per the vocabulary-intake specification (lane 14, d285131) |

### Foreign currency (fx)

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| Currency swaps | battery fx.currency_swap(s), fx.near_currency_swap | Yes | fx | fx | Named verdict above (currency swaps — fx); an ir grounding is the R-B1 construction question only |
| Cross-currency (interest rate) swaps | battery fx.cross_currency; inventory fx_regex cross/multi-currency compounds | Yes | fx | fx, with ir co-grounding per construction | R-B1 v3: a named CCIRS double-grounds; fixed-to-fixed grounds ir only on interest-rate framing (specimens 26780 FY2017, 102729 FY2022); a merely currency-named swap beside an express no-rate-swaps statement grounds fx alone (specimen Heinz 46640 FY1998) |
| FX forwards | battery fx.fx_forward(s), fx.currency_forward, fx.forward_currency_exchange, fx.near_currency_forward | Yes | fx | fx | Currency underlying |
| Non-deliverable forwards | battery fx.ndf; inventory fx_regex forward-types family | Yes | fx | fx | Currency underlying; cash settlement in a third currency is a settlement term |
| Participating forwards | battery fx.nd_partfwd*, fx.nd_partfwds*, fx.tail_participating_forward(s) | Yes | fx | fx | Currency underlying; participation is a payout term |
| Currency options | battery fx.currency_option | Yes | fx | fx | Currency underlying |
| FX contracts, generic | battery fx.fx_contract(s), fx.fx_contract, fx.near_currency_contract, fx.near_fx_notional, fx.fc_derivatives, fx.fc_hedge_contracts, fx.fce_contracts, fx.fcf_contracts | Yes | fx | fx | R-B12: prices only with class context, which the fx retrieval supplies |
| Currency underlyings and names | battery fx.cur_* (12 specifics), fx.currency, fx.foreign_currency, fx.foreign_exchange, fx.exchange_rate_risk, fx.fc_risk; inventory fx_regex currency-name family + CURRENCY_TERM guard | No — underlyings/context, not instruments | fx | fx (context) | A currency name names the underlying, not a contract; the leaves detect fx context. Context only as detectors of positions |
| Net investment hedge forms | inventory fx_regex specific phrases | No — designation form over fx positions, not an instrument | fx | fx (context) | The instruments are the fx contracts above; the form designates them against a net investment |

### Commodity (cp)

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| Commodity futures | battery cp.commodity_futures | Yes | cp | cp | R-B11: grounds usage on the filer's stance as a party, not on CFTC-frame mentions (specimens Bonanza Goldfields 1439264, Dean Witter 737000) |
| Commodity forwards | battery cp.commodity_forwards | Yes | cp | cp | Commodity underlying; NPNS-elected instances are non-usage under the named NPNS verdict above (specimens 1481792 FY2022, 927632 FY2000) |
| Commodity swaps | battery cp.commodity_swap(s) | Yes | cp | cp | Commodity underlying |
| Commodity contracts, generic | battery cp.commodity, cp.commodity_contract(s), cp.commodity_derivative(s), cp.near_comm_*, cp.near_deriv_comm, cp.commodity_price_risk | Yes | cp | cp | R-B12: prices only with class context, which the cp retrieval supplies |
| Named commodity underlyings | battery cp.com_* (16 specifics); inventory cp_regex pattern components; intake adds cotton | No — underlyings, not instruments | cp | cp (context) | A commodity name names the underlying; the intake's name × derivative-type NEAR matrix pairs each name with a contract form |
| Zero-cost / costless collars | battery cp.zero_cost_collar*, gen.tail_costless_collar(s) | Yes | cp (battery cp leaves) and class-free (gen tail) — both named | The underlying's class, at the leaf level | A collar is a form; R-B15's form principle. The cp leaves stand where the collar's underlying is a commodity; the gen forms class by context (R-B12). Hyphenated surface forms are load-bearing (R-S2) |

### Credit (cr)

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| Credit default swaps (single-name) | battery cr.cds, cr.cds_pl, cr.cds_acronym, cr.credit_default, cr.near_credit_swap, cr.nd_cds_*, cr.ndv_cds_* (verb-form compositions), cr.near_cds_notional | Yes | cr | cr | Payout is credit-contingent (R-B15) |
| CDS indices | battery cr.cds_index; inventory cr_regex context — indices (CDX, iTraxx, Markit CDX) | Yes | cr | cr | Named verdict above (market-index forms): the index's underlying is credit (specimen 1628280 FY2018) |
| Basket default swaps | battery cr.basket_default_swap; inventory cr_regex prefix compositions | Yes | cr | cr | Credit-contingent payout over a basket of reference credits |
| First-to-default swaps | inventory cr_regex prefix compositions (first-to-default × default/linked/based/protection) | Yes | cr | cr | Credit-contingent payout |
| Credit derivatives, generic | battery cr.credit_derivatives; inventory cr_regex core prefix compositions (credit × default/linked/based/protection over the core bases) | Yes | cr | cr | R-B15; R-B12 context supplied by the cr retrieval |
| Credit-linked notes and credit-linked debt | battery cr.credit_linked, cr.credit_linked_pl, cr.credit_linked_unhyph; inventory cr_regex specific instrument phrases | Yes | cr | cr | Named verdict above (R-B15 instances; specimen AIG 5272 FY1997) |
| Credit-contingent bond puts | register specimen family (no battery leaf drawn) | Yes | grouped inside another class's subtotal in the specimen filing (book presentation) | cr | Named verdict above (R-B15 instances; specimens Lincoln National 59558 FY1998/FY1999) |
| CDS contract terms (reference entity / obligation; protection bought / sold) | battery cr.near_ref_entity, cr.near_ref_obligation, cr.near_cds_prot_bought, cr.near_cds_prot_sold; inventory cr_regex CDS mechanics | No — terms of the CDS family, not instruments | cr | cr (context) | They name a CDS's referents and sides; context for the CDS row |
| Risk participations and swap participations | battery cr.risk_participation(s), cr.swap_participation(s), cr.near_participation_swap, cr.protection_contract | CONTESTED | cr | — | Question: is a risk / swap participation a derivative position of the participant under the programme's frame, or a participation interest in another's loan or swap that carries as context only? The sources price the family's EFTS mass (RPA phrases 1,822 / 1,002 documents; the bare NEAR leaf 752 / 105 in FY2001–08; swap-participation phrases era-empty) and its register-side form (P_general stands, lane 14 pass 3, 2545a00) but nowhere settle the participant-side derivative question; no verdict is guessed |

### Equity (eq)

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| Equity swaps | battery eq.equity_swap(s), eq.near_equity_swap | Yes | eq | eq | Equity underlying; R-D8 (a total return swap on equities is this family in substance — see total return row) |
| Equity forwards (third-party shares) | battery eq.equity_forward(s), eq.near_equity_forward | Yes | eq | eq | Equity underlying; own-share forwards are the R-B10 row below |
| Total return swaps | battery eq.total_return_swap(s); inventory cr_regex broad terms carry "total return" | Yes | eq (battery) / cr broad-term context (inventory) — both named | The referenced underlying's class, at the leaf level | R-B15: the payout follows the referenced asset — a TRS on equities classes eq, on a loan/bond/credit classes cr. Neither source's placement governs; the stage judges the retrieved class only (R-D8), so the leaf-level reclass binds the battery and stage attribution is recorded per span at pricing |
| Held warrants and held equity options | battery eq.gq_warrant_near_held, eq.near_warrant_deriv | Yes | eq | eq | R-D6 v2: a warrant held on another firm's stock is eq present use, carrying not a condition (specimens 1581760 FY2024; 912544 FY2010). Assembly divergence: the priced stage assembly (register v6) still carries R-D6 v1's "carried as an asset" phrasing — named in RULES, corrected at gold entry |
| Call spreads | battery eq.gq_call_spread(s); inventory eq_regex seeds | Yes | eq | eq | Option combination on an equity underlying |
| Capped calls | battery eq.gq_capped_call(s); inventory eq_regex seeds | Yes, split | eq | eq where the underlying is another's shares or an index; eq.issuer where a purchased own-share form is equity-classified | R-B2 v4: the classification-governs line reaches purchased own-share instruments (specimen Rapid7 1560327 FY2019 — equity-classified purchased capped calls are the issuer complex, not a held eq position) |
| Accelerated share repurchases | battery eq.gq_asr, eq.gq_asrs, eq.gq_asr_completed, eq.gq_asr_near, eq.gq_asr_near_outstanding; inventory eq_regex seeds | Yes | eq | eq | R-B10's ASR-inclusive boundary: an ASR the firm enters as a party is an own-share contract entered, eq present use while outstanding (Cummins specimens per R-B10); the completed forms are the historical/exited shape of the same family. Silence is not classification (26172 FY2016 prices on stated form) |
| Own-share forwards (entered contracts) | register family (R-B10); no dedicated battery leaf | Yes | eq | eq | R-B10: a forward purchase on own shares entered with a named counterparty is eq present use (specimen Kansas City Southern 54480 FY1996); the issued-instrument side is the next row |
| Issuer warrants and freestanding own-share written forms | battery eq.gq_call_warrant(s), eq.gq_put_warrant(s), eq.gq_call_warrant_near, eq.gq_put_warrant_near, eq.warrant_liability, eq.warrant_liabilities, eq.warrants_outstanding; inventory eq_regex seeds (call/put warrants as instruments) | Yes, split by the filing's classification | eq | Liability-classified freestanding forms ground eq; equity-classified forms reclass to the eq.issuer payload, out of the class | Named verdict above (own-share forms; R-B2 v2/v3). Specimens: 1819493 FY2023 and 1390478 FY2015 (liability class grounds); 1818382 FY2023 (both classes in one filing — the row prices the liability class alone); 56701 FY2004 written put (freestanding limb); Galena FY2015 / Humacyte FY2023 (equity-classified, issuer side). Assembly divergence: the priced stage assembly still carries R-B2 v1's issuance-alone sentence — named in RULES, stage eq readings on these spans diverge until a reassembly is priced |
| Conversion features in own-issued instruments | battery eq.gq_conv_option_liab(s), eq.gq_conv_option_any(s), eq.gq_conv_option_any_near, eq.gq_embedded_conv(s), eq.gq_bifurcated_conv_deriv, eq.gq_bifurcated_conv_option(s); inventory eq_regex seeds (conversion option liability, bifurcated conversion) | The bifurcated form is a derivative liability of the issuer; the family is not an eq position | eq | eq.issuer — out of the eq class | R-B7 carve-out with R-B2: an embedded conversion in the firm's own issued instruments stays eq.issuer regardless of bifurcation (specimens 1376804 FY2016, 1712543 FY2021; Xos 1819493 FY2023's embedded debenture derivative) |
| Bifurcated embedded derivatives (third-party hosts) | inventory derivative apparatus (R-B7 family); register specimens | Yes | classed by host context in the sources | The underlying's class, with the embedded payload key | R-B7 bifurcated limb: embedded is a difference of form, not of kind (specimen NJR 356309 FY2012 — park-and-loan gas-borrowing embedded derivative, cp underlying) |
| Non-bifurcated embedded features | battery eq.gq_no_bifurcation | No position exists — the feature was never separated from its host | eq (seed placement) | No class — a non-usage detector | R-B7 not-bifurcated limb: "no embedded derivatives required bifurcation" is non-usage, not looked-and-absent |
| Embedded derivatives on non-class underlyings | register specimen family (R-B7) | Yes (where bifurcated and carried) | no class in the sources | No class — recorded as non-class positions, grounding no class state | R-B7: underlyings outside the five classes (revenue, contingency, change-of-control) — specimens Humacyte 1818382 FY2023 (revenue-interest put), Veru 863894 FY2023 (change-of-control) |
| Market-index forms | battery eq.gq_index_bare, eq.gq_index_bare_near, eq.gq_index_instrument_fut, eq.gq_index_instrument_opt, eq.gq_index_near_deriv; inventory eq_regex seeds | Yes | eq | The index's underlying class, at the leaf level — reclassed | Named verdict above (market-index forms): equity index → eq (stands), credit index → cr, commodity index → cp, dollar index → fx (specimen PowerShares DB 1383151 FY2008) |
| Margin loans | battery eq.gq_margin_loan, eq.gq_margin_loans, eq.gq_margin_loan_near, eq.gq_margin_loan_near_deriv; inventory eq_regex seeds | **No — context only — leaves the battery as a detector** | eq | No class | Named verdict above (margin loans — NOT a derivative) |
| Stock options | battery eq.stock_options; inventory eq_regex valuation guards | CONTESTED | eq | — | Question: does the family's filing population name options the firm holds or writes as positions, or employee-compensation instruments? The sources split: the stage's skeleton reads compensation/option-plan content as false_friend and R-D3 prices valuation/plan mechanics as policy language, while the leaf sits in the eq battery unpriced on the distinction; no specimen in the sources settles which population the leaf's hits belong to |
| Valuation-model forms | battery eq.black_scholes, eq.monte_carlo, eq.option_pricing_model | No — methodology text, not instruments | eq | No class — context only | R-D3: fair-value hierarchy and valuation-methodology text is false_friend family; the forms name how instruments are valued, never a position |
| Equity contracts, generic | battery eq.equity_derivative(s), eq.near_equity_contract, eq.equity_price_risk | Yes | eq | eq | R-B12: prices only with class context, which the eq retrieval supplies |

### Crypto (the R-B14 fold)

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| Strict crypto-instrument derivatives | battery crypto.bitcoin_future(s), crypto.crypto_derivatives, crypto.cryptocurrency_derivatives, crypto.near_bitcoin_futures, crypto.near_crypto_deriv; inventory crypto_regex strict set | Yes | crypto | **cp, with the cp.crypto flag — reclassed** | R-B14: crypto is not a class; a derivative on a crypto underlying is commodity-derivative use (specimen 1471824 FY2025, entered cp ACTIVE_YE under R-B14) |
| Crypto spot holdings and mention mass | battery crypto.bitcoin, crypto.ethereum, crypto.cryptocurrency, crypto.crypto_term, crypto.digital_asset(s), crypto.digital_currency, crypto.digital_tokens, crypto.stablecoin, crypto.virtual_currency, crypto.blockchain, crypto.distributed_ledger, crypto.smart_contracts | **No — context only — leaves the battery as a detector** | crypto | No class | R-B14: asset holdings are holdings, not derivative use, and the mention mass is not priced; smart contracts and ledger terms name no financial instrument at all |

### Generic and cross-class forms (gen battery, generator pools)

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| Generic forwards | battery gen.forward | Yes | gen (class-free) | The underlying's class, by context at pricing | R-B12: a bare generic term spots nothing on its own (specimen: pooled "forward contracts" reading as IR/FX prose inside CP, lane 06's CP passes) |
| Generic futures | battery gen.futures | Yes | gen (class-free) | The underlying's class, by context | R-B12, as above |
| Generic options | battery gen.option | Yes | gen (class-free) | The underlying's class, by context | R-B12, as above |
| Deferred forwards (incl. spot deferred forwards) | battery gen.tail_deferred_near_forward, gen.tail_spot_deferred_forward | Yes | gen (class-free) | The underlying's class, by context | A forward form; deferred delivery is a term, not a class |
| Activity NEAR compositions | battery gen.nd_deriv_act_*, gen.nd_futures_act_*, gen.nd_swap_act_* (NEAR over fair-value / notional anchors) | The named bases are derivatives; the leaf is a composition, not a family | gen (class-free) | The named base's underlying class, by context | R-B12 combination form: generic bases price only in combination with class context and an anchor |
| Contracts for difference | battery gen.tail_cfd_term, gen.tail_contract_for_difference(s) | Yes | gen (class-free) | The underlying's class | A CFD is a form, not an underlying; R-B15's form principle |
| Asian options | battery gen.x_asian_option(s), gen.x_asian_near | Yes | gen (class-free) | The underlying's class | Averaging is a payout term |
| Barrier options (incl. knock-in / knock-out forms) | battery gen.x_barrier_option(s), gen.x_barrier_near, gen.x_knockin_option, gen.x_knockout_option | Yes | gen (class-free) | The underlying's class | The barrier is a payout term |
| Binary options | battery gen.x_binary_option(s) | Yes | gen (class-free) | The underlying's class | Fixed-payout form |
| Digital options | battery gen.x_digital_option(s) | Yes | gen (class-free) | The underlying's class | Fixed-payout form |
| Lookback options | battery gen.x_lookback_option(s), gen.x_lookback_near | Yes | gen (class-free) | The underlying's class | Extremum-lookback is a payout term |
| Strike-price terms | battery gen.x_strike_price(s), gen.x_strike_near | No — a term of an option, not an instrument | gen (class-free) | No class — context only | A strike names a contract term; context for the option families |
| Weather derivatives | battery gen.weather_derivatives | CONTESTED | gen (class-free) | — | Question: is a weather index (temperature / precipitation) an underlying inside the five classes — cp by analogy to commodity underlyings — or outside them, standing as a non-class position in the R-B7 form? No specimen in the sources prices a weather position |
| Forward freight agreements | battery gen.forward_freight | CONTESTED | gen (class-free) | — | Question: is a freight rate a commodity underlying (cp) under the programme's frame, or a transport-service price outside the five classes (non-class, R-B7 form)? No specimen in the sources prices a freight position |
| Trading collar / trading option forms | battery gen.tail_trading_collar(s), gen.tail_trading_option(s), gen.tail_trading_collar_near, gen.tail_trading_option_near; generator TRADING_BASES | Yes | gen (class-free); inventory carries the forms inside the trading-purpose family (G1) | The underlying's class | "Trading" names a purpose, and purpose does not classify (R-B15; R-B8's family boundary); the collar/option forms class by underlying |
| Generator "special" forms | battery gen.tail_special_futures, gen.tail_special_other, gen.tail_special_swap, gen.tail_special_spread (+ near forms); generator Groups pools (undrawn terms of record) | CONTESTED | gen (class-free) | — | Question: do the generator's "special *" compositions name instrument families in filing prose, or are they generator artefacts (a pool adjective crossed with a base) with no filing-side family behind them? The inventory records them as undrawn pool terms; no source prices a filing specimen under the "special" form |
| Core option | battery gen.tail_core_option, gen.tail_core_option_near; generator Groups pools (undrawn term of record) | CONTESTED | gen (class-free) | — | Question: as the special forms — does "core option" name a filing-side instrument family, or a generator pool artefact? No source prices a specimen |
| Activities forms | battery gen.tail_derivative_activities, gen.tail_futures_activities, gen.tail_swap_activities; generator activities suffix | No — activity nouns, not instruments | gen (class-free) | No class — context only | The forms name that activity occurred, never a contract; context for the class families |

### Settled-verdict families carried for completeness

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| NPNS-elected physical forwards | register family (R-B9); inventory contract/physical-delivery forms | Derivative in form — non-usage in the frame | cp (context) | cp as context; grounds no state | Named verdict above (NPNS): the family stays in the battery as a nonuse detector (specimens 1481792 FY2022, 927632 FY2000) |
| ASC 815 credit-risk-contingent features | register family (lane 12's hunt); inventory G4-adjacent documentation surface (creditdq.context) | **No — not a position family; context only** | cr-adjacent in the hunt's record | No class — corroboration over a host book | Named verdict above (credit-contingent note forms, closing note) and lane 12's closure: the apparatus is own-rating collateralization/termination machinery over the whole book, consequence collateral or termination, never a credit payout (0 of 7 specimens); it joins the creditdq.context corroboration family |

### Apparatus and context families (the inventory entire)

| Family | Sources | Derivative? | Class of record | Class verdicted | Basis |
|---|---|---|---|---|---|
| Generic derivative vocabulary | battery gen.derivative, gen.deriv_instruments, gen.deriv_contracts, gen.deriv_fin_instruments, gen.hedging_instruments, gen.derivatives_and_hedging, gen.hedge, gen.hedging, gen.risk_management, gen.entered_into, gen.counterparty, gen.outstanding, gen.notional, gen.fair_value, gen.deriv_assets, gen.deriv_liabilities | No — vocabulary and anchors, not instruments | gen (class-free) | No class — composition context | R-B12: these terms are inputs to combination pricing, never priced verdict forms |
| Designation apparatus | battery gen.designated, gen.designated_hedging_instr, gen.not_designated_hedging_instr, gen.cash_flow_hedge, gen.cash_flow_hedges, gen.hedge_accounting; inventory verb_regex designation forms | No — designation state over positions, not an instrument | gen (class-free) | No class — context | The instruments are the class families; designation is their accounting state (checklist Section 2's designation row) |
| Dedesignation apparatus | battery gen.dedesignated, gen.dedesignation, gen.no_longer_designated, gen.discontinued_hedge_acct, gen.near_dedesig_hedge | No — event forms, not instruments | gen (class-free) | No class — flag evidence | R-B6: the dedesignated flag records a dedesignation event; "not designated" is never "dedesignated" |
| Termination / expiration apparatus | inventory verb_core + verb_regex termination apparatus; the generator's termination inventory (29 of 30 phrases absent from the counted set) | No — event forms, not instruments | no class in the sources | No class — EXITED-side evidence forms | Checklist Section 2's termination row: the forms evidence closure inside a class verdict, never a class of their own |
| Settlement forms | inventory lifecycle apparatus (checklist Section 2) | No — event forms | no class in the sources | No class — evidence forms inside EXITED specimens | As the termination row |
| Nonuse / absence apparatus | battery gen.zero_fv_*, gen.zero_not_*; inventory verb_core negation apparatus, derivative_lib denial target, lane 11's NU leaves | No — absence statements, not instruments | gen (class-free) | No class — nonuse detectors | R-B3 v2: a filer-stated zero is not INACTIVE evidence (lane 11's zero probe: 13 hits in 9 filings, zero grounding an INACTIVE row); R-D5's explicit-non-use forms are the family's priced limb |
| AOCI and reclassification forms | battery gen.accum_oci, gen.aoci_accum_income, gen.aoci_accum_loss, gen.oci, gen.reclass_adjustment(s), gen.reclassed_out_of_aoci, gen.reclass_out_of_aoci, gen.amounts_reclassed_aoci, gen.near_reclass_aoci | No — statement-location apparatus (G2) | gen (class-free) | No class — context | Inventory G2: where a derivative outcome lands is reporting geography, not an instrument |
| Statement-location compositions and significance forms | battery gen.sig_* (included / recognized / recorded / reflected / reported × earnings / equity / income, sig_statement_operations); inventory prefilter_evidence BALANCE_SHEET_LOCATIONS × FINANCIAL_OUTCOME_VERBS, FAIR_VALUE_TERMS, TRADING_VALUE_TERMS (G2) | No — reporting apparatus | gen (class-free) | No class — context | Inventory G2, as above |
| Trading-purpose apparatus | inventory trading_regex TRADING_CORE_TERMS × TRADING_BASES (G1) | No — purpose apparatus | no class (its own family, never folded into a class, per the inventory) | No class — context | R-B15 / R-B8: purpose does not classify; the bases it composes with class by underlying (see trading collar / option row) |
| Adoption-impact clauses | inventory acct_std second half: ADOPTION_VERBS_*, IMPACT_*, EFFECT_*, ASSESSMENT_* (G3) | No — transition clauses, not instruments | no class in the sources | No class — context | R-D3 / R-D4 territory: adoption and no-material-effect statements are policy/transition language |
| Contract and documentation forms | inventory contract.py CONTRACTUAL_KEYWORDS_* (G4); battery ir.swap_agreement(s) as the class-placed instance | No — documentation, not instruments | ir for the battery's swap-agreement leaves; no class for the inventory family | No class — documentation context | Inventory G4: ISDA / master / netting documentation is downstream documentation-context evidence; the priced slice is creditdq.context over a host book |
| Hypothetical / illustration forms | inventory hypo.py HYPOTHETICAL_* (G5) | No — illustration clauses, not instruments | no class in the sources | No class — context (elimination asset) | R-D4: hypothetical/sensitivity illustration is potential_only apparatus, never a position |
| Misc volatility / variance and property forms | inventory misc_regex (G6) | No — miscellany around risk prose, as inventoried | no class in the sources | No class — context | No variance- or volatility-swap leaf stands in either source; if one is drawn, its verdict is taken then, not guessed here |
| Reference / incorporation forms | inventory refer.py EXHIBIT_NOUNS, reference forms (G7) | No — reference nouns, not instruments | no class in the sources | No class — document-set routing context | Inventory G7: recall use is document-set routing (R-B4's mechanism), not usage evidence |
| Regulatory context | inventory regul.py | No — regulatory prose | no class in the sources | No class — context | Lane 09's scoped set; boilerplate passes price regul forms as context (checklist Section 2) |
| Accounting-standard context | inventory acct_std standard-id half (FAS 133 / ASC 815 identifiers) | No — standard citations, not instruments | no class in the sources | No class — context | Citations name the accounting frame, never a position |
| Exclusion and guard sets | inventory exclusion_regex; per-class DO_NOT_MITIGATE sets; ir LIBOR-transition exclusion; cp non-derivative-commercial and product-catalogue exclusions; eq equity-comp exclusion; fx CURRENCY_TERM guard | No — guard apparatus | per-class placement in the sources | No class — guards | Inventory stripper apparatus: provenance state (a) inherited-unprovenanced for every guard until a named pass prices a named set (lanes 09/03) |
| Prefilter taxonomy and evidence sets | inventory prefiltered_lib EvidenceReason / NoiseReason sets; prefilter_evidence term sets; prefilter_tagging counterparty-policy terms | No — tagging apparatus | no class in the sources | No class — apparatus | The taxonomy tags spans; it names no instrument |
| Subjects and self-reference forms | inventory shared_context SUBJECTS, determiners, comparison phrases; register SELF-REFERENCE.md (8 forms) | No — attribution apparatus | no class in the sources | No class — apparatus | R-B12: subject attribution is one of the context forms a generic term prices with (specimens: the Bank 97/487 bodies, the Fund 29/487) |
| Verb apparatus | inventory verb_core verb classes, verb_regex compositions | No — verb forms, not instruments | no class in the sources | No class — apparatus | Verbs compose the class families' phrases; the negation limb is carried in the nonuse row |
| Table apparatus | inventory table_definitions.py (GenericTable, HTMLTableConverter) | No — layout apparatus | no class in the sources | No class — apparatus | The inventory's own account: zero term families; its ground is the table-era work, not an EFTS vocabulary test |
| Composition and glue vocabularies | inventory derivative_lib GLUE_MAP sets; fx_regex context sets (core / accounting / transaction / risk / debt) and FX risk glue; cr_regex broad context terms and CR risk glue | No — context term sets, not instruments | per-class placement in the sources | No class — composition context | The inventory carries derivative_lib's families as compositions and glue, not class vocabulary of its own; the checklist carries the unions and routing as compositions, not test units |
| Builder mechanisms | inventory regex_lib (alternation, restriction, compound builders; SENTENCE_SPLIT_PATTERN) | No — mechanisms, not instruments | no class in the sources | No class — apparatus | The inventory's own account: no term vocabulary; the families are mechanisms, carried as mechanisms — the restriction builder is the mechanism the guard sets ride |

### Stage attribution divergences named by this census

- **Own-share eq rows** (issuer warrants; capped calls; held warrants): the priced stage
  assembly (register v6) carries R-B2 v1's issuance-alone sentence and R-D6 v1's
  "carried as an asset" phrasing, so stage eq readings on these families diverge from the
  verdicted rows until a reassembly is priced; the divergences are named in RULES at
  R-B2 and R-D6 and readings correct at gold entry.
- **Total return swaps**: the stage judges the retrieved class only (R-D8), so a TRS span
  retrieved under eq decides as eq whatever its referenced asset; the leaf-level reclass
  above binds the battery, and any stage-vs-verdict divergence is recorded per span when
  the family is priced.
- All other reclassed rows (crypto-instrument derivatives to cp; market-index forms to
  the underlying's class) are battery-side acts with no stage divergence named in the
  sources: the crypto probe's certified cells already stand under cp, and index spans
  carry their underlying in the retrieved context.

## Addendum — slot-class divergences in the generator's configs (lane 03, 304d780)

Named from `mining/slot-class-divergences.md` against the census's verdicted classes:
(1) **Cross-currency interest-rate swaps** are generated in BOTH the ir slot (ir_regex
line 80, core term) and the fx slot (fx_regex line 30); by underlying risk they are fx,
and the counted battery already classes currency forms fx throughout (20 leaves) — the
owner's instance, confirmed in the generator's own configs. The ir slot's copy is a
divergence of record, not a class. (2) **Basis swaps** sit in the ir slot, but
cross-currency basis is fx — the unqualified form over-claims; the single-currency form
stands ir. (3) **Total return swaps** sit in the eq slot (eq.total_return_swap),
underlying-open: credit TRS is cr, commodity TRS is cp — the census's leaf-level reclass
applies. Aligned cases checked and named as NOT divergences: single-currency forms in ir
stand; eq's commodity/energy/gold literals are lookbehind restrictions excluding cp
indices from EQ_INDICES, not claims. Lane 03's growth sets assert no slot classes (gen
throughout, the generator-pool open-underlying compounds included); the discovery cycle's
seed inventory takes this census's verdicted classes.
