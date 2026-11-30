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

The cure's shape follows the measurement, as lane 13's seat has now fixed it: **the ix:header leg is the amendment** (350 bodies, ≈10.14M chars, 4.3% of post-2011 cleaned text). **The hidden leg prices at zero for practical purposes** (median 0.0, largest share 0.004%) and is not claimed as a cure — if it rides in the implementation it rides as an unpriced companion, stated as such. **The unclosed-tag clause stands as a form clause at zero held specimens**, named unpopulated rather than priced. Because the canonical cleaner is also the processed store's canonical processing, the amendment changes stored text for the 350 ix-carrying bodies; under result preservation the re-price names every downstream price that moves (boil frames and shares, guard prices, the bake-off surfaces) on the named pass, per the input-iteration discipline — from lane 13's span-overlap census and this seat's store-regeneration equivalence account, the two sources lane 13's owed leg names. No cleaner change is made by this measurement.

## Addendum — local corroboration of the EFTS mimic test (coordinator's commission, 2026-11-29)

Question: do any stored EFTS hits fall inside the ix:header region — is a hit store built from EFTS returns itself evidence that EFTS indexes header text? Instrument: `pricing/ix_mimic.py`; data: `pricing/ix-mimic-data.json`. Run of record: `deriv-ix-mimic-20261130T021016Z` on hp-envy, exit 0 (a first fire was voided by its own guard — word-stream mismatch on 660/665 bodies from inline-tag word splitting — and a second was superseded for lacking the sensitivity counters below; the run of record's word stream is byte-identical to the canonical cleaner's output on all 665 bodies, 0 mismatches).

Form facts: the hit store stores no positions (leaf, document id, accession, form, dates), so positions are re-derived — each leaf's occurrences located in the body's cleaned text with a per-word in-header flag, joined to the stored hits at primary-document grain (10-K/10-K/A, post-2011; 41,052 stored hits over the 11 collected gen.* leaves, filtered from lane 02's collection). Leaf forms are lane 02's own query forms (term leaves search their tokens; phrase leaves the exact token phrase).

Cells per (accession × leaf) over the 665 bodies (7,315 pairs): **A** — hit stored, occurrences in-header only (header-grounded hit): **0 on every leaf.** **C** — no hit, occurrences in-header only: **0 on every leaf.** **B** — hit stored with occurrences outside the header too (uninformative by construction): 149 pairs (gen.deriv_contracts 61, gen.hedge 50, gen.cash_flow_hedge 25, gen.hedging 13). **D** — hit stored, no local occurrence: 0.

The decisive reading is the sensitivity count beneath the cells: **in-header occurrences of any battery leaf are rare — 17 of 7,315 pairs have even one, and all 17 also carry occurrences outside the header.** The in-header-only population the test discriminates on is empty on this surface: headers carry dei values and context definitions in forms the battery vocabulary does not match as readable phrases. The local corroboration therefore returns **no positive evidence that EFTS indexes header text, and no decisive negative either** — it bounds the question rather than settling it. One coverage limit is named: the anchor leaves (gen.fair_value, gen.designated, gen.outstanding) hold **zero** stored hits on the held bodies — their collections were thin cells (1,800–4,200 hits each) — so the corroboration is silent on those leaves entirely, and their zero cells are a coverage fact, not an EFTS fact. The deciding instrument is lane 02's EFTS-side probe (header-only phrases queried against their filings); the cleaner amendment stays held at lane 13's seat until that half lands, as ruled.
