# EQ cascade — pass 1 pricing (lane 15)

## Findings

- **EQ contracts are rare in prose and phrase-tight.** The contract forms (total return swaps, equity swaps/forwards, forwards on own shares, ASRs, capped calls, call spreads, variance swaps) each fire on 0.1–2.0% of the 1,000-body prose population, and none fires on any of the 8 INACTIVE register specimens except through three priced mechanisms below. The wide forms are the noise: `equity_linked` (8.1%) and bare `hedge transactions` (7.2%).
- **The register currently holds zero ACTIVE EQ-contract specimens.** All 10 EQ specimens were priced: 2 ACTIVE_YE + 8 INACTIVE. Under the CORE.md ruling (warrants/convertibles are issuer instruments, not EQ), both ACTIVE specimens — Galena (CIK 1390478, FY2015) and Humacyte (CIK 1818382, FY2023) — are issuer-instrument positives, not contract keeps. Contract-form precision against ACTIVE ground truth is therefore **unmeasurable this pass**; what is priced is population rate + INACTIVE-side error.
- **Compensation contamination is a flood with zero discriminating power, priced separately in §4.** Bare `stock options` fires on 85.5% of bodies, `share/stock-based compensation` on 78.1%, bare `warrants` on 77.3%, Black-Scholes on 61.3%. Every one of the 10 specimens — ACTIVE and INACTIVE alike — fires 3–9 of the 10 contamination forms. No contamination form separates anything; separation comes only from derivative-context requirements (§5).
- **Issuer instruments are a large, clean, separately-tracked category** (§3): the warrant-liability family fires on up to 6.6% of bodies, and `warrant_classified_liab` is specimen-clean (2/2 ACTIVE issuer specimens, 0/8 INACTIVE). These are counted and reported, never EQ keeps, never dropped.
- **Table-transfer answer: yes on both halves.** Caption-shaped compounds fire in prose — `derivative liabilit*` on 18.9% of bodies, `warrants outstanding` on 13.0%, gain/change-in-fair-value-of-warrant on 4.1% — because 10-K bodies carry the fair-value tables' captions as body text. Their NEAR forms are EFTS-expressible: every priced NEAR pair is a flat two-operand NEAR whose operands are single terms or short phrase leaves; no nesting is required. Two NEAR forms separate the issuer specimens cleanly (`near_warrant_derivative` 11.2% of bodies, 2/2 vs 0/8; `near_warrant_level3` 6.0%, 2/2 vs 0/8).
- **Route of record: local-main (MSI).** Both successful runs executed on local-main via the venue runner's local jobs route; no local-VM execution, no Colab overflow needed (MSI was not saturated). Venue failure/fix history in §8.

## 1. Basis

- Population: the 1,000 10-K fixture bodies (`fix-renderer-10k-htm/fixture.sqlite`, SHA-256 verified on-venue before each successful run), stripped to prose text. Era mix: ASU 2017-12 405, offsetting 225, FAS 133 212, FAS 161 157, pre-133 1 — era splits for pre-133 are meaningless at n=1 and are not interpreted.
- Ground truth: `register/knowns.csv` EQ rows as committed at pass time — **10 specimens** (2 ACTIVE_YE, 8 INACTIVE), all 10 present in the fixture population by accession, so every specimen check is a direct body read, not a join estimate.
- Forms priced: 47 — 18 contract candidates, 5 issuer-instrument candidates, 3 caption forms, 10 contamination forms, 2 battery composites, 9 token-NEAR pairs. Script: `pricing/eq_pass1.py`; counts: `pricing/eq-pass1-counts.json` (pass of record) and `pricing/eq-pass1-counts-run1.json` (first venue run, NEAR-defective — see §8).
- Independence: forms were authored from `battery/eq.json` and the register only; no classifier-side set was imported.

## 2. Per-form counts

Specimen columns read against the register's labels as written (ACTIVE = the 2 warrant-liability positives; §3 re-reads them under the ruling).

