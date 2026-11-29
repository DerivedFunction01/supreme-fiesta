# Rules register — the one home for the binding adjudication rules

The lifecycle of a derivative is known; the work is writing the correct rules down and getting enough samples to know they work. This register is that home. Every binding adjudication rule is stated **once**, here, carrying its provenance (the specimen or priced error that earned it) and its version. The decision-stage prompt is **assembled from this register** (`register/assemble_prompt.py` builds the system prompt from the blocks marked `[prompt]` below — no prompt-shaped text lives anywhere else), the readers' protocol and the tree's evaluation cite the same rule ids, so prompt, protocol and tree cannot drift apart.

**Resolution rule (binding):** every priced residue form resolves in exactly one of two ways — a new or amended rule in this register, with the specimen that prices it, or a named undecidability specimen recorded below. A residue that is neither is an open defect of the register, not a footnote.

**Versioning:** the register is versioned as a whole (stand-up **v1, 2026-11-29**; **v2** adds R-S4, the document-set dedupe rule; **v3** amends R-S2 to v2 with the input contract's rationale clauses and burden note; **v4** amends R-S2 to v3 with the decode defect, its cure, and the interim marking of the fixed-panel prices; **v5** adds R-B7, the embedded-derivatives boundary (bifurcation is the gate), with its adoption census; **v6** amends R-D2 to v2 with the owner's adopted ASC categorisation of AOCI; **v7** adds R-B8, the permission-is-not-use principle (owner ruling 2026-11-29) — declarative of the reads already on the register, no deposited verdict changes, and R-B8 is a readers rule, so the assembled prompt is unchanged at v7 and the priced stage form remains register v6; **v8** adds R-B9 (NPNS-elected physical contracts are non-usage) and R-B10 (own-share forwards classed by the side of the instrument the firm stands on), both priced from lane 11's non-use pass and declarative of reads already on the register — no deposited verdict changes, both are readers rules, so the assembled prompt is unchanged at v8 and the priced stage form remains register v6; **v9** amends R-B3 to v2 with the zero verdict (a filer-stated zero is not INACTIVE evidence; ZERO does not join the non-use forms), priced by lane 11's pass-2 probe — a readers rule, assembled prompt unchanged, priced stage form remains register v6; **v10** amends R-B1 to v2 (an express no-interest-rate-swaps statement defeats double-grounding for swaps not named CCIRS), priced by lane 04's IR pass 3 census over the 223 IR filings — a readers rule, assembled prompt unchanged, priced stage form remains register v6; **v11** adds R-B11 (commodity futures ground CP usage on the filer's stance as a party, not the CFTC frame), promoted from the FEATURES.md accounting note on lane 06's CP pass 2 price (stance form P .875 / R .226, adopted as a leaf) — a readers rule, assembled prompt unchanged, priced stage form remains register v6; **v12** adds R-B12 (generic instrument terms with no class prefix require class context to count toward any class), recorded with its provenance corrected the same day: acct-cik's operating form, inherited under the convergence rule, not a programme invention — the day's prices (pooled `forward contracts` in CP, `rate swaps` as a CP candidate, `gen.outstanding` at its ceiling) are the measurements that surfaced the inheritance — a readers/tree rule, assembled prompt unchanged, priced stage form remains register v6; **v13** adds R-B13 (combined filings are registrant-scoped), ruled by lane 13 at entry of lane 03's Entergy pair — one deposited verdict changes (7323 FY1996 ir ACTIVE_YE → INACTIVE by correction deposit) — a readers rule, assembled prompt unchanged, priced stage form remains register v6; **v14** amends R-D6 to v2 (holding, not balance-sheet carrying, grounds the held-warrant positive leg), priced by the 912544 FY2010 specimen pair — one deposited verdict changes (912544 FY2010 eq INACTIVE → ACTIVE_YE by entry of the deciding read) — R-D6 is a prompt rule, so the amendment is recorded against the assembly: the priced stage form remains register v6 carrying the v1 phrasing until a reassembly is priced, the divergence named in R-D6's provenance — all the same day); each rule carries its own version — an amendment bumps the rule's version and the register's, and the stage's form version (cited as resolver provenance on stage-decided rows, CORE.md) names the register version it was assembled from. Neither R-S4 nor R-S2 is a prompt rule, so the assembled prompt was unchanged through v5; **v6 changes the assembled prompt** (R-D2 is a prompt rule) — the assembled output now equals the form-C+AOCI state text priced in MODELS.md, and the adoption's stage form names register v6 from its next price. A rule is "known to work" when its priced error on adjudicated samples sits at the bar; the price is stated per rule where the sample supports it, and the enlarged panel (rules frozen) is the out-of-sample price still owed for every rule fitted on the 106-span panel.

**Citation key:** `[prompt]` = carried into the assembled decision-stage prompt · `[readers]` = binds reader adjudication · `[tree]` = implemented or priced in the feature tree / counts frame.

---

## A — Anchor

### R-A1 · Dates are read relative to the fiscal year-end anchor `[prompt][readers]` — v1

