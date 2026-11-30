# iXBRL header leak — measurement (lane 09, lane 13's commission)

Run of record: `deriv-ix-leak-20261130T012252Z` on local-main, exit 0, wall 311 s. Surface: the held fixture store (1,000 bodies, assembled from the transport branch, SHA-verified in the run). Instrument: `pricing/ix_leak.py`; data: `pricing/ix-leak-data.json`. The measuring parser's canonical arm is asserted byte-equal to the imported `boil_pass1.html_to_text` on every body — **0 mismatches over 1,000 bodies**, so every difference below is the arms' doing, not instrument drift.

## Quantity 1 — ix:header / hidden share of cleaned text, post-2011 bodies

Population: 665 bodies with report year ≥ 2012, 234,332,908 cleaned chars in total.

- **350 of 665 bodies (53%) carry an `<ix:header>` tag; 352 (53%) are affected** (combined leaked share > 0) — the 2-body difference is hidden-only leakage in bodies without an ix:header.
- **Leaked mass: ≈10.14M chars, 4.3% of all post-2011 cleaned text.**
- Distribution of the combined share over all 665 bodies: **median 1.28%, p90 10.5%, p99 18.5%, max 32.4%.** Over affected bodies only: **median 5.8%, p90 12.5%, max 32.4%.**
- **The leak is the ix:header, not hidden content.** Ix-only median share among affected bodies is 5.74%; hidden-only median is 0.0, and the largest hidden share in the top specimens is 0.004% — display:none content is a rounding term on this store.
- Tail specimens (all ix-driven): accession `0000080661-26-000086` (10-K 2025) — 32.4% of its cleaned text is ix:header content; `0001564590-21-011014` (10-K 2020) — 23.6%; `0001104659-26-030899` (10-K 2025) — 23.2%; `0001437749-25-006683` (10-K 2024) — 21.5%; `0001518715-23-000047` (10-K 2022) — 20.9%.

Reading: on the median affected filing the decision stage reads ~6% header/context material as if it were filing text, and on the tail a fifth to a third. The ix:header carries dei values and context definitions — vocabulary that fires context and standards forms without any position behind it.

## Quantity 2 — unclosed script/style truncation

**Incidence over the held store: 0 of 1,000 bodies.** No document in the held store leaves the canonical skip depth open at EOF. The hazard is real in the cleaner's form (an unclosed tag swallows the remainder by construction) but unpopulated on this surface; the amendment's recovery-at-the-boundary clause therefore prices against zero held specimens, and any specimen that surfaces later enters as a named addition, not a re-measurement.

## What this prices for the amendment

The cure's shape follows the measurement: skipping `ix:header` content is the material leg (hidden-content skipping rides with it at ~zero measured mass on this store, kept because the commission names both and the cost is the same mechanism). Because the canonical cleaner is also the processed store's canonical processing, the amendment changes stored text for the 350 ix-carrying bodies; under result preservation the re-price names every downstream price that moves (boil frames and shares, guard prices, the bake-off surfaces) on the named pass, per the input-iteration discipline. No cleaner change is made by this measurement.