| form | kind | docs | % | ACTIVE fired | INACTIVE fired |
|---|---|---|---|---|---|
| trs | candidate | 11 | 1.1% | 0/2 | 0/8 |
| equity_swap | candidate | 13 | 1.3% | 0/2 | 0/8 |
| equity_derivative | candidate | 18 | 1.8% | 0/2 | 0/8 |
| equity_linked | candidate | 81 | 8.1% | 0/2 | 0/8 |
| equity_linked_notes | candidate | 52 | 5.2% | 0/2 | 0/8 |
| fwd_own_shares | candidate | 1 | 0.1% | 0/2 | 0/8 |
| asr | candidate | 20 | 2.0% | 0/2 | 0/8 |
| capped_call | candidate | 10 | 1.0% | 0/2 | 0/8 |
| call_spread | candidate | 4 | 0.4% | 0/2 | 0/8 |
| conv_hedge | candidate | 9 | 0.9% | 0/2 | 1/8 |
| hedge_transactions_bare | candidate | 72 | 7.2% | 0/2 | 2/8 |
| index_instrument | candidate | 19 | 1.9% | 0/2 | 0/8 |
| equity_option | candidate | 22 | 2.2% | 0/2 | 1/8 |
| variance_vol_swap | candidate | 1 | 0.1% | 0/2 | 0/8 |
| equity_contract | candidate | 12 | 1.2% | 1/2 | 0/8 |
| equity_hedge | candidate | 5 | 0.5% | 0/2 | 0/8 |
| own_share_derivative | candidate | 1 | 0.1% | 0/2 | 0/8 |
| purchased_options_stock | candidate | 6 | 0.6% | 0/2 | 0/8 |
| warrant_deriv_liab | candidate | 13 | 1.3% | 1/2 | 0/8 |
| warrant_liab | candidate | 66 | 6.6% | 2/2 | 1/8 |
| warrant_classified_liab | candidate | 29 | 2.9% | 2/2 | 0/8 |
| warrant_accounted_liab | candidate | 13 | 1.3% | 1/2 | 0/8 |
| embedded_conv | candidate | 35 | 3.5% | 0/2 | 0/8 |
| cap_gain_warrant | caption | 41 | 4.1% | 1/2 | 0/8 |
| cap_warrants_outstanding | caption | 130 | 13.0% | 1/2 | 0/8 |
| cap_derivative_liabilities | caption | 189 | 18.9% | 2/2 | 1/8 |
| stock_option_bare | contamination | 855 | 85.5% | 2/2 | 7/8 |
| share_based_comp | contamination | 781 | 78.1% | 2/2 | 8/8 |
| rsu | contamination | 464 | 46.4% | 2/2 | 4/8 |
| espp | contamination | 271 | 27.1% | 2/2 | 1/8 |
| black_scholes | contamination | 613 | 61.3% | 2/2 | 7/8 |
| warrant_bare | contamination | 773 | 77.3% | 2/2 | 8/8 |
| convertible_bare | contamination | 463 | 46.3% | 1/2 | 5/8 |
| options_and_warrants | contamination | 179 | 17.9% | 1/2 | 1/8 |
| sar | contamination | 371 | 37.1% | 1/2 | 4/8 |
| outstanding_shares | contamination | 660 | 66.0% | 2/2 | 6/8 |
| comp_composite | composite | 1000 | 100.0% | 2/2 | 8/8 |
| val_models_composite | composite | 694 | 69.4% | 2/2 | 7/8 |
| near_warrant_derivative | near | 112 | 11.2% | 2/2 | 0/8 |
| near_warrant_liability | near | 162 | 16.2% | 2/2 | 1/8 |
| near_warrant_fairvalue | near | 232 | 23.2% | 2/2 | 2/8 |
| near_stockopt_derivative | near | 37 | 3.7% | 0/2 | 0/8 |
| near_stockopt_blackscholes | near | 429 | 42.9% | 2/2 | 6/8 |
| near_pair_derivative | near | 4 | 0.4% | 0/2 | 0/8 |
| near_convertible_hedge | near | 27 | 2.7% | 0/2 | 1/8 |
| near_equity_swap | near | 28 | 2.8% | 0/2 | 0/8 |
| near_warrant_level3 | near | 60 | 6.0% | 2/2 | 0/8 |

