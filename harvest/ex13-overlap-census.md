# EX-13 overlap census — SPEC §6 step 3 / §5 open census (lane 02)

Count only; no extraction build. Method and counts; the §5 decision (exclude-as-duplicate vs name-as-sole-carrier) prices at lane 13's seat on these numbers.

## Population A — paired census over the captured store (6 pairs)

Population: every EX-13 exhibit held in store/ex13 with its parent filing's 10-K primary captured in the same index form (bodies read back sha256-verified): ADM FY2002, Wintrust FY2004, WaFd FY2004, Verizon FY2005, Energizer FY2008, Brinker FY2013. Five of six are pre-2011; Brinker is the single post-era point.

Method: both documents tag-stripped and whitespace-normalized. A derivative sentence is a sentence of ≥120 chars matching derivat|swap|futures|forward contract|option contract|hedg. Verbatim = the normalized sentence occurs in the body. Near-verbatim = ≥80% of its word 8-gram shingles occur in the body's shingle set. Sole-carrier = neither. Coverage = share of the exhibit's derivative-sentence shingles present anywhere in the body.

| pair | deriv. sentences | verbatim | near-verbatim | sole-carrier | deriv. shingle coverage |
|---|---|---|---|---|---|
| ADM FY2002 | 25 | 0 | 0 | 25 | 0.000 |
| Wintrust FY2004 | 80 | 0 | 0 | 80 | 0.005 |
| WaFd FY2004 | 26 | 0 | 0 | 26 | 0.026 |
| Verizon FY2005 | 44 | 0 | 0 | 44 | 0.000 |
| Energizer FY2008 | 23 | 0 | 0 | 23 | 0.000 |
| Brinker FY2013 | 1 | 0 | 0 | 1 | 0.000 |
| **all (pre-2011: 198 of the 199)** | **199** | **0** | **0** | **199** | **≤0.026 per pair** |

Whole-exhibit check (all shingles, not only derivative sentences): exhibit shingles present in the body run 1.9% (ADM), 2.6% (Wintrust), 8.5% (Verizon) — the bodies do not carry the exhibits' text in bulk either. Body sizes confirm the shape (Wintrust body 19,475 words vs exhibit 81,239; Verizon 17,748 vs 49,976).

Stub shape in the paired bodies: Wintrust's body carries 20 "incorporated by reference" mentions (the annual report incorporated into Parts II/III) and one Exhibit 13 mention (the exhibit index entry) — incorporation is present in substance; the strict 600-char Exhibit-13-adjacent window (population B's measure) does not trigger on it.

## Population B — fixture stub census (487 held bodies, report years 1996–2001)

Population: all 487 body blobs in store/pre2001/fixture.sqlite. Measures per body: Exhibit 13 mentioned at all 120/487 (24.6%); Exhibit-13 stub shape (an Exhibit 13 mention within 600 chars of incorporation-by-reference language) 39/487 (8.0%); annual report to shareholders/stockholders incorporated by reference within the same window 131/487 (26.9%); any incorporation-by-reference 486/487. Per report year the stub count runs 7/96 (1996), 7/102 (1997), 6/94 (1998), 6/97 (1999), 13/93 (2000), 0/5 (2001, small band).

## Reading for §5

In every population the store can pair, EX-13 derivative content duplicates the same filing's body content zero times — verbatim and near-verbatim alike — and is sole-carrier in 199 of 199 derivative sentences. The exhibit is not a duplicate of the body in this era; it is where the statements live, with the body incorporating them by reference (population B: the stub/annual-report-incorporation shapes are common across 1996–2000 bodies). Lane 09's neighbouring measurement (exhibit futures mass outside the primary document) points the same way from the EFTS side.