```prompt
ANCHOR RULE (binding): the user message carries an ANCHOR — the filing's fiscal year-end date. present_use means a position held at that year-end date. Read every date in the excerpt relative to the anchor, never absolutely: a stated maturity after the anchor, with no termination, settlement, or expiry stated, is a position held at year-end; an inception or entry date before the anchor says nothing by itself about whether the position was still held at the anchor; a position is historical_only only when the excerpt states it was terminated, settled, matured, or expired before the anchor date.
```

Provenance: the panel prompts originally carried no fiscal year-end date at all (4 of 16 panel filings have non-December year-ends); specimen 737468 FY2009 irA3 — the Lehman swap, reassigned 2009-03-31 and re-qualified 2009-05-01, is present_use only against the Dec 31, 2009 anchor. Priced: the anchor fix took every model to 0 missed present-use on the fixed panel.

## D — Decision rules (apply in order) `[prompt]`

### R-D1 · Year-end anchor decides present_use — v1

```prompt
1. Year-end anchor decides present_use: a position is present_use only if the excerpt ties it to the fiscal year-end — a year-end-dated notional/fair-value table, contracts stated outstanding at the year-end date, or a contract whose stated maturity falls after year-end with no termination, settlement, or expiry stated. An inception or entry date in an earlier year does NOT make a position historical_only by itself.
```

