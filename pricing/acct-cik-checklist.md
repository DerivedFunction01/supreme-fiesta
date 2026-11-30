# acct-cik checklist — tested exhaustively or not, per risk class × derivative lifecycle

Basis of record, 2026-11-30: the register's census (4,695 gold rows over 939 filings, 4,669 decided), the Campbell panel (`data/oracle/derivatives_data.csv`: 264,257 firm-years, 37,573 CIKs, FY1996–2024; panel readings exist for fx/ir/cp only — cr/eq carry no panel reading and rest on source adjudication alone, SPEC §1), and the acct-cik candidate taxonomy's specimen record as it stands in the register's rules and priced passes. A cell is **checked** only when all three hold: (a) gold positives stand at the §4 floor form (30 per era × class cell, composed toward 100), (b) the acct-cik candidate shapes for that class × lifecycle state carry specimen verdicts (confirmed / demoted / rejected), and (c) where the panel speaks, gold × panel agreement is measured on the overlap. **No cell is fully checked today.** Every unchecked block below names its working route — an unchecked item is staffed work, not a backlog entry.

## The population frame

| | panel firm-years | panel users | in gold | gold agrees (ACTIVE) | gold disagrees | panel non-users in gold | gold ACTIVE the panel missed |
|---|---|---|---|---|---|---|---|
| fx | 261,481 keyed | 29,385 | 232 | 208 | 24 | 620 | 84 |
| ir | 261,481 keyed | 53,761 | 349 | 281 | 68 | 503 | 62 |
| cp | 261,481 keyed | 15,912 | 241 | 202 | 39 | 611 | 99 |
| cr | no panel reading | — | — | — | — | — | — |
| eq | no panel reading | — | — | — | — | — | — |

Gold covers 918 of the panel's 261,481 keyed firm-years by design (a stratified sample, not a census); the checklist's question is whether the sample has tested each class × lifecycle cell to the floor form, not whether the panel is enumerated. The disagreement columns are live strata, not noise: the gold × panel disagreements and the panel-missed actives are the verification stratum's specimen orders (SPEC §7).

## Per class × lifecycle

Lifecycle states: **ACTIVE_YE** (position held at the year-end anchor), **INACTIVE** (no position — never used or none held), **EXITED_YE** (used and closed inside the anchor year), **DEDESIGNATED** (the flag: designation lost in-year, position may persist).

### ir — interest rate

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 352 (era cells 206 / 73 / 37 / 20 / 16) | pre-2001, FAS 133, FAS 161 at 30+; Offsetting 20, ASU 16 below | swap/CCIRS/rate-lock shapes confirmed on specimens (R-B1 line entire); the lock family beyond the treasury pair was unlooked-for until the vocabulary intake (97 leaves, counts firing) | ☐ — Offsetting/ASU cells and the lock mass untested to floor |
| INACTIVE | 552 decided | volume at floor in every era | non-use shapes confirmed (express non-use, R-B8 practice language, R-B5 programme language); NU-0/NU-1/NU-2 audit waves priced the false-negative rate (wave 2: 3 FN adjudicated) | ☐ — deepest-tested state; exhaustiveness rides the audit waves, not volume |
| EXITED_YE | 29 (13 / 5 / 7 / 1 / 3) | below floor in every era; Offsetting 1, ASU 3 | termination shapes priced as combination evidence only (EXITED is a combination verdict, never a single detector); t+1 collapse eliminated as an input (priced 2026-11-30) | ☐ — own stratum in the seeded hunt, 24 leaves staged |
| DEDESIGNATED | 10 flags | n/a (flag, not a cell) | dedesignation-event forms confirmed (incl. the two stem-less specimens: Borden 13239, 23738 merger portfolio); termination ≠ dedesignation priced and enforced at entry | ☐ — specimens strong, population thin; rides the EXITED hunt's reads |

Working routes: vocabulary-intake lock counts → draws (lanes 02/14); seeded EXITED hunt (lane 02 counts, register draws); verification-stratum drain samples.

### fx — foreign exchange

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 298 (179 / 55 / 34 / 15 / 15) | pre-2001, FAS 133, FAS 161 at 30+; Offsetting/ASU 15 each | forward/CCIRS shapes confirmed (R-B1 double-grounding priced); pass-2 separation priced the carrier band (Middleby specimen resolved to INACTIVE on the whole filing) | ☐ — Offsetting/ASU below floor |
| INACTIVE | 622 decided | volume at floor in every era | stated-practice form priced (R-B5/R-B8); remeasurement gains priced as non-evidence | ☐ — audit-wave discipline as ir |
| EXITED_YE | 13 (4 / 6 / 3 / 0 / 0) | below floor in every era; two eras at zero | no fx-specific EXITED shape verdicts beyond the general combination rule | ☐ — seeded hunt stratum |
| DEDESIGNATED | 1 flag | n/a | no fx dedesignation specimen beyond the general event forms | ☐ — thinnest flag cell in the register |

Working routes: hunt draws in the scarcity order; the panel-disagreement stratum (24 disagreements, 84 panel-missed actives) drains unmarked through the verification queue.

