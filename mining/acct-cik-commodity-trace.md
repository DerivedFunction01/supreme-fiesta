# acct-cik commodity list — re-trace (owner request, 2026-12-01)

## Findings

- acct-cik's commodity vocabulary is **288 map entries + 2 dynamic
  builders** in `cp_regex.py` (`defs/cp_regex.py`, acct-cik scout
  checkout, main/database_filter). The 288 is exact: importing the
  module gives `len(COMMON_COMMODITIES) == 288`.
- edgar-sec / this programme took only a handful of it: the 17-name
  hand list (16 specifics in `pricing/cp-anchor-set.md` §1 + cotton).
  The 2026-11-29 inventory traced only the ~14 names appearing inside
  cp_regex's *patterns* and missed COMMODITY_MAP itself — that trace
  is superseded by this one.
- All 17 hand names are inside acct-cik's list (verified name-by-name
  against the extracted register, surfaces included).

## The list

`COMMODITY_MAP` entries by category (module import, ground truth):

| category | entries | note |
|---|---|---|
| crops | 110 | fruits, berries, vegetables, grains, oilseeds, legumes, nuts, specialty (cocoa, coffee, cotton, sugar, tea, tobacco), spices |
| livestock | 52 | cattle forms (feeder/live/lean hogs), poultry, dairy, wool |
| seafood | 56 | fish, shellfish, aquaculture |
| energy | 5 | 4 literals (biodiesel, biomass, condensate, naphtha) + the energy builder as one entry |
| chemicals | 16 | fertilizer, potash, urea, ammonia, sulfur, soda ash… |
| metals | 1 | the metals builder as the single entry |
| construction | 28 | cement, asphalt, limestone, gypsum… |
| forestry | 13 | lumber, timber, pulp, paper forms |
| environmental | 4 | carbon credits/offsets, emissions, emission allowances |
| general | 3 | raw materials, textiles, commodity/ies |

The two builders carry the traded core the map holds only as patterns:

- `build_energy_dynamic_pattern`: 18 bases (fuels, oils, energy, coal,
  gas/gasoline, propane, petroleum, diesel, butane, electricity,
  distillates, ethane, ethanol, kerosene, LNG, LPG, solar, wind) ×
  3 prefixes × 15 modifiers (crude, natural, heating, aviation, jet…).
- `build_metals_dynamic_pattern`: 34 bases (aluminum, copper, iron,
  gold, silver, steel, titanium, uranium, nickel, zinc, lead, tin,
  platinum, palladium, rhodium, cobalt, molybdenum, chromium, lithium,
  magnesium, vanadium, alumina, bauxite, antimony, arsenic, bismuth,
  indium, gallium, graphite, potassium, diamonds, gemstones, metals,
  ores) × 5 prefixes × 6 modifiers.

## Extracted register

`mining/acct-cik-commodity-names.json`, built by
`mining/build_acct_cik_names.py` (AST extraction from the source
module; regex fragments expanded to surface forms, one canonical name
per entry, distinct non-plural variants kept as their own names —
feeder cattle and live cattle, king/snow/blue crab, gasoline beside
gas): **372 canonical names**, each with category, source (map
category / builder), surface forms, and the hand-17 flag.

## What rides on it

- Lane 14's commodity-vocabulary generator gains this register as a
  nomination source beside the corpus-mined nominations
  (`mining/commodity-nominations.json`) — exchange catalogs remain
  the enumerable universe of record; this is acct-cik's standing
  vocabulary, neither silently kept nor silently dropped.
- Attestation: the names beyond the 17 carry no programme evidence
  yet. The EFTS leg `derivative-mining-commodity-attest` counts each
  name NEAR(15) the derivative and hedging anchors (10-K/10-Q,
  2001–2025) so the register can be read attested / thin / unattested
  per name; counts land in `mining/commodity-attestation.json`.
