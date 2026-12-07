# acct-cik checklist — tested exhaustively or not, per risk class × derivative lifecycle

Basis of record, 2026-12-07: the register's census (57,459 register events over 9,838 registered keys, 9,639 decided; census on file at `scratch/lane13-census-20261207.json`, panel overlap at `scratch/lane13-panel-overlap-20261207.json`), the Campbell panel (`data/oracle/derivatives_data.parquet`: 261,481 keyed firm-years, 37,573 CIKs, FY1996–2024; panel readings exist for fx/ir/cp only — cr/eq carry no panel reading and rest on source adjudication alone, SPEC §1), and the acct-cik candidate taxonomy's specimen record as it stands in the register's rules and priced passes. A cell is **checked** only when all three hold: (a) gold positives stand at the §4 floor form (30 per era × class cell, composed toward 100), (b) the acct-cik candidate shapes for that class × lifecycle state carry specimen verdicts (confirmed / demoted / rejected), and (c) where the panel speaks, gold × panel agreement is measured on the overlap. **No cell is fully checked today.** Every unchecked block below names its working route — an unchecked item is staffed work, not a backlog entry.

## The population frame

| | panel firm-years | panel users | in gold | gold agrees (ACTIVE) | gold disagrees | panel non-users in gold | gold ACTIVE the panel missed |
|---|---|---|---|---|---|---|---|
| fx | 261,481 keyed | 29,385 | 1,818 | 1,227 | 591 | 5,919 | 303 |
| ir | 261,481 keyed | 53,761 | 2,419 | 1,666 | 753 | 5,318 | 303 |
| cp | 261,481 keyed | 15,912 | 1,279 | 661 | 618 | 6,458 | 364 |
| cr | no panel reading | — | — | — | — | — | — |
| eq | no panel reading | — | — | — | — | — | — |

Gold covers 8,465 of the panel's 261,481 keyed firm-years by design (a stratified sample, not a census); the checklist's question is whether the sample has tested each class × lifecycle cell to the floor form, not whether the panel is enumerated. The disagreement columns are live strata, not noise: the gold × panel disagreements and the panel-missed actives are the verification stratum's specimen orders (SPEC §7).

## Per class × lifecycle

Lifecycle states: **ACTIVE_YE** (position held at the year-end anchor), **INACTIVE** (no position — never used or none held), **EXITED_YE** (used and closed inside the anchor year), **DEDESIGNATED** (the flag: designation lost in-year, position may persist).

### ir — interest rate

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 2,321 (era cells 533 / 659 / 282 / 454 / 393) | at floor in every era | swap/CCIRS/rate-lock shapes confirmed on specimens (R-B1 line entire); the lock family beyond the treasury pair was unlooked-for until the vocabulary intake (97 leaves, counts firing) | ☐ — volume at floor in every era; exhaustiveness rides the shape verdicts and audit waves |
| INACTIVE | 7,100 decided | volume at floor in every era | non-use shapes confirmed (express non-use, R-B8 practice language, R-B5 programme language); NU-0/NU-1/NU-2 audit waves priced the false-negative rate (wave 2: 3 FN adjudicated) | ☐ — deepest-tested state; exhaustiveness rides the audit waves, not volume |
| EXITED_YE | 223 (33 / 51 / 54 / 46 / 39) | at floor in every era | termination shapes priced as combination evidence only (EXITED is a combination verdict, never a single detector); t+1 collapse eliminated as an input (priced 2026-11-30) | ☐ — volume at floor; the combination-verdict discipline is the cell's remaining test |
| DEDESIGNATED | 79 flags | n/a (flag, not a cell) | dedesignation-event forms confirmed (incl. the two stem-less specimens: Borden 13239, 23738 merger portfolio); termination ≠ dedesignation priced and enforced at entry | ☐ — specimens strong; the flag population grows only through reads |

Working routes: vocabulary-intake lock counts → draws (lanes 02/14); seeded EXITED hunt (lane 02 counts, register draws); verification-stratum drain samples.

