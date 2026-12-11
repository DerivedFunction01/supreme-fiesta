# EFTS mimic test for the ix:header leak — verdict (lane 02)

Commission: coordinator 2026-11-29 (owner direction) — the local
text form must mimic what EFTS itself indexes; if EFTS shows the
same ix:header content, the leak is fidelity, not dirt, and the
cleaner stands; if not, the amendment proceeds. Run of record:
`derivative-efts-mimic-20261130T015915Z` on local-main, exit 0;
full per-query JSON in that run's directory
(`mimic-results.json`). Lane 09's corroborating check
(`pricing/ix_mimic.py`, hit-store join) joins this verdict from
its seat.

## Design

Specimens: lane 09's tail five affected filings
(`pricing/ix-leak.md`). Per specimen, from the held fixture body:
two 6-word phrases occurring **only** inside the body's
`<ix:header>` rendered text (never in the visible text; dei /
context values as rendered, not attribute strings), plus one
visible-cover phrase as the positive control. Query form, stated
for re-derivation: `GET
https://efts.sec.gov/LATEST/search-index?q="<phrase>"&ciks=<CIK
zero-padded>&forms=10-K` — a specimen hit means the specimen's
accession stands in the returned hit set. 15 queries total,
~1/s pacing.

## Results

| Specimen (leak share) | Header-only phrases | Control |
|---|---|---|
| 0000080661-26-000086 (32.4%) | **2/2 hit the specimen**, total 1 each: "PROGRESSIVE CORP/OH/ 0000080661 2025 FY false"; "CORP/OH/ 0000080661 2025 FY false 256" | hit |
| 0001564590-21-011014 (23.6%) | **2/2 hit**, totals 2 and 1: "0000709337 false FY --12-31 true true"; "false FY --12-31 true true true" | hit |
| 0001104659-26-030899 (23.2%) | **1 hit** (total 1: "0000731653 --12-31 2025 false UNITED BANCORP"); 1 **inconclusive** — total 191, specimen not on the returned page (pagination, not a miss) | hit |
| 0001437749-25-006683 (21.5%) | **2/2 hit**, totals 7 and 6, specimen in both sets: "0000859070 FIRST COMMUNITY BANKSHARES INC /VA/"; "COMMUNITY BANKSHARES INC /VA/ false --12-31" | **void** — total 0; the control phrase carried a filename token the index tokenizes differently |
| 0001518715-23-000047 (20.9%) | **2/2 hit**, total 1 each — context-definition phrases of taxonomy URLs ("2022 FY FALSE http://fasb.org/us-gaap/2022#CashAndCashEquivalentsAtCarryingValue …") that exist only inside ix:header in any form | hit |

## Verdict

**EFTS indexes the ix:header content.** Nine of ten header-only
phrase queries returned the specimen filing itself; the tenth
is inconclusive by result pagination, not a miss. The decisive
specimens are the context-definition phrases (taxonomy URL
sequences, dei boolean sequences): they occur nowhere in a
filing except inside the ix:header, and EFTS returns the filing
for them at total 1. Under the owner's ruling the leak is
**fidelity, not dirt**: the local text form mimics what EFTS
indexes, the cleaner stands, and the amendment's ix:header leg
does not proceed. The hidden-content leg of lane 09's
measurement stands as measured (≈0 mass) and is untouched by
this verdict. Caveats carried on the record: the one paginated
phrase and the one void control, named above; neither cuts
against the verdict — the control's office (proving the scoped
query form works) is discharged by the other four specimens.
