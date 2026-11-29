# EQ collision census — lane 15's leg of the joint EQ capture account

Owner EQ direction (2026-11-29): EQ's loose variants were made for recall, not precision, and they collide — both sides do everything needed so the actual EFTS capture and the decision model capture EQ correctly. This report is the search side: per (leaf × era), position mass vs comp/issuer mass, re-pricing the pass-2 prices against the collision directly. Lane 02's side stands at `harvest/eq-collision-profile.md` (commit 0af8399); lane 13's stage-side confirmation is the third leg. Counts: `pricing/eq-census-results.json`; per-row classifications: `pricing/eq-census-rows.json`; script: `pricing/eq_census.py`.

## Findings

- **The collision is concentrated in the guard leaves, and it is now priced at every basis.** The four valuation-guard leaves (stock_options, black_scholes, option_pricing_model, monte_carlo) carry 1,112,556 of the class's 1,441,049 grid hits (77.2%). On bodies, every contract-form leaf reads **0.0% comp-only** where it fires, under both classifiers — the comp/issuer mass the owner named rides the guard leaves and the comp complex, not the position forms. The tightening therefore separates guard-leaf context, and leaves the contract forms' shapes alone.
- **The two seats' accounts reconcile — 12 of 12 leaves, on lane 02's coded sets.** Lane 15's classifier A (the marker sets as printed in the profile) reproduced lane 02's published per-leaf shares exactly on 11 of 12 leaves over the same 963 sentence rows; the eq.stock_options delta (comp-only 37.3% / neither 59.2% here against 38.0% / 58.5% published — 6 rows in 845) is closed by lane 02's erratum (harvest/eq-collision-profile.md, commit 736cb81): the profile's printed list was a lossy prose rendering of the coded regexes — it dropped **vested**, rendered "earnings per share" as "eps", rendered "board of directors" as "board", and omitted **shareholder**. Run over the dump's 845 rows, the coded sets reproduce the published shares exactly (comp-only 321 = 38.0%, neither 494 = 58.5%, both 23, position-only 7; the differing rows are exactly those whose only comp marker is "vested" or the earnings-per-share phrase). The joint account therefore carries one set of body-side numbers, on the coded sets; this report's A column stands as the printed-list transcription, with the coded-set shares (lane 02's published column) governing wherever the two differ — on this basis, stock_options only.
- **The stock_options "neither" bucket is fragments, not hidden comp prose.** Of its 500 neither-under-A rows, lane 15's wider comp vocabulary (classifier B: A's sets plus the pass-2 priced plan/award vocabulary) reclasses 116 to comp-marked (113 comp-only, 3 both); **384 rows carry no marker under either vocabulary** — the dump's rows are dominated by context-free sentence fragments (e.g. "of stock options, where applicable."). Lane 02's reading of the bucket as "mostly unmarked comp-plan prose" is verified for about a quarter of it and not beyond: the rest is segmentation debris, which no context classifier can price — a draw that samples this leaf's hits must expect fragment mass, not prose mass.
- **A-vs-B disagreement is small and one-directional:** 121 of 963 rows, none flipping polarity. B's entered-contract markers move 4 contract-leaf rows (equity_swap 2, equity_swaps 1, near_equity_swap 1) plus 1 warrants_outstanding row from neither to position-only; B's comp vocabulary moves the 116 stock_options rows. Where the two classifiers disagree, they disagree about *unmarked* rows only.
- **The Black-Scholes hyphen split is priced, and it is decisive.** Over 624 gold-corpus documents: 401 sentences carry the form — **387 hyphenated ("Black-Scholes") against 14 whitespace ("Black Scholes")**. The battery leaf's whitespace-only pattern therefore misses ~96.5% of the body mass its EFTS total (323,834, the class's second largest) counts through the tokenizer. Under classifier B the hyphen sentences are comp-marked in 346 of 387 cases (283 both, 63 comp-only), position-only in 11 — the leaf is a comp-context guard in both surface forms, and any tightened set must carry the hyphen form explicitly or misprice the class's second-largest leaf. (Lane 15's own pass-2 form already carries `black[ -]scholes`; the defect is the battery leaf's.)
- **Per (leaf × era) grid mass** (true totals, `harvest/efts-counts.json`; mass only — no context share is extrapolated to the grid population): the guard leaves dominate every era, and the mix shifts by era — monte_carlo grows from 3,580 (FAS 133) to 37,220 (ASU 2017-12) while option_pricing_model peaks in FAS 133 (87,666); warrant_liability forms jump in ASU (16,048 + 13,822 against 1,930 + 373 in FAS 133), the SPAC-era warrant-liability wave, which is issuer-side mass, not position mass. Full per-leaf era splits are in the results JSON and summarized in the table below.
- **Pass-2 prices stand against the collision, with two restatements.** (1) The kept contract leaves (equity_swap, equity_derivative(s), equity_contract via near_equity_contract, trs) show no comp-only body mass at any basis — their pass-2 keeps are confirmed, not just unrefuted. (2) The guard leaves' status is restated from "context component" to **priced context mass with grid totals**: a tightened draw that excludes them excludes 77.2% of the class's raw volume by design, and the draw's recall accounting must say so.
- **Basis (d) is re-based — the queue forms now carry grid totals** (lane 02's merged eq.gq counts, commit 3698ceb; 30 leaves, 277,690 grid hits across the family; the master table stands at 240 leaves). The re-base changes no disposition — pass-2 dispositions rest on gold grounding, which the counts do not move — but two counts sharpen earlier readings: the conversion-option-liability literal, dead at body grain (0 fires in 675 bodies), counts **1,014 grid hits** (+721 plural arm) at EFTS grain, so "dead literal" is a body-grain verdict and the eq.issuer spotter's grid volume is real; and `asr_completed` counts **26 grid hits in total**, the smallest leaf in the family — its elimination is a population fact, not only a specimen one. Per-form totals (leaf arms as lane 02 built them; window forms are anchor approximations, index_bare carries only the generic "stock index" arm, index_instrument splits into futures/options arms, no_bifurcation and asr_completed are phrase-arm approximations): asr_near_outstanding 62,118 · conv_option_any 33,045 (+ plural NEAR arm 14,469) · warrant_near_held 27,966 · index_near_deriv 23,244 · margin_loan_near_deriv 22,979 · index_bare 17,070 · bifurcated_conv_deriv 13,626 · embedded_conv 10,954 (+ 6,401) · asr 10,027 (+ asrs 1,950) · capped_call 5,539 (+ 2,713) · margin_loans 5,129 / margin_loan 4,750 · index_instrument_fut 5,022 / _opt 2,556 · call_spread 1,360 (+ 479) · call_warrant 1,147 / call_warrants 1,119 · conv_option_liab 1,014 (+ 721) · put_warrants 583 / put_warrant 389 · bifurcated_conv_option 524 (+ 321) · no_bifurcation 449 · asr_completed 26.

## Per-leaf table (grid total; body rows; shares under A / B)

Body shares are the pre-2001 fixture read (487 bodies, sentence grain) — a stated basis difference from the 2001–2025 grid totals they are joined to, never a sample of the grid population. "—" = the leaf does not fire on the held bodies.

| leaf | grid total | body rows | comp-only A | comp-only B | position-only A | neither A | reconciles |
|---|---|---|---|---|---|---|---|
| eq.stock_options | 465,513 | 845 | 37.3% (38.0% coded) | 50.7% | 0.8% | 59.2% (58.5% coded) | yes, on the coded sets |
| eq.black_scholes | 323,834 | 0 | — | — | — | — | pattern defect, §hyphen |
| eq.option_pricing_model | 255,571 | 16 | 25.0% | 25.0% | 0.0% | 68.8% | yes |
| eq.warrants_outstanding | 74,594 | 2 | 0.0% | 0.0% | 0.0% | 100.0% | yes |
| eq.monte_carlo | 67,638 | 3 | 0.0% | 0.0% | 0.0% | 100.0% | yes |
| eq.near_equity_contract | 66,743 | 1 | 0.0% | 0.0% | 0.0% | 100.0% | yes |
| eq.near_equity_forward | 51,452 | 26 | 0.0% | 0.0% | 19.2% | 80.8% | yes |
| eq.warrant_liability | 32,509 | 0 | — | — | — | — | yes (no body fires) |
| eq.near_warrant_deriv | 30,928 | 0 | — | — | — | — | yes (no body fires) |
| eq.near_equity_swap | 22,882 | 10 | 0.0% | 0.0% | 50.0% | 50.0% | yes |
| eq.equity_price_risk | 20,942 | 12 | 0.0% | 0.0% | 16.7% | 83.3% | yes |
| eq.warrant_liabilities | 20,183 | 0 | — | — | — | — | yes (no body fires) |
| eq.total_return_swaps | 6,327 | 0 | — | — | — | — | yes (no body fires) |
| eq.equity_derivatives | 5,254 | 10 | 0.0% | 0.0% | 30.0% | 70.0% | yes |
| eq.total_return_swap | 4,700 | 0 | — | — | — | — | yes (no body fires) |
| eq.equity_swaps | 4,598 | 10 | 0.0% | 0.0% | 10.0% | 90.0% | yes |
| eq.equity_derivative | 4,179 | 11 | 0.0% | 0.0% | 27.3% | 72.7% | yes |
| eq.equity_forward | 2,277 | 0 | — | — | — | — | yes (no body fires) |
| eq.equity_swap | 1,607 | 17 | 0.0% | 0.0% | 23.5% | 76.5% | yes |
| eq.equity_forwards | 349 | 0 | — | — | — | — | yes (no body fires) |

Gold overlay (basis c, from pass 2): 232 gold EQ rows present of 675 gold-corpus documents — pre-2001 10 ACTIVE / 66 INACTIVE / 1 EXITED; FAS 133 4 / 34 / 7 UNRESOLVED; FAS 161 1 / 31 / 2 UNRESOLVED; offsetting 4 / 31 / 1 EXITED; ASU 2017-12 8 / 31 / 1 EXITED. Every ACTIVE cell is sub-floor; gold prices are specimen readings, as in pass 2.

## The tightened draw set

The era draw re-points at this set (draws under lane 13's specification, 30/100 form):

- **Kept forms, bare:** equity_swap, equity_derivative, equity_derivatives, equity_contract (near_equity_contract), total_return_swap(s), equity_forward(s), capped_call, index_instrument (pass-2 set, collision-confirmed: 0.0% comp-only body mass).
- **Combination legs only (never bare leaves):** call_spread, asr (bare), the bifurcated/embedded conversion family, conv_hedge (anchored), equity_price_risk and the NEAR forms (near_equity_swap, near_equity_forward, near_warrant_deriv) — each grounds only with an entered-contract companion or an anchor read, per R-B12; the NEAR forms carry both their tight and NEAR prices once lane 02's dual-shape counts land.
- **Refusal legs (combination components, never evidence):** the guard leaves — stock_options, black_scholes **in both surface forms**, option_pricing_model, monte_carlo — plus the comp composite and the issuer markers: a hit whose context classes comp/issuer under classifier B is refused as eq evidence, and the refusal is itself a priced leg of every combination above (R-B10 own-share side gates included).
- **Issuer spotters (payload only):** warrant_liability / warrant_liabilities, warrants_outstanding, the conversion-option family — they spot eq.issuer payloads and never ground the class (the warrant/convertible account delivered to lane 03 prices their false and unhomed specimens).

## Instruments-suffix false-positive account (owner theory test, EQ side)

Priced together with the census, as directed — the same mass from the other side. The specimens where an instruments form fires without a derivative position, in the direction's three families:

1. **Non-use statements carrying the instruments vocabulary** (the era's characteristic false-friend shape): Forrester Research 1023313 FY2011 — "has historically not used derivative financial instruments and has not entered into any hedging agreements" (all five classes INACTIVE, entered); Roblox 1315098 FY2022 — "we have not entered into derivative or hedging transactions" with forwards/options/FX swaps named only inside a hypothetical future-strategy sentence (entered INACTIVE on two agreeing blind reads). The instruments form fires; the position is an absence.
2. **Comp/issuer context firings:** 71824 FY2000 (accession 0000927356-01-000391, eq INACTIVE) — the priced error of record: employee stock options and an issued convertible preferred fire the own-share forms from comp/issuer context. At population scale this family is the guard-leaf mass itself: the comp composite fires on 675/675 gold-corpus bodies and share_based_comp on 162/193 INACTIVE gold rows (pass 2) — "instruments" vocabulary inside plan and valuation prose (the Black-Scholes sentence mass above: 346/387 hyphen sentences comp-marked) is this family's grid-scale shape.
3. **Debt instruments in eq windows / issuer paper standing in for a position:** Mercer International 1333274 FY2007 — issued 8.5% convertible notes and the Stendal debt complex stand in a filing whose positions are ir/fx; any instruments form keyed to the debt paper fires falsely for eq (entered eq INACTIVE, converts on the R-B7 carve-out side). The warrant-liability grid wave in the ASU era (29,870 combined hits against 2,303 in FAS 133) is this family at scale: issuer accounting vocabulary, priced as spotting payload, never as position mass.

The remaining named family — "equity instruments" naming the shares themselves — is priced at shape level by family 2's mass (the comp composite's filing-scope saturation leaves no room for a separating leaf); its specimen-level naming is carried to the era draw's reads, where the draw's deposits will name the specimens as they surface, rather than a specimen being coined here from stock this seat has not read.

## Execution record (venue-only)

Job `derivative-eq-census-20261129`, caller `derivative-user:eq-census`, shape local → local-main (MSI). No compute ran on the Muse VM.

- Run `…T173446Z` — **complete, exit 0**, but its hyphen leg scanned zero documents: the script queried the corpora stores under a wrong schema and swallowed the error, producing an empty leg. Cured in the script (stores read in eq_pass2.py's shape — `body_blobs` keyed by sha, joined to `cases`; errors recorded in the output, never swallowed) and a per-row classification dump added.
- Run `…T174140Z` — **complete, exit 0 — the census of record.** 963 sentence rows classified; 624 gold-corpus documents scanned for the hyphen leg, no store errors.

## Limits

- Body-side context shares are a pre-2001 read (the 487-body fixture store pre-dates the grid); grid-population context behaviour for 2001–2025 is priced only at specimen grade through the gold corpora. No share is extrapolated across that basis difference.
- Basis (d) rows (the 17 queue forms, the comp constructs) are re-based on lane 02's merged eq.gq counts (commit 3698ceb) in the findings above; the comp constructs remain gold-basis only (no battery leaf exists for them).
- The stock_options reconciliation closed on lane 02's erratum (the coded marker sets govern); no other residue from the reconciliation leg stands open.
