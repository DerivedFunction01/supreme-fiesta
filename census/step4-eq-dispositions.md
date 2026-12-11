# Step 4 — EQ template dispositions

Scope: `generator2/data/templates/eq/` on `gen2/step4-eq` (base `676141804`). 48 records authored: positions 12 · activity 5 · events 3 · dedesignation 0 (named gap) · denials 5 · consequences 3 · tables 3 · context 3 · programs 3 · issuer 11. Validation: package loaders + `validate_all()` over the worktree tree — **zero findings**; all slot sources resolve against step-3 stock.

## The issuer/position separation (the convicted category-bleed specimen)

The two families' grounds are disjoint by construction, and the disjointness is literal in the data:

- **positions / activity / events / consequences** records carry a position state as `grounds` (`ACTIVE_YE` / `EXITED_YE`). A form enters these families only where the filing's own classification makes it a position the eq row prices: contracts the firm **entered** as a party (R-B10), warrants **held** over another firm's shares (R-D6), and freestanding own-share instruments the filing **liability-classifies** as derivatives (R-B2 v2–v4 — T16/T20 live here, not in issuer).
- **issuer** records carry `grounds: "eq.issuer"` — a value no position family uses. The family holds instruments the firm **issues** or stands on the issuer side of, where the filing equity-classifies them or the R-B7 carve-out applies: equity-classified issued warrants and written puts, PRIDES/DECS units, own-issued embedded features (bifurcated or not — R-B2 v3's freestanding-vs-embedded line keeps T15's BCF here), the purchased-call/sold-warrant overlay in its equity-classified convertible-hedge form (R-B2 v4), equity-classified own-share forwards (T19), and forward sale agreements as offering instruments (T18).
- The same instrument name (warrant) therefore appears in both families, decided by the filing's classification, never by the label — the exact line whose absence was the bleed. No record sits in both, and no issuer record realizes a position state.

`realizes` on issuer records names the instrument's lifecycle stage in the shared vocabulary (INITIATE for issuance forms, HOLD for instruments outstanding at the anchor, EXIT for the PRIDES settlement leg); the R-B2 payload semantics ride on `grounds`, which is where the families separate.

## Mined record (S6, `census/mined-templates-eq.md`) — per-item dispositions