## 3. Issuer instruments — separate tracked category (owner ruling)

Warrants and conversion features are issued financing instruments; the firm is writer, not user. Priced here as their own category, with the register's two ACTIVE_YE EQ specimens as its type examples:

- CIK 1390478 FY2015, accession 0001390478-16-000088 — warrants recorded as derivative liabilities under ASC 815-40. Fires `warrant_deriv_liab`, `warrant_liab`, `warrant_classified_liab`, `warrant_accounted_liab`, `cap_gain_warrant`, `cap_derivative_liabilities`, and all three warrant NEAR forms.
- CIK 1818382 FY2023 (Humacyte), accession 0001818382-24-000040 — SPAC Public/Private Placement Warrants as derivative liabilities at fair value. Fires `warrant_liab`, `warrant_classified_liab`, both captions, all three warrant NEAR forms (plus `equity_contract`, a contract-form phrase occurring in its non-warrant disclosure).

Category rates: `warrant_liab` 66 bodies (6.6%), `warrant_classified_liab` 29 (2.9%, specimen-cleanest: 2/2 vs 0/8), `warrant_deriv_liab` 13 (1.3%), `warrant_accounted_liab` 13 (1.3%), `embedded_conv` 35 (3.5%). NEAR members: `near_warrant_derivative` 112 (11.2%), `near_warrant_liability` 162 (16.2%), `near_warrant_fairvalue` 232 (23.2%), `near_warrant_level3` 60 (6.0%). The category's one INACTIVE-side specimen fire with a named mechanism: A10 (CIK 1580808, FY2015) fires `warrant_liab` from historical warrant fair-value disclosure that ended Feb 2013 — a stale-history fire, the issuer-category analogue of year-anchoring.

## 4. Priced errors by mechanism

**Compensation contamination (priced separately, as commissioned).** The flood is the class's surface: `stock_option_bare` 855 bodies, `share_based_comp` 781, `warrant_bare` 773, `outstanding_shares` 660, `black_scholes` 613, `rsu` 464, `convertible_bare` 463, `sar` 371, `espp` 271, `options_and_warrants` 179. Specimen behaviour removes any doubt about discrimination: all 10 specimens fire `share_based_comp` or `warrant_bare`; per-specimen contamination counts run 3–9 of 10 with no ACTIVE/INACTIVE pattern. The battery's own `comp_composite` (EQUITY_COMP_KEYWORDS as an OR) fires on **1,000/1,000 bodies** — its list carries bare HR vocabulary (`employees?`, `compensations?`, `salar(y|ies)?`, `wages?`, `payroll`, `board of directors?`, `vest(ing|ed)`) — so a comp-overlap percentage against that composite is vacuous (100% for every form, reported in the counts file and not interpreted). The composite is usable only as acct-cik uses it: a NOT-gate in combination, never a standalone measure. `val_models_composite` (Black-Scholes et al.) fires on 69.4% — valuation-model vocabulary is compensation-valuation vocabulary in prose, confirming the plan's Tier-2-only placement for VAL_MODEL.

**Subsequent-event / year-anchoring.** Patrick (CIK 76605, FY2017, INACTIVE) fires `conv_hedge` and `near_convertible_hedge`: the convertible note hedge and issuer warrant transactions were entered 17–18 Jan 2018 and disclosed as a subsequent event in the FY2017 filing. The phrases are genuine; the year is wrong. Any EQ build needs the SPEC's year-anchoring discipline on this mechanism — phrase evidence alone mis-years it.