### fx — foreign exchange

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 1,857 (427 / 509 / 201 / 351 / 369) | at floor in every era | forward/CCIRS shapes confirmed (R-B1 double-grounding priced); pass-2 separation priced the carrier band (Middleby specimen resolved to INACTIVE on the whole filing) | ☐ — volume at floor in every era |
| INACTIVE | 7,635 decided | volume at floor in every era | stated-practice form priced (R-B5/R-B8); remeasurement gains priced as non-evidence | ☐ — audit-wave discipline as ir |
| EXITED_YE | 154 (24 / 42 / 24 / 33 / 31) | pre-2001 at 24, below floor; other eras at floor | no fx-specific EXITED shape verdicts beyond the general combination rule | ☐ — pre-2001 cell rides the seeded hunt stratum |
| DEDESIGNATED | 30 flags | n/a | no fx dedesignation specimen beyond the general event forms | ☐ — rides hunt reads |

Working routes: hunt draws in the scarcity order; the panel-disagreement stratum (591 disagreements, 303 panel-missed actives) drains unmarked through the verification queue.

### cp — commodity

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 1,159 (345 / 268 / 149 / 220 / 177) | at floor in every era | futures/NPNS shapes confirmed (R-B9/R-B11 lines); stem-token counts priced as non-evidence (cp_hits are mass, not positions — threshold branch closed); **the named-commodity vocabulary was unlooked-for until the intake** (17 names × 5 types at NEAR(15), counts firing) | ☐ — volume at floor in every era; the intake's shapes remain the cell's verdict road |
| INACTIVE | 8,411 decided | volume at floor in every era | NPNS-election and physical-supply forms confirmed as non-usage | ☐ — audit-wave discipline as ir |
| EXITED_YE | 74 (17 / 20 / 15 / 12 / 10) | below floor in every era | call-expiry and liquidation specimens stand (LNC gold-coupon swap; All Star Gas) | ☐ — seeded hunt stratum |
| DEDESIGNATED | 28 flags | n/a | dedesignation-by-counter-swap specimen stands (Chesapeake 895126) | ☐ — rides hunt reads |

Working routes: the commodity-matrix counts → draws (the intake's stated purpose); crypto's gold population builds from the 2 stage cells + 4 below-bar firm-years by blind read (the `cp.crypto` flag has no gold row yet — ☐ named here as its own unchecked line).

### cr — credit

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 414 register-wide (25 / 254 / 30 / 53 / 52) | pre-2001 at 25, below floor — the register's one sub-floor ACTIVE cell; FAS 161 at floor (30); other eras above | CDS/CLN shapes confirmed late and narrow (R-B15: classification by payout substance; the contingent-features hunt eliminated the ASC 815 apparatus as cr evidence, 0 of 7, and kept exactly 1 CLN specimen); **the NEAR family stood unmeasured until the re-expression** (48 of 59 leaves quoted-operand mechanism zeros; recount firing de-parenthesized) | ☐ — the recount → FAS 133 CR draw is the first gated road; no panel reading exists to check against |
| INACTIVE | 9,205 decided | volume at floor in every era | the decided drain population priced the stage's cr firings as context false positives entire (104 filings decided by lane 12's rounds: 101 INACTIVE) | ☐ — the INACTIVE mass is tested; the ACTIVE side's remaining thin cell is pre-2001 |
| EXITED_YE | 22 (0 / 12 / 3 / 5 / 2) | below floor in every era; pre-2001 empty | specimens stand from the cascade reads (participation and protection forms terminated in-year) | ☐ — pre-2001 remains an empty cell; the rest ride the general hunt |
| DEDESIGNATED | 0 flags | n/a | no specimen exists | ☐ — as EXITED |