### cp — commodity

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 301 (248 / 26 / 18 / 7 / 2) | pre-2001 at floor alone; FAS 133 26, FAS 161 18, Offsetting 7, ASU 2 | futures/NPNS shapes confirmed (R-B9/R-B11 lines); stem-token counts priced as non-evidence (cp_hits are mass, not positions — threshold branch closed); **the named-commodity vocabulary was unlooked-for until the intake** (17 names × 5 types at NEAR(15), counts firing) | ☐ — the intake is the cell's main road to floor in four eras |
| INACTIVE | 616 decided | volume at floor in every era | NPNS-election and physical-supply forms confirmed as non-usage | ☐ — audit-wave discipline as ir |
| EXITED_YE | 15 (11 / 1 / 2 / 0 / 1) | below floor in every era | call-expiry and liquidation specimens stand (LNC gold-coupon swap; All Star Gas) | ☐ — seeded hunt stratum |
| DEDESIGNATED | 5 flags | n/a | dedesignation-by-counter-swap specimen stands (Chesapeake 895126) | ☐ — rides hunt reads |

Working routes: the commodity-matrix counts → draws (the intake's stated purpose); crypto's gold population builds from the 2 stage cells + 4 below-bar firm-years by blind read (the `cp.crypto` flag has no gold row yet — ☐ named here as its own unchecked line).

### cr — credit

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 30 register-wide (10 / 3 / 9 / 5 / 3) | below floor in every era — the register's scarcest class | CDS/CLN shapes confirmed late and narrow (R-B15: classification by payout substance; the contingent-features hunt eliminated the ASC 815 apparatus as cr evidence, 0 of 7, and kept exactly 1 CLN specimen); **the NEAR family stood unmeasured until the re-expression** (48 of 59 leaves quoted-operand mechanism zeros; recount firing de-parenthesized) | ☐ — the recount → FAS 133 CR draw is the first gated road; no panel reading exists to check against |
| INACTIVE | 903 decided | volume at floor in every era | the decided drain population priced the stage's cr firings as context false positives entire (104 filings decided by lane 12's rounds: 101 INACTIVE) | ☐ — the INACTIVE mass is tested; it is the ACTIVE side that is unproven |
| EXITED_YE | 0 | empty cell | no specimen exists | ☐ — no road staffed beyond the general hunt; named here as the register's one entirely empty lifecycle cell |
| DEDESIGNATED | 0 flags | n/a | no specimen exists | ☐ — as EXITED |

Working routes: CR re-expression recount → FAS 133 CR draw → seeded-hunt draw → lane 14 pass-3 participation leg (the commission's order); lane 03's starved-pool nominations (cr across eras named first in its intake).

### eq — equity

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 92 (46 / 16 / 17 / 5 / 8) | pre-2001 at floor alone | own-share boundary priced entire (R-B2 v2–v4, R-B10, R-D6 v2: held warrants on another firm's stock ground; own-issued do not, except liability-classified freestanding forms); total-return-swap specimens stand (Campbell Soup pair) | ☐ — four eras below floor; the seed terms live in acct-cik and the edgar repo per SPEC §6 and are not yet drawn to floor |
| INACTIVE | 831 decided | volume at floor in every era | issuer-side payload discipline priced (`eq.issuer` never grounds) | ☐ — audit-wave discipline as ir |
| EXITED_YE | 10 (4 / 1 / 1 / 2 / 2) | below floor in every era | ASR-exit specimens stand (1048695, 1437283, 26172 on the completed record); the written-side R-D6 application is a named boundary, priced at Hasbro, not yet a rule | ☐ — seeded hunt stratum; ASR forms are the cell's known mass |
| DEDESIGNATED | 1 flag | n/a | no eq-specific specimen | ☐ — rides hunt reads |

Working routes: lane 15's eq work and the acct-cik/edgar seed-term draws; the reassembly item carries the eq-relevant rule divergences (R-D6 v2 + R-B2 v3) as priced inputs.

## What "exhaustive" would take, per unchecked block

1. **Positives to floor in the 17 sub-floor ACTIVE cells** — the counts-gated draws (CR recount first, then the vocabulary intake's lock and commodity counts), each draw blind-read to gold; a cell checks when its positives reach 30 with the era's shapes specimen-verdicted.
2. **EXITED_YE as a stratum** — the seeded hunt's 24 leaves counted, drawn, and read; cr EXITED starts from zero specimens, so its first reads are the cell's founding specimens, priced as such.
3. **The flag populations** — dedesignated flags (17 register-wide) grow only through reads that meet the event forms; no separate hunt is staffed, and the checklist carries them as riding items, named so they are not mistaken for checked.
4. **Panel-agreement closure (fx/ir/cp)** — the 131 disagreements and 245 panel-missed actives on the gold overlap drain through the verification stratum unmarked; the tier definitions tighten on the measured false-certification rate (SPEC §7), never on volume.
5. **cr/eq panel absence** — no panel reading exists; exhaustiveness for these classes is the register's own standard (floors + shape verdicts + audit waves), and the checklist does not borrow the panel-covered classes' third leg for them.

The checklist is re-measured at each census; a cell's box checks only on the census numbers, never on a lane's account of its own work.