**Generic-hedge prose.** `hedge_transactions_bare` (72 bodies, 7.2%) fires on 2/8 INACTIVE specimens (910606 FY2012; Patrick FY2017) — bare "hedge transactions" is cross-class boilerplate (IR/FX hedging programmes), not equity evidence. Rejected as an EQ form (§7); it belongs, if anywhere, to core context.

**Investment-context fire.** `equity_option` fires on CIK 320335 FY2022 (INACTIVE): the register's S&P 500 index ETF specimen — "equity options" occurs in investment/pension prose, not as a firm position. Bare `equity options?` does not separate held-instrument prose from usage; rejected in bare form (§7).

**Caption bleed.** `cap_derivative_liabilities` fires on Veru (CIK 863894, INACTIVE for EQ) — Veru does carry derivative liabilities, but for an "other"-class embedded derivative (§6), not an equity underlying. Captions are class-blind: they prove a derivative liability exists, never its class. Caption forms are therefore context/extension evidence only, never class keeps.

## 5. The four-layer equity exception, assessed against the priced forms

- **Layer 1 — ambiguous-pair block** (bare "options and warrants" blocked unless a derivative suffix follows): priced directly. The bare pair fires on 179 bodies (17.9%); the pair with a derivative within 20 tokens (`near_pair_derivative`) fires on **4 bodies (0.4%)** and no specimen. The suffix requirement cuts the pair's surface by ~98% — the layer is doing real work and its NEAR form is EFTS-expressible.
- **Layer 2 — restricted core** (comp-adjacent bases combine only with unambiguous derivative context): priced via `stock_option_bare` 855 bodies vs `near_stockopt_derivative` 37 bodies (3.7%), the latter firing on **no specimen of either state**. Requiring derivative proximity collapses the compensation surface by ~96% while touching nothing verified. This is the separation mechanism for the whole class.
- **Layer 3 — multi-base override** (triple-base lists override the exclusion): **not priced this pass** — no triple-base list form was in the priced set. Carried as an open item for pass 2; nothing in the candidate set depends on it.
- **Layer 4 — comp exclusion list**: the exclusion vocabulary is itself the flood (§4). As a standalone OR it is vacuous (1,000/1,000); its working form is the NOT-gate over comp sections combined with Layer 2's positive context requirement. A build that imports the keyword list as a positive signal would invert its function.

## 6. "Other"-class specimens deposited

Explicitly-stated derivative usage outside the five classes' vocabulary, from register notes (no catch-all set is proposed):

- **Humacyte (CIK 1818382, FY2023), accession 0001818382-24-000040** — put option embedded in a Revenue Interest Purchase Agreement, accounted for as an embedded derivative (~$2.4M); no class underlying (revenue interest, not equity).
- **Veru (CIK 863894, FY2023), accession 0000863894-24-000006** — change-of-control embedded derivative in a Residual Royalty Agreement ($1.3M fair value); royalty underlying, no class vocabulary. This specimen is also the §4 caption-bleed case: its `cap_derivative_liabilities` fire is real derivative prose with no EQ content.

## 7. Candidate build-ready EQ phrase set (contracts only)

**Keep** (phrase forms; population rate ≤2.0% and no INACTIVE specimen fire, except as noted):