Working routes: CR re-expression recount → FAS 133 CR draw → seeded-hunt draw → lane 14 pass-3 participation leg (the commission's order); lane 03's starved-pool nominations (cr across eras named first in its intake).

### eq — equity

| lifecycle | gold | floor state | acct-cik shape state | status |
|---|---|---|---|---|
| ACTIVE_YE | 1,207 (138 / 329 / 199 / 262 / 279) | at floor in every era | own-share boundary priced entire (R-B2 v2–v4, R-B10, R-D6 v2: held warrants on another firm's stock ground; own-issued do not, except liability-classified freestanding forms); total-return-swap specimens stand (Campbell Soup pair) | ☐ — volume at floor in every era; the seed terms live in acct-cik and the edgar repo per SPEC §6 and price as they are drawn |
| INACTIVE | 8,234 decided | volume at floor in every era | issuer-side payload discipline priced (`eq.issuer` never grounds) | ☐ — audit-wave discipline as ir |
| EXITED_YE | 204 (14 / 41 / 27 / 77 / 45) | pre-2001 at 14, below floor; other eras at floor | ASR-exit specimens stand (1048695, 1437283, 26172 on the completed record); the written-side R-D6 application is a named boundary, priced at Hasbro, not yet a rule | ☐ — pre-2001 rides the seeded hunt stratum; ASR forms are the cell's known mass |
| DEDESIGNATED | 4 flags | n/a | no eq-specific specimen | ☐ — rides hunt reads |

Working routes: lane 15's eq work and the acct-cik/edgar seed-term draws; the reassembly item carries the eq-relevant rule divergences (R-D6 v2 + R-B2 v3) as priced inputs.

## What "exhaustive" would take, per unchecked block

1. **Positives to floor in the one sub-floor ACTIVE cell** — cr pre-2001 stands at 25 of 30; the counts-gated draws (the vocabulary intake's lock and commodity counts among them), each draw blind-read to gold; a cell checks when its positives reach 30 with the era's shapes specimen-verdicted.
2. **EXITED_YE as a stratum** — the seeded hunt's 24 leaves counted, drawn, and read; cr EXITED pre-2001 still stands at zero specimens, so its first reads are that cell's founding specimens, priced as such.
3. **The flag populations** — dedesignated flags (141 register-wide: ir 79, fx 30, cp 28, eq 4, cr 0) grow only through reads that meet the event forms; no separate hunt is staffed, and the checklist carries them as riding items, named so they are not mistaken for checked.
4. **Panel-agreement closure (fx/ir/cp)** — the 1,962 disagreements and 970 panel-missed actives on the gold overlap drain through the verification stratum unmarked; the tier definitions tighten on the measured false-certification rate (SPEC §7), never on volume.
5. **cr/eq panel absence** — no panel reading exists; exhaustiveness for these classes is the register's own standard (floors + shape verdicts + audit waves), and the checklist does not borrow the panel-covered classes' third leg for them.

The checklist is re-measured at each census; a cell's box checks only on the census numbers, never on a lane's account of its own work.

## Section 2 — the full module inventory (lane 02's inventory of record, `harvest/acct-cik-inventory-2026-11-29.md`)

The owner's restatement (2026-11-30; SPEC §7): acct-cik carries nearly the whole derivatives lifecycle and reporting surface, and because the matcher is deterministic — an enumerated cascade, not a semantic reader — **all of it needs an exhaustive test on EFTS**. A family below is **checked** only on its EFTS test of record: its forms expressed in the standing valid EFTS forms (NEAR over bare tokens only, no quoted NEAR operands, no parenthesized NEAR groups), counted over the full population the form addresses, with specimen verdicts where the family grounds or kills a state. acct-cik's own exercise of a family is not a test. Every untested family carries its staffed route. **The stage-scoring leg (owner correction, 2026-11-30):** any family with hits on EFTS is scoreable by the decision stage — hits are the stage's input population — so a family's exhaustive EFTS test is never counts alone: it is counts + hit sets + the decision stage's scored readings over the hit spans, priced against gold where the family grounds or kills a state. This leg applies to every family in this section that carries an EFTS hit set; a family whose leaves are uncounted or whose hits are unstored is untested on the stage-scoring leg by construction, named as such in its row, with the counts/hits commission as its route.

### Per-class libraries

| family (source) | EFTS test of record | status | route |
|---|---|---|---|
| ir library (`ir_regex.py`) | the battery's ir leaves counted (315 of 433 battery leaves validly counted register-wide); cascade passes priced per era; lock family now entering via the vocabulary intake | ☐ partial — counted leaves tested, the library's full form inventory is not | hourly generator-pool diff → growth queue → lane 02 counts; lane 04's cascade pricing |
| fx library (`fx_regex.py` — eight families at list grain per the inventory decomposition, `f5f1d50`; the currency-name family carried in its generated form as the checklist unit) | fx leaves counted; pass-2 separation priced the carrier band; the 12 currency specifics carried as programme leaves (10 programme-only vs acct-cik) | ☐ partial | as ir, lane 05's seat |
| cp library (`cp_regex.py`) | cp leaves counted; commodity specifics carried (16 leaves, gasoline/heating-oil programme-only); the named-commodity NEAR matrix entering via the intake | ☐ partial | intake counts → draws; lane 06's seat |
| cr library (`cr_regex.py` — eight families at list grain per the inventory decomposition, `f5f1d50`) | the CR NEAR family stood mechanism-zero until the re-expression; the de-parenthesized recount is the family's first valid EFTS count | ☐ untested until the recount lands | recount → FAS 133 CR draw; lane 14's seat |
| eq library (`eq_regex.py`) | 20 programme eq leaves counted; **acct-cik ⊃ programme on seeds** — conversion option liability, bifurcated conversion, call/put warrants as instruments, call spreads, capped calls, ASRs, margin loans, market-index forms are named in acct-cik and not drawn | ☐ partial, with the named seed gap untested | EQ growth queue (inventory's reconciliation): families enter as leaves with counts, priced per term × class × era; lane 15's seat |
| crypto library (`crypto_regex.py`) | the probe batch: 6 strict leaves counted, 206 firm-years, decided end-to-end (2 stage cells certified) | ☑ the strict-leaf set as drawn — the library's remaining forms untested | gold population builds by blind read from the probe's cells |
| gen library (`gen_regex.py`) | corroboration forms priced in lane 04/09 passes | ☐ partial | lane 09's seat |

### Lifecycle apparatus entire

| family (source) | EFTS test of record | status | route |
|---|---|---|---|
| Position / initiation forms (class libraries + `derivatives_core.py` alternations) | priced through the class batteries and 9,639 decided gold reads | ☐ partial — specimen-deep, not an exhaustive family count | the counts-gated draws per cell (Section 1) |
| Designation / dedesignation (`verb_regex.py` designation forms; register R-B6 line) | specimen verdicts entire: the dedesignation event forms confirmed incl. stem-less specimens; "not designated" ≠ "dedesignated" priced and enforced at entry | ☐ untested as an EFTS family count | lane 14 specification of the designation-form leaves → lane 02 counts → hunt reads |
| Termination / expiration (`verb_core.py` + `verb_regex.py` termination apparatus) | the family's EFTS test input is the 24 seeded-hunt leaves' counts and hit sets (lane 02's count record, behind the nd2l probe verdict; lane 10's standing stop carries the wait); term-pass-1/2's S1∧closure prices over held bodies (the 76-cell population; 60 ACTIVE partial closures) stand as the **body-side leg, not the EFTS test**; t+1 collapse eliminated as an input on its joint price | ☐ untested as an EFTS family — the row checks only when the decision stage has scored the termination hit population and the readings are priced against gold | the seeded hunt's counts/hits commission (lane 02) → the stage's scored readings over the termination spans → blind reads on the draws |
| Negation apparatus (`verb_core.py`: NEGATIVE_CONTRACTIONS 17, NEGATIVE_AUXILIARY 18, _DENIAL_MODIFIERS 46, speculative/potential/routine sets; the negation-prefix builder) | exercised read-side in adjudication and the NU audit waves (lane 11 primary); no EFTS counts test of the apparatus as forms | ☐ untested on EFTS | lane 11's forms → lane 02 counts in the valid constructions |
| Nonuse (the NU leaves — lane 11's family) | the family's EFTS test input is the **anchored NU leaves'** counts and hit sets (lane 02's store/efts return; lane 11's standing stop carries the wait); the NU-0/NU-1/NU-2 audit waves stand as the **read-side leg, not the EFTS test**. **Anchor audit strike (2026-11-30, retroactive owner rule):** the row's former test input named the NU leaves entire, including leaves carrying no derivative or hedging operand (the unanchored set withdrawn at lane 11's seat, lane 13 records ef77ffc and b2d00da); those leaves are struck from the test input — a generic search measures nothing about usage or non-usage — and score only as composition legs intersected with the anchored class sets. No standing in this row rested on them (the row was and remains untested; no scoring ran on the unanchored population) | ☐ untested as an EFTS family — the row checks only when the decision stage has scored the anchored NU hit population and the readings are priced against gold | the NU counts/hits commission (lane 02's store/efts return, anchored set) → the stage's scored readings over the NU spans → the audit waves price the readings read-side |
| Settlement forms | specimens inside EXITED evidence (settlement residue named in SPEC §5's shape list); no family test | ☐ untested | EXITED hunt specimens price the forms as they surface; lane 13 names each into this row |

### Reporting families entire

| family (source) | EFTS test of record | status | route |
|---|---|---|---|
| Statement-location: locations × outcome verbs (`prefilter_evidence.py` BALANCE_SHEET_LOCATIONS × FINANCIAL_OUTCOME_VERBS, FAIR_VALUE_TERMS, TRADING_VALUE_TERMS) — **G2** | AOCI *forms* carry specimen prices (lane 08's panel, lane 10's signature census); the location-composition apparatus itself is no lane's detector set and has no EFTS test | ☐ untested (G2) | statement-location leaf family (outcome verb NEAR location noun) + AOCI phrase leaves → lane 02 counts; growth-queue item G2 |
| Adoption-impact (`acct_std.py` second half: ADOPTION_VERBS_*, IMPACT_*, EFFECT_*, ASSESSMENT_*) — **G3** | acct_std's standard-id half is lane 09's scoped set; the impact apparatus is unheld; transition boilerplate priced read-side in gold evidence (SFAS 133 insignificance specimens) | ☐ untested (G3) | adoption-impact leaf family → lane 02 counts; lane 09's seat; growth-queue item G3 |
| Contract / documentation (`contract.py` CONTRACTUAL_KEYWORDS_*) — **G4** | one priced slice: `creditdq.context` (the counterparty/documentation surface over a host book) carries a body price (8/553, host_share 1.00) and its backfill list; the contract-form family as a detector set has no EFTS test | ☐ untested (G4) beyond the priced slice | contract-form leaf family → lane 02 counts; lane 09 watch; growth-queue item G4 |
| Hypothetical / illustration (`hypo.py` HYPOTHETICAL_*) — **G5** | priced read-side as non-evidence (hypothetical phrasing is candidate non-evidence, SPEC §3); no EFTS family test. **Anchor audit strike (2026-11-30, lane 03's self-audit):** 53 of the family's 60 growth leaves are unanchored bare forms — the elimination-side pricing claim that rested on counting them is struck; the family has re-formed anchored at lane 03's seat (48 leaves: 29 phrase cascades in the G1 form, 12 term NEAR(6) compounds, 7 anchored originals carried; the 12 NEAR gap forms retire as unexpressible in anchored form) — landed on origin master at f9a28d9 (48 leaves read back from the pushed tree; the landing rode a scratch clone after the files were swept into a foreign local commit that never reached origin). Under the widened anchor set (risk class phrases anchor), lane 03's re-test restores one leaf — g5.market_risk_measurement stands anchored ("market risk") — so the struck set is 53, not 54, and the restored leaf rejoins the family's countable form | ☐ untested (G5) | the re-formed anchored family (48 leaves) → lane 02 counts (elimination-side pricing); growth-queue item G5 |
| Reference / incorporation (`refer.py` EXHIBIT_NOUNS, reference forms) — **G7** | the routing use is priced: the exhibit-targeting seed test measured EFTS result-set composition (the exhibit stands as its own entry 27/27); the leaf family itself uncounted | ☐ untested (G7) as leaves | reference leaf family → lane 02 counts; document-set routing consumes it; growth-queue item G7 |
| Trading-purpose (`trading_regex.py` TRADING_CORE_TERMS × TRADING_BASES) — **G1** | trading-purpose language priced read-side throughout gold evidence (manner payloads, "not for trading" denials as non-evidence); the family as its own leaf set has no EFTS test and is no lane's detector set | ☐ untested (G1) | trading leaf family (phrase/NEAR over trading terms × derivative bases), never folded into a class → lane 02 counts; growth-queue item G1 |
| Table definitions (`table_definitions.py`) | lane 08's table-vocabulary pass 1 priced drafting readings (loc_table strongest in every era, notional_table second, offsetting_table era-true) over 410 held cells; basis_adj fired nowhere — the named vocabulary gap | ☐ partial — the venue fire over the full 1,295-head population is the family's test of record when it lands | lane 08's fire (capture-gated); basis/de-designation table shapes enter via the specimen watch at lane 13 |
| Regulatory (`regul.py`) | lane 09's primary scoped set; boilerplate passes priced regul forms as context | ☐ partial | lane 09's seat |
| Misc (`misc_regex.py`: volatility/variance with restrictions, PROPERTY, MISC_*) — **G6** | no EFTS test; excluded from lane 11's NU forms by scoping | ☐ untested (G6) | misc leaf family → lane 02 counts; growth-queue item G6 |

### Shared context, taxonomy, and the guard apparatus

| family (source) | EFTS test of record | status | route |
|---|---|---|---|
| Subjects / self-reference (`shared_context.py` SUBJECTS + the register's SELF-REFERENCE.md, 8 forms) | specimen-priced from held bodies (the Bank 97/487, the Fund 29/487 — both absent from acct-cik's subject alternation, priced in the register); no exhaustive EFTS count of the subject forms | ☐ partial | lane 02 counts over the 8 forms; lanes 03/06/15 consume |
| `prefiltered_lib.py` taxonomy (EvidenceReason / NoiseReason; STRONG / FLOW / TIME_KILLED / POLICY_KILLED / FLUFF / IMMATERIAL_KILLED sets) | exercised read-side in every adjudication (the register's rules cite its shapes); the reason families as EFTS leaves are uncounted | ☐ untested as EFTS families | per-reason leaf families → lane 02 counts; lanes 09/03 specimen pricing |
| Stripper / guard apparatus (`exclusion_regex.py` 98 entries; per-class guards incl. ir's LIBOR-transition exclusion and every class's DO_NOT_MITIGATE set; `regex_lib.py` add_restrictions) | provenance state **(a) inherited-unprovenanced** for every guard (the inventory's own account): exercised inside acct-cik, never reproduced; individual sets priced only where a named pass priced them (lanes 09/03) | ☐ untested except where a named pass priced a named set | lanes 09/03 cascade pricing moves guards off (a) set by set; the leaf-provenance ladder (`harvest/leaf-provenance.json`) tracks (a)→(b) EFTS-translated → (c) cascade-priced per leaf |

### Inventory decomposition (lane 02, `f5f1d50`)

The five function-level modules now name their families at list grain, and the population this section enumerates is complete at the inventory side: cr_regex eight families, fx_regex eight (above); `derivative_lib.py`'s compositions and GLUE_MAP sets are named as compositions, **not test units** — no row in this section enumerates them, and none should; `regex_lib.py`'s mechanism families plus the sentence-split pattern stand inside the guard apparatus's population (its row above); `table_definitions.py` is carried as table apparatus with **zero term families** — its row prices through lane 08's table work, never through leaf counts. The counts side executes at lane 02 in the standing form as each family's route names it.

### The undrawn seed population

The generator's Groups pools carry 8 terms the programme has not drawn (core option; special futures / special other / special swap; special spread; trading collar; trading option; the activities suffix) — untested by construction, entering through the hourly diff's generator-pool watch into the growth queue. They are the standing reminder that this section's population is the inventory *entire*: a family or form absent from both sections is itself a checklist defect, reported to lane 02's inventory seat.

## Anchor audit (2026-11-30, retroactive owner rule: EFTS terms must anchor to a derivative or hedging term)

Every row whose tested/checked standing rests on an EFTS test was audited against the rule at the register seat. Findings:

- **The checklist's one checked row stands.** The crypto library's ☑ rests on the probe batch's six strict leaves — near_bitcoin_futures, bitcoin_futures, near_crypto_deriv, bitcoin_future, crypto_derivatives, cryptocurrency_derivatives — every one carrying a derivative anchor (futures / derivatives); the unanchored mention leaves (bitcoin, blockchain, cryptocurrency and kin) formed the probe's control leg only, never its measured population. The check is not a casualty of the rule.
- **The Nonuse row's test input is struck to the anchored set** (in its row above, basis named). It is the audit's one strike: the row claimed no tested standing and no scoring had run on the unanchored population, so nothing falls back — the basis is corrected in place, and the family's re-run form is the anchored set (owning lane 11, counts at lane 02).
- **The cp stem-token standing stands, on its stated basis.** Section 1's "stem-token counts priced as non-evidence (threshold branch closed)" rests on lane 06's enlarged passes 2–3: a (total_hits × cp_hits) threshold grid priced against gold, where the cp_hits axis never binds at any frontier point. That is a gold-priced feature elimination — it measures the stems' non-separation against read verdicts, and claims no filing's usage or non-usage from the stems. Any future use of raw stem counts as a population measure would fall under the rule and is not licensed by this standing.
- **Every other standing rests on read-side or gold-priced evidence, not on an EFTS search:** Section 1's cells rest on the register census, specimen verdicts from blind reads, and panel agreement; the audit waves (NU-0/1/2), the t+1 elimination, the creditdq body price, lane 08's table pass 1, and the class cascade passes are body/gold-side pricings; the exhibit-targeting price (G7 row) rests on an anchored AND (designation words AND a derivative content phrase); the termination row's test input (the 24 seeded leaves) is anchored at leaf-form grain (termination verb × derivative noun, per lane 10's yield account).
- **Named dependency:** the per-class library rows' partial standings cite the battery's counted leaves (315 of 433 validly counted) and carried programme leaves (the fx currency specifics, the cp commodity specifics). Leaf-level anchor verdicts over the leaf list entire are lane 02's parallel audit; any leaf it unmarks adjusts those rows at the next census re-measure. No row in this checklist claims a completion on a leaf lane 02 has not counted in valid form.
- Rows whose text trails the record (the CR recount and FAS 133 draw, landed and closed since their rows were written) under-claim rather than over-claim; they re-measure at the next census and are not audit casualties.
- **Lane 03's audit addenda (2026-11-30, its record master aaa6ec14):** the G5 row is struck as amended in its row above (54 of 60 growth leaves unanchored; the elimination-side pricing claim struck at lane 03's seat; 6 anchored compounds stand). G7's 30 reference forms are confirmed as structure counts — not evidence — as this checklist's G7 row already held them; that row stands. G1, G6, and the generator-pool spread compounds stand entire after lane 03's audit. One generic leaf, gp.trading_activities, is struck in the growth queue (it also stands in lane 09's cftc09 set in gen form — that instance is lane 09's audit's to strike). The discovery cycle-1 counts pair (100 bare-gram leaves, no anchor) is struck entire at lane 03's seat (disc03 re-issues anchored): the cycle-1 candidates stand staged at intake as candidates, and only anchored counts price them.
- **Amendment re-test (2026-11-30, owner amendment widening the anchor set: a risk class phrase anchors — "equity risk", "commodity prices", and their kin across the five classes).** The audit above was re-run under the widened set at this seat: **no row's outcome changes.** The Nonuse strike stands — none of the struck leaves carries a risk class phrase (their operands are dates, deferred gains, zero/nil/materiality forms, and none-forms). The crypto check and the cp stem-token standing were not anchor casualties under either form of the rule. The G5 row's strike rests on lane 03's own audit; lane 03's re-test under the widened set restores exactly one leaf (g5.market_risk_measurement, anchored on "market risk") — G5's struck set is 53, and the row above follows its return. No other lane-03 item changes (the discovery pair re-anchors none; G7 and gp.trading_activities unchanged).