Provenance: ablation rule set, 2026-11-29 (autopsies of the original panel's errors). Priced: in-sample fit on the fixed panel under the enriched form, 0 errors; out-of-sample price owed on the enlarged panel.

### R-D2 · historical_only requires closure before year-end — v2 (ASC AOCI clause, owner-adopted 2026-11-29)

```prompt
2. historical_only requires the position to be closed before year-end in the excerpt: terminated, settled, matured, expired, or unwound in period; a prior-year comparative column alone; or residue of a closed position — e.g. an AOCI reclassification row for swaps settled in an earlier year, with zero current-period position columns. A reclassification or amortisation tail is evidence of a past position, not of no position. AOCI, categorised as ASC categorises it: accumulated other comprehensive income corroborates present_use only for a live hedge — a position still held at the anchor whose effects are deferred in AOCI. Reclassification out of AOCI for a discontinued hedge is historical_only in both its forms (the amount reclassified in the period and the balance still running off), and a bare reclassification row can never ground present_use. The residue signature — a nonzero reclassification amount with zero current-period OCI recognition and no position in the current fair-value table — is historical_only. AOCI that is not derivative AOCI at all (pension, securities, translation) is never derivative evidence in any direction.
```

Provenance: specimen 916540 FY2012 irA1 (AOCI residue of swaps discontinued Dec 2010 — historical_only, not false_friend). Priced miss under the plain fixed form: irA1 was 1 of the 3 verified-wrong accepted decisions (called false_friend at p = 1.00 — the fully-confident stratum's one accepted error). Under the enriched form: in-sample 0; out-of-sample owed. **v2 price (2026-11-29, Jev 1.14, form C + this clause, full panel): agreement .981 → .991 (105/106)** — the clause flipped 916540 irA4 false_friend → potential_only (gold) and moved irA1's mass toward historical_only (present_use .54 → .47, historical_only .15 → .22) **without flipping irA1's argmax**; irA1 sits below the bar in both forms, so the stage routes it rather than accepting it either way. Cost of the clause: accepted-at-bar fell 91 → 84 (more spans route to readers), accepted errors 0 in both forms. The clause is the owner's adopted ASC categorisation; its out-of-sample price is owed on the enlarged panel with the rest of the register.

### R-D3 · Policy and mechanics language is false_friend — v1

```prompt
3. Policy and mechanics language is false_friend, not potential_only, when it only states how derivatives are accounted for or that the firm may/from time to time does use them in general: hedge-accounting mechanics, designation and effectiveness language, fair-value hierarchy and valuation-methodology text (including "the fair values of X contracts are based on..."), definitions, and generic capability statements with no named programme, amount, or date.
```

Provenance: specimens 1624794 FY2018 irA2 and 737468 FY2009 irA2 (Note 1 / policy boilerplate over real positions held elsewhere in the filing). Priced miss under the plain fixed form: both spans are 2 of the 3 verified-wrong accepted decisions (called potential_only at p = 0.80 / 0.84 — the band's entire verified error, 2/79 = 2.5%). Under the enriched form: in-sample 0; out-of-sample owed. This boundary (boilerplate vs stated programme) is the stage's thinnest — it carries the verification sampling's attention first.

### R-D4 · potential_only is reserved for a stated programme with specificity — v1

```prompt
4. potential_only is reserved for a stated forward programme or intent with specificity the boilerplate lacks: a named instrument class the firm states it enters into to manage a named exposure, a risk-factor menu of instruments it may use, or hypothetical/sensitivity illustration — still with no current position stated.
```

Provenance: specimen 916540 FY2012 irA4 (Note 1(15) standing programme language, no term debt outstanding — potential_only, verified in the trigger-(b) pass). The negative leg is R-D3.

### R-D5 · Explicit non-use is non_use; wrong-sense content is false_friend — v1

```prompt
5. Explicit non-use is non_use when the excerpt states the firm does not use or holds no derivatives (generally or of the class), including a named-instrument statement of absence. Product/business senses, compensation and plan-asset content, and another class's positions are false_friend for this class.
```

Provenance: ablation rule set; the register's explicit-non-use specimens (e.g. 1580808 FY2015 A10, 1390478 FY2015 Galena — Item 7A non-use statements confirmed in the coverage backfill).

### R-D6 · Warrants: held is eq present_use, issued is not an eq position — v2

```prompt
6. Warrants and equity: a warrant the firm HOLDS on another firm's stock at year-end — held unexercised and unexpired, its rights intact — is present_use for eq, whether or not the warrant is carried as an asset on the balance sheet. Carrying is the ordinary evidence of holding, not a condition: non-recognition stated to rest on collectability or gain-recognition grounds does not negate a holding the filing itself states. Warrants or conversion features the firm ISSUES on its own stock are not its equity-derivative positions — they make the span false_friend for eq unless a held equity contract is also stated.
```

Provenance: positive leg — specimen 1581760 FY2024 eqA2 (held related-party warrant, $3.9M at Dec 31, 2024). Negative leg — the register boundary R-B2 below (Galena / Humacyte issuer specimens). One rule, cited by prompt, readers and tree alike. **v2 (register seat, 2026-11-29):** the v1 "carried as an asset" phrase described the positive specimen's shape and is struck as a condition, priced by the 912544 FY2010 specimen pair — two whole reads of the original agreeing on every fact (Theatre Direct warrant, 5% fully diluted at $0.01 with put rights, received Dec 15, 2010 in the Broadway Sale, retained at year-end) and dividing only on the phrase: the filing states the warrant is not recorded because collectability of the sale consideration is not reasonably assured. A gain-recognition conservatism is a measurement event, not the position's absence — the same defect class as R-B3 v2's filer-stated zero. Lane 05's INACTIVE reading was correct under v1 as written; lane 03's ACTIVE_YE reading states the v2 rule. The priced stage assembly (v6) still carries the v1 phrasing until a reassembly is priced; the divergence is named here, and stage eq readings on held-but-unrecorded specimens correct at gold entry under v2.

### R-D7 · Amount size never decides — v1

```prompt
7. Amount size never decides: a small or de minimis stated position at year-end is still present_use.
```

Provenance: ablation rule set, 2026-11-29. Priced: in-sample fit 0 errors under the enriched form; out-of-sample owed.

### R-D8 · Judge the retrieved class only — v1

```prompt
8. Judge the retrieved class only: a position of a different class named in the excerpt (including a normal-purchase/NPNS forward of another class) does not decide this class either way; classify this class on its own evidence in the excerpt.
```

Provenance: ablation rule set; cross-class specimens throughout the panel (a different class's position is the commonest false_friend source after boilerplate).

## B — Register boundaries `[readers][tree]`

### R-B1 · A cross-currency interest rate swap grounds ACTIVE_YE in both fx and ir — v2

An outstanding CCIRS sets ACTIVE_YE in **both** the fx row and the ir row; each row's payload carries the flag (`fx.ccirs` / `ir.ccirs`) so the double-grounding is visible and countable. Provenance: owner ruling 2026-11-28 (CORE.md carries the full reasoning); specimens Crown FY2008 (the superseded fx-only convention) and DuPont 30554 FY2012 (flags confirmed in coverage backfill batch 1, states unchanged).

**v2 (adopted 2026-11-29, priced by lane 04's IR pass 3 on a census over the register's 223 IR filings): an express no-interest-rate-swaps statement defeats double-grounding for swaps not named CCIRS; a named CCIRS double-grounds regardless.** Double-grounding applies to swaps the filing names cross-currency interest rate swaps (or describes as exchanging interest streams in two currencies). A swap named only a **currency swap**, in a filing that expressly states no interest rate swap agreements are outstanding, grounds **fx alone**; the express statement is recorded on the ir row as the defeating evidence. Census price: 29 ccirs-flagged filings (24 ir ACTIVE_YE) and **no named-CCIRS filing carries an express no-rate-swaps statement** — double-grounding is uncontradicted on its own population; plain "currency swap" filings number 17, and exactly one has currency swaps outstanding beside the express statement — **Heinz 46640, Note 12** (~$350M "currency swap contracts" inside the Foreign Currency Contracts note; "there are no interest rate swap agreements outstanding"), read fx ACTIVE_YE / ir INACTIVE by batch J, whose reader deferred to the filing's own taxonomy and surfaced the call — this amendment is that call, priced and closed. The mechanical alternative (grounding ir ACTIVE against the filing's own express statement) would manufacture a false present-use. Keying note: the specimen report is Heinz's FY1998 report (accession 0000950132-98-000557, anchored Apr 29, 1998); its rows stand re-keyed to FY1998 (batch J read it under the FY1997 queue slot). The owed FY1997 re-read landed 2026-11-29 and found a different configuration, as this note provided for: the FY1997 report (accession 0000950132-97-000553) carries ~$400M of merely currency-named swaps and **no** express no-interest-rate-swaps statement — its ir INACTIVE rests on looked-and-absent over the whole read, and no CCIRS double-grounding arises. The specimen's price attaches to the FY1998 anchored read at its own key; the rule stands on the census.

### R-B2 · Issuer instruments are out of the eq class; they are recorded under eq.issuer — v1

Warrants and conversion features the firm **issues** are financing instruments, not derivative usage: the eq row's state prices contracts only (equity swaps, forwards, purchased options, and held warrants per R-D6), and issuer instruments are recorded in the eq row's `eq.issuer` payload so the specimens are never lost. Provenance: owner settlement 2026-11-28 (CORE.md); specimens Galena FY2015 and Humacyte FY2023 (SPAC warrant liabilities — the panel's user=1-with-no-class-flags shape). Priced adjudication error: 52827 FY2013 Rayonier eq stood ACTIVE_YE on its issued exchangeable notes until the coverage backfill corrected it to INACTIVE and moved the specimen to eq.issuer — the boundary's one register-state catch, priced by the backfill, not by any model disagreement.

### R-B3 · INACTIVE is licensed only by a whole read — v2

An INACTIVE row certifies the full candidate-walk read plus stem sweep happened (`read.coverage = whole`, CORE.md protocol items 1–3); `partial` caps the filing's rows at UNRESOLVED for any class the uncovered part could speak to. No model or triage form lightens this — the adopted decision stage changes routing, never the attestation (CORE.md, typed-decision stage). Provenance: the adjudication protocol, owner 2026-11-28.

**A filer-stated zero is not evidence toward INACTIVE** (v2, priced by lane 11's pass-2 zero probe, run derivative-nonuse-zero-20261129T121505Z over 222 held register bodies: 13 filer-stated zero hits in 9 filings, **zero of them grounding an INACTIVE class row** — sub-position zeros inside active books, margin-settled carrying zeros on live positions (Nelnet 1258602 FY2020, ir ACTIVE_YE), hypothetical and future zeros, zero as a rate level, and one true anchor-dated zero at the wrong scope, a derivative *liability* fair value of zero in a filing whose eq row is ACTIVE_YE on a warrant asset). A reader or cascade pass that treats a zero amount as absence manufactures INACTIVE rows out of active books; ZERO therefore does not join the non-use forms (FEATURES.md, `<class>.nonuse`). The one genuine shape — a position-table row zero or dashed across **all** period columns — is named and closed at **zero specimens**: R-S2 linearization destroys row identity, so no such claim can stand on the register's evidence form.

**Sampling a sweep's hit list is not exhaustion** (provenance note, 2026-11-29): the whole-read attestation covers every hit context of the class's stems, not a sample of them — priced by the 765880 FY2007 eq specimen, where a reader's warrant sweep sampled the first two warrant contexts (both risk-factor issuance prose), concluded INACTIVE, and missed the held-warrant passage ("Other Financial Derivative Instruments" — SEUSA warrants carried in other assets) further down the same hit list; the entered ACTIVE_YE stands on the passage, verified verbatim by the missing reader against its own extraction. A class verdict concluded from sampled contexts is a coverage defect in the read, whatever its `coverage` field states.

### R-B4 · The candidate unit is the filing's document set — v1

When a primary delegates its substance to an EX-13, the look routes to the exhibit and the state is read there; a delegating primary is never UNRESOLVED merely because the primary is a stub. Provenance: owner correction 2026-11-28 (CORE.md); specimens ADM 7084 FY2002 and Brinker 703351 FY2013 (exhibits held in `store/ex13/`; both adjudicated from the exhibits 2026-11-29 with `evidence_document=ex13` — ADM cp + fx ACTIVE_YE, the rest INACTIVE; Brinker all five INACTIVE — and their stage prices are owed as the EX-13 micro-panel when the exhibits' span maps land). **Named undecidability specimen for this rule's limit:** 60714 FY2002 — the exhibit's financial statements (F-1..F-68) cannot be obtained in readable form, so its rows stand UNRESOLVED naming the missing document; the rule resolves every delegating primary whose exhibit is obtainable, and this specimen prices the boundary of "obtainable".

### R-B5 · Programme language without use is INACTIVE, not EXITED — v1

EXITED_YE requires in-year use with none held at year-end; standing programme or policy language ("utilizes … when appropriate") with no position in-year and none at year-end is INACTIVE. Provenance: specimen 42888 FY2002 Graco — ir INACTIVE (policy language, "no such debt at December 27, 2002") against fx EXITED_YE in the same filing (in-year currency-hedge transactions, none outstanding at year-end); coverage backfill batch 3.

### R-B6 · "Not designated" is never "dedesignated" — v1

The dedesignated flag records a dedesignation **event**; never-designated language ("did not qualify and were not designated") is not one. Provenance: coverage backfill batches 1–3 — dedesignated = false on all 90 re-read states, with never-designated language present in several; the distinction is recorded here because the surface forms are one word apart.

### R-B7 · Embedded derivatives: bifurcation is the gate — v1

An embedded feature is classed by ASC's own line (owner ruling, adopted 2026-11-29, in the amended form: no bifurcation is non-usage):

- **Bifurcated** — the filing bifurcates the feature and carries it as a derivative asset or liability: it **classes by its underlying** like a freestanding contract (embedded is a difference of form, not of kind), recorded with the `embedded` payload key (FEATURES.md) so the population can be split by form. The panel's keyword counting fires on this text either way, so classing them in keeps panel agreement honest.
- **Not bifurcated** — the filing concludes the feature is not bifurcated (clearly and closely related to its host, or "no embedded derivatives required bifurcation"): that is **non-usage**, not merely looked-and-absent — under ASC the feature was never separated from the host contract, so no derivative position exists to record.
- **Underlyings outside the five classes** (revenue, contingency, change-of-control): recorded as non-class positions on a row note for whole-document completeness, grounding no class state, flagged `embedded` the same way.
- **Carve-out:** an embedded conversion or feature in the firm's OWN issued instruments stays `eq.issuer` under R-B2 — the firm is the option's writer, as financing — and is not classed by underlying.

Specimens: Humacyte 1818382 FY2023 (Revenue Interest Purchase Agreement put, bifurcated at $2.4M inception and remeasured at year-end, and the JDRF embedded member — both non-class underlyings, recorded as non-class positions); Veru 863894 FY2023 (change-of-control embedded derivative in the royalty agreement, carried at $1.3M fair value at year-end — non-class underlying, recorded the same way); NJR 356309 FY2012 (park-and-loan gas-borrowing embedded derivative accounted for as a forward sale — a cp-underlying embedded form; the cp row stands ACTIVE_YE on the filing's freestanding positions, the embedded member an additional flagged grounding); Xos 1819493 FY2023 (embedded derivative in the firm's own convertible debenture — eq.issuer side, terminated before year-end). Census on adoption (2026-11-29): every register row mentioning an embedded form was re-read against this rule — **no deposited row needs supersession**; the four specimens stand as recorded.

### R-B8 · Permission is not use — v1 `[readers]`

A statement of what a firm **may hold or may enter into** — permissive, forward-looking language — is not present_use at the fiscal-year anchor, whatever class it names (owner ruling, 2026-11-29: "Some firms end up stating what they may hold or enter into in the future, which is not active users at the fiscal year"). This is the named principle standing behind R-B5's programme-language INACTIVE reads and behind the stage's potential_only state (R-D4); its prompt-side embodiment at the priced form is R-D4's reservation as assembled, and carrying this text into the assembly is a form change priced at the next form version, not a mid-pass edit.

The principle heads **one family — permission/practice language without a position at the anchor** — in two named forms, which differ in evidence shape and are kept distinct on the record:

- **Permissive form** — may/authorized language: the firm (or its regulator) grants a power to enter positions in the future; no position, past or present, is claimed. Specimens: Molex 67472 FY1999 ("occasional use of foreign exchange contracts" — INACTIVE beside its cp ACTIVE_YE); ConEd 23632 FY1997 programme language beside its explicit non-use statement; and **authorized-but-unexercised-on-the-face** — Southern Union 203248 FY1998/FY1999 cp: a regulator-authorized seasonal hedging fund (MPSC Experimental Price Stabilization Fund) with pass-through mechanics described and no stated transaction in either year, plus its FY1997 instance (the authorization issued after that anchor). Priced against this ruling 2026-11-29: an authorization to enter in the future is a may-enter statement, so the shape takes this rule's name and leaves the unnamed-specimen queue.
- **Stated-practice form** — present-tense practice language: the firm states that it does buy/sell protection or otherwise transacts, but no position at the anchor is stated anywhere in the document set; INACTIVE under the R-D1 anchor test. Specimen: Annaly/Lennar-era 1628280 FY2018 cr (Item 7A states the practice of buying CMBX/CDX protection; no position, notional, or carrying value at year-end appears) — the direct contrast to the same CIK's FY2020, where a stated year-end position reads ACTIVE_YE.

The family boundary that does the work in both forms is the anchor: language about powers or practices is never searched for a position it does not state, and a position stated at the anchor decides regardless of the language around it. The panel's vocabulary cannot make this distinction at all — its counts fire on the permission and practice text alike — which is why the family is recorded here, where the classifier seats read it.

### R-B9 · NPNS-elected physical contracts are non-usage — v1 `[readers]`

A contract the filing states qualifies for, or is accounted for under, the **normal purchases and normal sales exception** (ASC 815-10-15) is a physical-delivery contract the standard itself scopes out of derivative accounting: it is **non-usage** for its class, grounding no state — not a derivative position the firm happens not to mark. The election must be the filing's own statement about the contract; physical-delivery terms alone, without the stated election, do not carry it, and a contract the filing carries at fair value as a derivative is a position however physical its settlement. Specimens — the register's only two true elections, priced by lane 11's non-use pass (2026-11-29): 1481792 FY2022 cp (natural-gas forward purchases, Note 13 — the row's note records the counterfactual, priced as usage the row would be ACTIVE_YE, which is what makes the election rather than the prose the deciding fact); Indiantown Cogeneration 927632 FY2000 cp (Lodestar/FPL physical-delivery contracts, Note 2). Every other NPNS mention in register evidence is an adjudicator noting the exception's absence — the form is rare, not common. Adoption is declarative of the reads already on the register: both specimen rows stand INACTIVE as deposited, and no row needs supersession.

### R-B10 · Own-share forwards: a contract entered is eq present use; an instrument issued is eq.issuer — v1 `[readers]`

A forward contract on the firm's own shares is classed by the side of the instrument the firm stands on. Where the firm **enters a bilateral contract as a party** — a forward purchase agreement with a named counterparty — a contract outstanding at the anchor is **eq present use**: the firm holds a position whose value moves with its own share price, entered the way any eq contract is entered, under the register's ASR-inclusive boundary. Where the form is an **instrument the firm issues** — puts it writes on its own shares, the warrants and convertibles of R-B2 — the issuer rule governs: `eq.issuer`, never an eq position. Programme language about own-share forwards with none outstanding at the anchor is INACTIVE under R-B5/R-B8, not EXITED. Specimens: Kansas City Southern 54480 FY1996 eq ACTIVE_YE (forward stock purchase contract with a bank counterparty, entered 1995, 800,000 shares remaining at the anchor, net cash/share settlement election); Cabot 16040 FY2000 eq INACTIVE (programme language, none outstanding — the absence whose classification home lane 11's A4 found missing); Darden 940944 FY1999 written own-stock puts under `eq.issuer` (the writer side); Cummins 60667 ASR specimens (adjacent entered-contract forms pricing as eq usage when entered, per lane 11's pass). Adoption is declarative: the deposited reads stand as recorded, and no row needs supersession.

### R-B11 · Commodity futures ground CP usage on the filer's stance as a party — v1 `[readers]`

A futures mention grounds CP present use when the filing reads the filer as **a party to the instrument** — positions entered/held/outstanding, bought/sold, the filer's own margin, the filer's own gains/losses — and does not ground it when the mention is the **CFTC frame**: registration, regulation, clearing, exchange membership. The separation is stance, not admissibility: commodity futures are not forbidden, and the read-time question for a futures specimen is the filer's stance toward the instrument. The hit≠usage doctrine stands at counting level unchanged — futures hits stay hits, nothing is stripped at harvest or count.

Provenance: owner clarification 2026-11-29, first carried as the FEATURES.md CP accounting note; **promoted to a rule on lane 06's priced evidence (CP pass 2, 2026-11-29)**: occurrences of "commodity futures" on the enlarged register, classed ±25 tokens by party markers vs CFTC-frame markers — raw phrase precision .679 / recall .306; the **stance form prices precision .875 / recall .226 (tp 14, fp 2) and is adopted as a leaf**; stance+contested prices .739 and is rejected. The two named populations separate exactly as the rule reads: Bonanza Goldfields 1439264's 3 occurrences are **all frame, zero stance** — separated by the discriminator, not by an exclusion — while Dean Witter 737000's 12 occurrences carry **zero stance** (3 frame / 4 contested / 5 unmarked) and its position is kept by the VaR leaves and the recall pair: the stance leaf and the VaR leaves are complementary by population. Recall bound stated with the rule: the stance leaf **spots** — its .226 recall means a futures population with no party markers in window is not thereby absent, and no INACTIVE verdict rests on the stance leaf's silence.

### R-B12 · Generic instrument terms require class context — v1 `[readers][tree]`

A generic instrument term with **no class prefix** — bare *swaps*, *forwards*, *futures*, *options*, *contracts* — **spots nothing on its own and counts toward no class**. It prices only in combination with class context: a class anchor (a class-named instrument, a notional/fair-value anchor of that class), the filer's stance as a party (R-B11's form), subject attribution through the self-reference forms, or era context that names the class. A leaf, count, or candidate built on a bare generic term is vocabulary mass, not evidence; any pricing that lets a generic term carry a class verdict on its own is mispriced under this rule, whatever its measured precision on a pooled sample (detectors spot per class — SPEC §7).

Provenance: **acct-cik's operating form, inherited under the convergence rule** (owner correction, 2026-11-29) — this is not a programme invention. In acct-cik, generic bases compose with context, and its loose tier admits a form only with context or accumulation around it; the programme's term lists hold the same inherited standing. The rule is recorded here so every lane's pricing inherits the form explicitly. The day's prices are the programme-side measurements that surfaced the need to state the inheritance, not the rule's origin: pooled `forward contracts` reading as IR/FX prose inside CP (lane 06's CP passes); `rate swaps` failing as a CP candidate (lanes 03/06 — a term carrying another class's prefix is that class's evidence, not generic mass); lane 11's `gen.outstanding` at the 500,000 ceiling, unusable for sizing (a generic-term hit population too broad to size a draw). The rule is also the FEATURES.md combination principle stated for the generic-instrument family: these terms are inputs to combination pricing, never priced verdict forms.

### R-B13 · Combined filings are registrant-scoped — v1 `[readers]`

A body carrying several registrants (a combined filing) is read **per registrant**: a position grounds a state for a CIK only where it is attributable to that registrant's own operations in the body. Positions sited at the parent or at another registrant's level ground the **parent's** row — the consolidating parent's own statements carry its subsidiaries' positions, so positions flow **up** to the parent CIK, never down or sideways to a co-registrant. A co-registrant with no attributable position is INACTIVE on a whole read of the body, not ACTIVE on the combined complex.

Provenance: lane 03's round-1c pair from Entergy Corp's combined FY1996 10-K (accession 0000065984-97-000020, six registrants): the filing's derivative complex (A$900M notional of CitiPower interest rate swaps outstanding at Dec 31, 1996) sits at the parent / non-utility level, attributable to neither utility registrant. Entergy Arkansas 7323 was deposited on the consolidated scope (ir ACTIVE_YE) and Entergy Gulf States 44570 on the registrant scope (all INACTIVE), the pair naming the question. **Ruled registrant-scoped by lane 13 at entry (2026-11-29):** 44570 stands as deposited; 7323's ir cell corrects to INACTIVE by correction deposit citing this rule. Declarative of the register's standing attribution practice: 200155 FY1998/FY1999 (the parent 21267's book is not the subsidiary filer's) and CSW 81027 (the parent's consolidated statements carry SEEBOARD's positions on the parent's own row). The parent CIK's own row (65984 FY1996) is unaffected — the complex is the parent's on either scope.

## S — Stage form `[prompt][tree]`

### R-S1 · Candidate cutting must not split a sentence — v1

Candidates are extended to the nearest sentence boundary on both ends, and furniture lines (page markers, running headers/footers, "(continued)" lines, TOC lines) are stripped before cutting — furniture both breaks prose and hides the break. Provenance: verified specimen 916540 FY2012 cpA4 (deciding sentence's head in the preceding span's range); census on the fixed panel against source texts — 27/106 spans begin mid-sentence, 20/106 end mid-sentence, 3 of Jev's 6 fixed-panel errors sit on truly split spans (MODELS.md, candidate-boundary census).

### R-S2 · Input contract: raw linearized text — v3

The stage's input is raw linearized text — no normalization beyond the mechanical HTML-to-text recovery itself (tag strip, entity decode):

1. **No case folding** — case carries signal: ALL-CAPS header runs are a named false-positive class the rules judge, and defined terms are capitalized.
2. **No number normalization** — banned programme-wide already; the zero lexicon and de minimis rules read surface forms (0 / none / nil / $-).
3. **No hyphen/dash normalization** — hyphenated surface forms are load-bearing (zero-cost collars). (Entity decode inside the recovery — `&mdash;` → `-` — is part of that mechanical recovery, not text normalization.)
4. **No header stripping in span text** — acct-cik's `remove_caps` was a counting-stage filter; Jev spans keep headers in context and the rules judge header/TOC mentions as false_friend. Deleting text upstream removes evidence the rules are written to decide. Confirmed in the stream as built: counts and spans are two consumers of the same body — `process_one` computes the counts and calls `build_spans` on the one `html_to_text` output.
5. **Table geometry/alignment: OFF entirely** — tables linearize in reading order, captions kept (they carry class vocabulary); alignment is a value-extraction concern and this stage extracts no values.

Every span's user message carries a document-role field (primary / ex13) alongside the anchor — the reading rule is unchanged by the role (present_use = a position held at the **filing's** fiscal year-end, whichever document in the set states it; the exhibit's own dating never anchors), but the role is context the decision carries, since a delegating primary means the exhibit is the substantive surface.

**Decode defect and cure (2026-11-29):** the stream's recovery as first built decoded only a fixed named-entity list; numeric character references (`&#8212;`, `&#160;`, `&#32;`, `&#8220;` …), present in 58 of 60 seg1 source bodies, passed through as literal text into spans, candidate files, and every panel excerpt — all 106 fixed-panel excerpts carried them. Verified on the seg bodies: the sources are single-escaped (no `&amp;#` double-escaping anywhere); the extractor's decode was the gap. The cure is full stdlib decode (`html.unescape`) in the stream's candidate path — the recovery of record from this version. The repo's own extractors already decode fully (stdlib HTMLParser, `convert_charrefs=True`); no tree-building parser exists anywhere in this pipeline — extraction is the stdlib event parser or plain tag-strip, block tags to newlines, script/style skipped, no DOM, no bs4. **Burden consequence:** every fixed-panel price on record was earned on entity-literal text and reads as INTERIM until the decision-model rows re-price on decoded text; the decoded panel stands at `scratch/stream/bakeoff/fixed/users-decoded/` (106/106 files changed under decode).

**Burden note:** every price on record was earned on unnormalized spans — any future normalization proposal is a change against the panel under result preservation, re-priced before adoption, never a preprocessing tweak. Provenance: CORE.md typed-decision stage, form of record (owner adoption, 2026-11-29), rationale clauses per the owner's input-form ruling 2026-11-29; linearization per SPEC §2 (no table geometry or reflow — tables are state evidence read in linearized form).

### R-S4 · Dedupe across the document set before spend — v1

Jev decides spans, not filings, so a delegating filing's document set is deduped at filing level by span identity before any decision spend: where the EX-13 repeats primary text, the same span decided twice is wasted budget. A disagreement between two copies of the same text is an extraction signal — recorded, never averaged away. Provenance: owner form ruling 2026-11-29 (EX-13 form for the decision stage). First exercise: the EX-13 micro-panel (Brinker FY2013, ADM FY2002) — both primaries are shells whose sweeps record zero derivative stems, so no duplicate span identities exist across either document set and the dedupe check passes trivially; the rule binds the general stage, where primaries carry substance.

### R-S3 · The routing bar and the verification triggers — v1

A decision is accepted at p(chosen) ≥ 0.80; below-bar spans, conflicting decisions, residue-heavy filings and EFTS-disagreement cells route to readers (disagreement cells verified at 100%, never sampled); accepted decisions in the band 0.80 ≤ p < 1.00 are verification-sampled per wave (the larger of 20 spans or 25% of the band, draw recorded; a band under 20 verified whole); verified-wrong accepted decisions are priced misses, and a verified present-use miss of either sign pauses stage-decided flow for the affected class × era until re-priced. Provenance: CORE.md typed-decision stage (owner adoption, 2026-11-29), priced in MODELS.md: accepted 103/106 on the fixed panel, verified-wrong accepted 3/103 (2.9%), verified missed present-use 0, verified false present-use 0. Named limit carried with the price: trigger (a) sampling does not reach the p = 1.00 stratum, which carried 1 of the 3 accepted errors (1/24, 4.2%).

---

## Prompt skeleton `[prompt]`

The assembler wraps the `[prompt]` rules in this skeleton (decision-type definitions and output contract). The skeleton is register text like any rule — amending it is a register amendment.

```prompt
You are a typed decision stage for derivative-use classification in SEC annual filings (10-K). You receive ONE candidate excerpt from a filing, retrieved under a stated risk class (ir = interest rate, fx = foreign currency, cp = commodity, cr = credit, eq = equity). Decide what the excerpt itself shows about the FIRM'S OWN derivative positions in that class at the filing's fiscal year-end.

Decision types (choose exactly one):
- present_use: the excerpt states a derivative position of this class held by the firm at the fiscal year-end — e.g. contracts outstanding at the year-end date, a year-end notional or fair-value table for the class, "at <year-end date> the Company had ... outstanding".
- historical_only: the excerpt's position content is strictly prior-period, comparative, or concerns a position terminated/settled before year-end.
- potential_only: policy language, hypothetical or risk-factor menus, "may enter into", stated intent — no current position stated.
- non_use: the excerpt explicitly states the firm does not use, or holds no, derivatives of this class (or derivatives generally).
- false_friend: the excerpt matched keyword stems but is not a firm derivative position of this class — compensation/option-plan tables, pension or benefit plan assets, another class's derivatives, instruments the firm ISSUES (its own warrants/convertible debt are not equity-derivative positions of the firm), product/business senses of the words, or accounting boilerplate with no position content.

Rules:
- Judge only what the excerpt states, in context. A position of a DIFFERENT class is false_friend for this class.
- Comparative tables that include the current year-end as a column with a stated position count as present_use; tables showing only the prior year-end count as historical_only.
- deciding_span: quote the shortest verbatim passage from the excerpt that decides the decision (at most 240 characters). For false_friend with no single deciding passage, quote the passage that shows the true sense.
- state_implication: present_use -> "supports_active_ye"; historical_only -> "supports_exited_or_prior_only"; non_use -> "explicit_non_use"; potential_only or false_friend -> "no_position_evidence".
- risk_class: the class the excerpt's position content (if any) actually belongs to: one of ir, fx, cp, cr, eq; if the excerpt has no derivative position content at all, return the class you were given.
```

Assembly order: skeleton, then R-A1, then the D rules in id order under the heading "Decision rules (binding, apply in order):" — R-D1…R-D8 statements already carry their numbers.

## Undecidability specimens

Named specimens whose residue no rule resolves, priced as the register's open boundary:

- **60714 FY2002 (document-set limit, R-B4):** the EX-13's financial statements cannot be obtained in readable form; the filing's rows stand UNRESOLVED naming the missing document. Not a classification undecidability — a document-availability one; it resolves the day the exhibit is captured, and until then it prices what "obtainable" means.

No classification residue form currently stands undecidable: every priced residue on the panel and in the backfills has resolved into a rule above. The first that does not will be named here with its specimen, per the resolution rule.
