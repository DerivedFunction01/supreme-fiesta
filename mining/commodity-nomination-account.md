# Commodity nominations — account (lane 03, 2026-12-01)

## Findings

- Corpus-mined nomination set landed: `mining/commodity-nominations.json`
  (run `derivative-mining-commodity-nominate-20261202T013318Z`, local-main,
  exit 0, wall 51.0 s; both fixture stores mined — 487 pre-2001 + 450
  post-2001 bodies, the gold register's filing texts in held form).
- Raw net: **17,231 candidate phrases** in commodity position (1–3 tokens
  left of a derivative-type term, plus the post-preposition form). It is a
  recall net, not a nomination-grade list: function-word and generic-noun
  heads dominate the raw counts ("outstanding", "expected", "any"…). The
  nomination-grade cut is the intersection below.
- **Overlap vs the hand-17, both directions.** Corpus nominates 15 of 17:
  crude oil, natural gas, heating oil, gold, silver, copper, aluminum,
  corn, wheat, soybeans (as "soybean"), cattle, electricity, coal,
  propane, cotton. **Not nominated: gasoline and coffee** — neither
  appears in commodity position in the held gold corpus.
- **Nomination-grade stratum: 38 names** — corpus candidates that are
  also in the re-traced acct-cik register (`mining/acct-cik-commodity-
  names.json`, 372 canonical names; trace in
  `mining/acct-cik-commodity-trace.md`). Top by distinct accessions:
  gas 91, natural gas 55, oil 38, coal 36, energy 36, fuel 28,
  electricity 20, crude oil 18, raw material 10, copper 8, gold 7,
  petroleum 6, uranium 5, aluminum 4, cattle 4, corn 4; tail includes
  steel, diesel, propane, wheat, cotton, heating oil, silver, soybean,
  titanium, lead, rubber, cement, emission allowance (full table in the
  nominations JSON joined on the register; per-name specimens carried
  in the JSON itself).
- Routed to lane 14 as the corpus-mined nomination source for the
  commodity-vocabulary generator, beside the acct-cik register as a
  second nomination source; exchange catalogs remain the enumerable
  universe of record. EFTS attestation of the register's names beyond
  the 17 is a separate leg (`derivative-mining-commodity-attest`,
  azure-oasis-52); counts land in `mining/commodity-attestation.json`.

## Instrument note

`mining/commodity_nominate.py`: sentence scan over both stores via
`kmeans_extract.body_text`; candidate = phrase immediately left of a
type term (futures/forwards/swaps/options/contracts), function/generic
words trimmed; known non-commodity underlyings (interest rate,
currency, credit, equity, power…) flagged `noncommodity_head`, not
dropped. Per candidate: sentence count, distinct accessions, era
split, gold keying, type terms seen, ≤3 specimen sentences.
