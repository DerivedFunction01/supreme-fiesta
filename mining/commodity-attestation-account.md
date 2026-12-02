# Commodity attestation — account (lane 03, 2026-12-01)

## Findings

- EFTS counts landed: `mining/commodity-attestation.json` — run
  `derivative-mining-commodity-attest-20261202T024841Z` (local-main
  re-fire, exit 0, wall 660.5 s, zero error rows), counting each of
  the acct-cik register's 372 canonical names NEAR(15) the
  derivative and hedging anchors (10-K/10-Q, 2001–2025), with a
  first-page distinct-CIK count where the derivative leg hit.
  The first (azure) fire failed exit 3 on an uncaught transport
  error; the instrument was hardened and re-fired local.
- **Split, single-word names (320), derivative anchor:**
  attested (≥100 hits) **75**, thin (1–99) **133**, unattested (0)
  **112**. Six rows sit at the 10,000 total cap (relation gte —
  lower bounds): energy, fuel, gas, oil, commodity, commodities.
  Top attested specifics: electricity 5,702; lead 4,798; paper
  4,115; diesel 2,811; petroleum 2,327; coal 2,235; corn 1,984;
  aluminum 1,817; gold 1,614; gasoline 1,490; ethanol 1,455;
  propane 1,389; copper 1,368; soybean 956; silver 576; coffee 477;
  cattle 269; cotton 226; wheat 216.
- **Named defect — the multiword names carry no reading.** All 52
  multiword names scored exactly 0 on both anchors, including
  crude oil, natural gas, and heating oil: the quoted-phrase NEAR
  form (`"natural gas" NEAR(15) derivative`) returns nothing in
  EFTS. That is a query-form failure, not absence — the names'
  single-word components (gas, oil) cap at 10,000. The 52 stand as
  FORM-FAILED in the register reading, never as unattested. Cure
  leg fired: `mining/efts_commodity_attest_mw.py` re-counts the 52
  probing an unquoted NEAR form (preferred, keeps proximity) and
  an AND-phrase form (fallback, labeled), landing
  `mining/commodity-attestation-multiword.json`.
- **Cure leg landed** (run
  `derivative-mining-commodity-attest-mw-20261202T032604Z`,
  local-main, exit 0, wall 107.9 s): the unquoted NEAR form works —
  crude oil and natural gas cap at 10,000, heating oil 6,100,
  liquefied natural gas 5,551. Multiword split: attested **22**,
  thin **23**, unattested **7** (the seven are pepper/crab variant
  forms — california reaper, jalapeño-peppers, spicy-peppers,
  horticultural crop, guinea fowl, blue crabs, snow crabs). 34 of
  52 counted by the near-unquoted form, 18 by the AND-phrase
  fallback (mostly hyphenated forms), form recorded per count in
  the JSON. **Register split, final: attested 97, thin 156,
  unattested 119, of 372.**
- Reading for lane 14's generator: the register's vocabulary is
  mostly legacy breadth — 112 of 320 single-word names show no
  EFTS mass near derivative/hedging terms at all, and the attested
  mass concentrates in energy, metals, and the traded grains. The
  split is carried into lane 14's staging account; the generated
  set does not wait on it.