Surface key: **P** = phrase-series (template/patterns surface), **B** = bag-of-words (array surface — the item's vocabulary also serves the anchor/fence sets; the array stock itself is step-3 foundations, cross-referenced here, not edited by this lane).

| Item | Disposition | Records | Surface |
|---|---|---|---|
| T1 sold puts on own shares (pre2001) | carried consolidated — put leg in issuer; the repurchase-program approval frame consolidated into the standing programme form | `eq-iss-written-puts`; frame cited by `eq-prog-repurchase-standing` | P |
| T2 warrants issued with convertible preferred (pre2001) | carried literally | `eq-iss-warrants-with-preferred` | P |
| T3 prepaid forward + collar on investee shares (pre2001) | carried consolidated — split under the membership rule into the holding form (two variants, asset/liability) and its context leg | `eq-pos-prepaid-forward-collar-asset`, `eq-pos-prepaid-forward-collar-liability`, `eq-ctx-investment-exposure` | P |
| T4 PRIDES/DECS units in EPS equivalents table (pre2001) | carried consolidated — split into the unit form and the table family (header + row) | `eq-iss-prides-units`, `eq-tab-equivalents-header`, `eq-tab-equivalents-row` | P |
| T5 PRIDES settlement issuing shares (fas133) | carried literally | `eq-iss-prides-settlement` | P |
| T6 ASR program mechanics (fas133) | carried literally — ASR forms live in `programs` by the class-named family rule, not in activity | `eq-prog-asr-mechanics` | P |
| T7 own-share equity swap, matured and rolled (fas133) | carried consolidated — split into holding, roll-entry, maturity-event, and context records sharing provenance | `eq-pos-own-share-swap`, `eq-act-swap-roll-entry`, `eq-evt-swap-matured`, `eq-ctx-own-share-price-risk` | P |
| T8 no-cost collar as the hedging instrument (fas133) | carried literally as the menu form; its designation fact consolidated into the designated-holding form | `eq-pos-menu-collar`, `eq-pos-designated-collar` | P |
| T9 equity index futures, insurance separate accounts (fas133) | carried literally | `eq-pos-index-futures-separate-accounts` | P · B (index/futures vocabulary) |
| T10 embedded derivatives in convertible notes / CODES (fas133) | carried literally — R-B7 carve-out: own-issued embedded stays issuer-side | `eq-iss-codes-embedded` | P |
| T11 zero-premium collar + covered calls on investee (fas133) | carried consolidated — split into entry, covered-call, and holding records | `eq-act-enter-collar`, `eq-act-covered-calls-sold`, `eq-pos-collar-investee-holding` | P |
| T12 held warrant carried at fair value (fas133) | carried literally — R-D6: holding, not balance-sheet carrying, grounds the leg | `eq-pos-held-warrant-fv` | P · B (warrant + fair-value vocabulary) |
| T13 collared ASR (fas161) | carried literally — programmes family, as T6 | `eq-prog-asr-collared` | P |
| T14 purchased call / sold warrant overlay (fas161) | carried literally as ONE record — the mined record attests neither leg alone, so the pair is the record | `eq-iss-overlay` | P |
| T15 bifurcated BCF as derivative liability (fas161) | carried consolidated — split into the bifurcation form and the warrant reclassification form; both issuer-side under the R-B7 carve-out | `eq-iss-bcf-bifurcated`, `eq-iss-warrant-reclass-to-equity` | P |
| T16 warrants failing indexed-to-own-stock (fas161) | carried consolidated — the classification form is a POSITION (R-B2 v2: liability-classified grounds the eq row); its expiry leg split to events | `eq-pos-warrant-liability-fixed-for-fixed`, `eq-evt-warrant-expired` | P |
| T17 TRS on equity indices hedging annuity guarantees (fas161) | carried literally | `eq-pos-trs-index-program` | P · B (index TRS vocabulary) |
| T18 equity forward sale agreements (offsetting_asu) | carried literally — offering instrument, issuer side (shares issue only at settlement) | `eq-iss-forward-sale` | P |
| T19 prepaid forward classified in equity (offsetting_asu) | carried literally — the construction's substance is the classification reasoning (equity-classified own-share forward, R-B2 v4) | `eq-iss-prepaid-forward-classified` | P |
| T20 warrants failing indexed-to-own-stock, change-of-control provision (offsetting_asu) | carried consolidated — classification form in positions; its remeasurement clause consolidated into the earnings-consequence form | `eq-pos-warrant-liability-change-of-control`, `eq-con-fv-earnings` | P |

Mined totals: **carried literally 11** (T2, T5, T6, T9, T10, T12, T13, T14, T17, T18, T19) · **carried consolidated/split 9** (T1, T3, T4, T7, T8, T11, T15, T16, T20 — every survivor named above) · **dropped 0**. "Literally" means the construction survives whole as template record(s) with mined slots abstracted to the record form's slot kinds; no mined construction was dropped or silently merged.

## Records derived from the register and tagger (not the mined record)

| Record(s) | Source | Basis |
|---|---|---|
| `eq-pos-not-designated` | S8, R-B6 | the not-designated STATE lives in positions; designation language is era-gated out of pre2001 (nonsense class 4) |
| `eq-pos-designated-collar` | S6 T8/T11 | designated cash-flow-hedge holding form for the collar complex |
| `eq-den-absence`, `eq-den-did-not-hold` | S9, lane 11 NU-2 | the priced none-outstanding forms, split by voice: reporting-frame absence vs the firm's own did-not-hold statement (paradigm-driven: negate_do + hold) |
| `eq-den-do-not-hedge` | S4, `EQ_DO_NOT_MITIGATE_REGEX` | NU-1 express non-use, EQ form |
| `eq-den-trading-denial` | S4, trading clause forms | the class denials family's trading-denial form (plan: it also rides shared/stance) |
| `eq-den-not-authorized` | S8, R-B8 | NONUSE denial subform: not-authorized |
| `eq-con-aoci-live`, `eq-con-aoci-residue` | S8, R-D2 v2 | AOCI live + residue subfamilies; EQ attestation is the register rule + the designated-collar complex, not a mined EQ specimen — named as such |
| `eq-act-partial-termination`, `eq-evt-swap-terminated-early` | S4, verb_core termination builders | the decrease leg and the EARLY exit leg |
| `eq-act-increase-holding` | S6 T7 complex | the increase leg of the roll family |
| `eq-tab-position-row` | S4, table_processor header vocabularies | the fas161 tabular position-row form (era-gated to fas161+) |
| `eq-ctx-shares-outstanding` | S1, old2 `ownership_data.py` | issued-shares context (issuance role, no position claimed) |
| `eq-iss-warrant-equity-classified` | S8, R-B2 v2 specimen 1581760 FY2024 | the equity-classified side of the classification split, stated as its own form |
| `eq-prog-repurchase-standing` | S8 R-B5 + S6 T1 frame + S9 NU-5 (Cabot 16040 FY2000 eq) | standing programme language grounds nothing (R-B5/R-B8): `grounds: none` |

## Dropped with reason (source populations outside the mined 20)

- **Stated-zero as a non-use form** — dropped. R-B3 v2: a filer-stated zero is not INACTIVE evidence and ZERO does not join the non-use forms; the one genuine shape (a position-table row zero across all period columns) is closed at zero specimens. No denials record carries it.
- **Equity compensation keyword mass** (tagger `EQUITY_COMP_KEYWORDS`, ~29 terms: RSU/PSU/ESPP, vesting, share-based payment…) — dropped from this scope. It is exclusion/genre mass, homed in `contexts/compensation` and the falsepos families (sibling lanes), not EQ derivative prose.
- **Naked ambiguous-base lists** ("options and warrants") and **plain warrant mentions without liability/derivative context** (tagger guard inventory) — dropped from this scope. Guard mass; its home is `falsepos/` under its first kill (sibling lane).
- **Equity variance swap as a standalone instrument** (S5 `CATEGORY_EXTRAS["EQ"]`) — dropped as a template family. Variance is a combination-only mechanism value (matrix M12), never an instrument record, and no standalone construction is attested in the mined record. The other two EQ extras (dividend swap, total return equity swap) are entity stock, landed at step 3.
- **Old2 `eq_data.py` sentence classes** — not authored in this scope. The matrix's S1 disposition sends per-class sentence classes to the frame families (shared lane); the four old2 EQ compositions (equity forward / option / warrant / swap) are entity records, landed at step 3 in `entities/instruments/eq.json`, not templates.
- **The alt's `w_emb.py` warrant/embedded generator functions** — not extracted directly: the acct-cik tree is not reachable from this VM (it sits on local-main; the step-1 census read it over the venue forwarder). Their output families (warrant issuance / fair-value / remeasurement, embedded identification, classification reasons, down-round features) are covered in this scope by the mined record's fixture-attested forms (T2, T12, T15, T16, T20, T10) and the register's classification split; the census's S3 disposition (decompose the outputs, never import the expanders) stands, and any w_emb-only form not in the mined record is unextracted rather than dropped — a named residual for a pass with source access.

## Lifecycle completeness — EQ

| Stage | Cell state |
|---|---|
| Inception (activity) | forms: collar entry, covered calls sold, swap roll entry, ASR entry (programmes family) |
| Holding (positions) | forms: 12 records across designated / not-designated / liability-classified / menu subfamilies |
| Change (activity) | forms: increase holding, partial termination (decrease), roll pair |
| Exit — EARLY (events) | forms: swap terminated before term, with settlement |
| Exit — ON-TIME (events) | forms: swap matured; liability-classified warrants expired unexercised |
| Dedesignation (dedesignation) | **NAMED GAP** — no EQ dedesignation event form is attested in the mined record, the register specimens, lane 14's designation event-form inventory (IR-centric), or the tagger guard inventory. The file stands with zero records; class-general designation event forms are the shared lane's `shared/designation` family. Authoring an EQ form by crossing the class-general form with an EQ instrument would be an unattested crossing. |
| Discontinuation (events, per plan) | **NAMED GAP** — same basis as dedesignation: no EQ discontinuation specimen in any source available to this lane. |

Further named gaps and era limits:

- **Held-side warrant exercise** — no specimen (expiry is attested only for the liability-classified issuer complex, T16). Gap.
- **Held-host bifurcated embedded equity form** — no specimen: both mined embedded constructions are own-issued and fall under the R-B7 carve-out into issuer. A bifurcated equity-underlying feature in a held host would file in positions under R-B7; the cell stands empty until attested. Gap.
- **Separate-account index futures** — attested fas133 only (T9); later eras are a gap the coverage step prices, not an oversight.
- **ASR forms pre-2001** — excluded by era, not a gap: the form postdates the era in the captures (era-impossible form, census nonsense class 4).
- **Held warrant, pre2001** — the FV-remeasurement form's register specimens (R-D6: FY2010, FY2024) and mined specimen (FY2008) span fas133–offsetting_asu; no pre2001 held-warrant form is attested. Gap, named.

## Foundations findings (step-3 stock; flagged, not edited — outside this lane's scope)

1. `entities/instruments/eq.json`: `prepaid_forward` declares eras fas133+ only, but mined T3 attests the prepaid forward (with collar) in a FY2000 pre2001 filing. The EQ templates declare pre2001 on the specimen's evidence; the entity record's era list should be re-derived at fan-in.
2. There is **no EQ collar composition** in the entity stock — the collar records are CP-classed (`commodity_collar`, surfaces include bare "collar") and FX-classed (`currency_collar`). EQ collar templates (T3, T8, T11 — three mined constructions) slot the instrument by form (`filters: {form: "collar"}`) since no eq-classed collar record exists to name by id.
3. There is **no plain equity-swap composition** — `equity_trs` (total return swap) is the nearest record; T7's own-share swap templates slot by form (`filters: {form: "equity swap"}`).

## Form notes

- Every fixed span carries a reason from the closed set and a resolving citation; verbs from the paradigm inventory are paradigm slots throughout (the one specimen-locked exception class: spans whose priced wording itself contains a paradigm form carry SPECIMEN_LITERAL or TERM_OF_ART with the rule/specimen cited — e.g. the fixed-for-fixed clause under R-B2, the do-not-mitigate form under its tagger specimen).
- Two wording cures were applied at validation, both meaning-preserving: "accounted for it as" → "accounted for the feature as" (T15) and "determined that it is" → "determined that the contract is" (T19) — the self-reference value "it" may not sit in a fixed span, since subjects are dynamic.
- Era variation is by era-ranged record variants inside the family files (the two prepaid-forward variants; the two liability-classification variants T16/T20 with different defeating provisions); no era folders exist.