- `trs` (total return swap forms) — 1.1%
- `equity_swap` — 1.3%; `near_equity_swap` (equity NEAR swap @5) as its recall extension — 2.8%, no specimen fires
- `equity_derivative` — 1.8%
- `fwd_own_shares` (forward contracts on own shares) — 0.1%
- `asr` (accelerated share repurchases) — 2.0%
- `capped_call` — 1.0%; `call_spread` — 0.4%
- `conv_hedge` (convertible note hedge transactions) — 0.9%, **kept with the §4 anchoring caveat**: its one specimen fire is a subsequent-event mis-year, so the build must pair it with year-anchoring, not drop the form
- `variance_vol_swap` — 0.1%
- `equity_hedge` — 0.5%
- `own_share_derivative` — 0.1%
- `purchased_options_stock` — 0.6%
- `equity_contract` — 1.2% (its one ACTIVE-specimen fire is the Humacyte non-warrant disclosure; harmless under the ruling since that specimen's EQ keep rests on the issuer category, but the form stays contract-side)
- `index_instrument` — 1.9%, kept with care: index options/futures/swaps phrases; the pension-ETF specimen did **not** fire it (it fired `equity_option`), so the priced evidence is clean, but index prose is investment-adjacent and pass 2 should adjudicate a sample of its 19 bodies

**Keep with review** (rates too high to keep blind; per-doc adjudication owed in pass 2):

- `equity_linked` — 8.1% (81 bodies) and `equity_linked_notes` — 5.2%: equity-linked notes are as often issued structured products (issuer side) as held investments; the phrase set cannot tell which from the phrase alone. Not rejected — the contract reading is real — but not build-ready until a body sample is adjudicated and, if the issuer reading dominates, the forms move to the §3 category or gain a held/issued context requirement.

**Rejected, with reason:**

- `hedge_transactions_bare` — generic cross-class boilerplate; 7.2% and 2/8 INACTIVE specimen fires (§4).
- `equity_option` (bare) — investment/comp ambiguity; fired on the pension specimen; only a derivative-context variant (Layer 2 form) is admissible, and `near_stockopt_derivative`-style constructions already cover the separable part.
- All 10 contamination forms as positive evidence — §4: they are the flood; their role is the Layer 4 NOT-gate.
- `comp_composite` as a measure — vacuous by construction (§4).
- Caption forms as class keeps — class-blind (§4); retained as Tier-2/context evidence for the issuer category and for dedesignation/extension reads.
- All warrant/convertible forms as EQ keeps — owner ruling; they constitute the §3 issuer-instrument category instead (`warrant_classified_liab` is that category's cleanest form).

## 8. Execution record (venue-only)

No compute ran on the Muse VM; two early local attempts were stopped and the pass was re-routed to the venue runner (job `derivative-eq-pass1-20261128`, caller `derivative-user:eq-pass1`, shape local → local-main/MSI).

- Run `derivative-eq-pass1-20261128-20261129T015602Z` — **failed**: upload of the 145 MB fixture as a single file died (`Connection to 127.0.0.1 closed by remote host`). Fix: fixture split into parts, reassembled on-venue and verified against the source SHA-256 in run.sh.
- Run `derivative-eq-pass1-20261128-20261129T020007Z` — **complete, exit 0** (32 MB parts). Its counts stand as `eq-pass1-counts-run1.json`. Review found a script defect in that run: 8 of 9 NEAR pairs encoded alternative tokens as one consecutive sequence (e.g. `("warrant","warrants")` searched for the pair "warrant warrants") and read 0. Only the NEAR forms were affected.
- Run `derivative-eq-pass1-20261128-20261129T021233Z` — **failed**: a 32 MB part upload died (`client_loop: send disconnect: Broken pipe`); the channel is intermittently fragile at 32 MB. Fix: parts reduced to 8 MB (19 parts).
- Run `derivative-eq-pass1-20261128-20261129T021542Z` — **complete, exit 0, ran-green — the pass of record.** Result preservation verified against run 1: all 38 non-NEAR forms and every specimen map are identical; only the 9 NEAR forms changed, to the values in §2.

## 9. Limits

- Zero ACTIVE contract specimens: contract-form recall/precision against ACTIVE ground truth cannot be stated until lane 13's completion batches (or a targeted draw) produce a verified EQ-contract positive. The keep set in §7 rests on population rates + INACTIVE-side behaviour.
- Document-hit rates are population rates, not precision: beyond the 10 specimens, individual bodies were not adjudicated this pass (that is pass 2's sample work, starting with `equity_linked`).
- NEAR widths here are token distances over stripped prose; EFTS NEAR semantics are the build's own — the expressibility claim is about form (flat two-operand NEAR over term/phrase leaves), not width calibration.
- Layer 3 of the equity exception is unpriced (§5).
