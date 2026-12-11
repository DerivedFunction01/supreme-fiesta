# Step 4 — falsepos scope dispositions

Lane: step-4 FP templates (`gen2/step4-fp`, base `676141804`). Authored: **84 template records in 27 files** under `generator2/data/templates/falsepos/`, organized by first-kill in chain order; every record declares `grounds: fp-only`, `category: falsepos`, and a `defeated_by` field naming its defeating authority — a register rule id where the register carries the kill (R-A1, R-B12, R-B14, R-D2, R-D4, R-D7, R-D8), otherwise the tagger guard construct that defeats the form on the detection side. Validation: package loaders + `validate_all()` over the whole tree — **zero findings** (smoke pre-check; the union gates once at fan-in).

## Records authored per first-kill family

| First-kill | File | Records |
|---|---|---:|
| unanchored | `unanchored/generic.json` | 3 |
| wrong-sense | `wrong-sense/cap.json` | 3 |
| wrong-sense | `wrong-sense/floor.json` | 2 |
| wrong-sense | `wrong-sense/lock.json` | 3 |
| wrong-sense | `wrong-sense/swap.json` | 3 |
| wrong-sense | `wrong-sense/option.json` | 3 |
| wrong-sense | `wrong-sense/forward.json` | 3 |
| wrong-sense | `wrong-sense/futures.json` | 2 |
| wrong-sense | `wrong-sense/hedge.json` | 2 |
| wrong-sense | `wrong-sense/calls-puts.json` | 3 |
| wrong-sense | `wrong-sense/derivative.json` | 3 |
| wrong-sense | `wrong-sense/catalogue.json` | 4 |
| wrong-sense | `wrong-sense/misc.json` | 7 |
| no-state | `no-state/definitions.json` | 3 |
| no-state | `no-state/references.json` | 3 |
| no-state | `no-state/mentions.json` | 4 |
| partition | `partition/furniture.json` | 3 |
| partition | `partition/boilerplate.json` | 3 |
| partition | `partition/libor-transition.json` | 3 |
| modality | `modality/modal.json` | 3 |
| modality | `modality/counterparty.json` | 3 |
| modality | `modality/immaterial.json` | 2 |
| proximity | `proximity/near-traps.json` | 3 |
| proximity | `proximity/glue-spans.json` | 2 |
| proximity | `proximity/year-forms.json` | 3 |
| proximity | `proximity/contextual.json` | 4 |
| (class-intersection) | `cross-class.json` | 4 |

Form discipline held throughout: subjects are `subjects`-array slots, verbs paradigm slots where a lexeme fits, and every fixed span carries a closed-set reason — `SPECIMEN_LITERAL` for the trap collocations (the exact wording is the priced object; substitution would destroy the trap), `CAPTION` for furniture captions. Era variation is by record era range, never folders (LIBOR-transition and crypto-mention records are `offsetting_asu`-only, the eras in which those discourses exist).

## Dual-surface rule applied to every item below

Phrase-series surface = template records (this lane for FP mass; the named sibling lane where the membership cascade files the form elsewhere). Bag-of-words surface = the anchor/fence-role arrays, which are sibling step-4 lanes' scope, not this lane's: every FP population below also exists detection-side as fence vocabulary, and no item's disposition here builds or blocks that surface. Items marked "phrase-series only" are populations the sources detect by construction, not by word bags.

## Per-item dispositions

Disposition key: **carried literally** (a record in this lane's files) · **carried consolidated** (folded into the named surviving record) · **carried elsewhere** (the membership cascade files it outside `falsepos/`; the owning lane is named — not a drop) · **dropped** (explicit reason).

### Tagger guard inventory — per-class FP shapes (S4 / S9)

| Source shape | Disposition |
|---|---|
| IR loan-embedded cap/floor, cap/floor + percent/feature nouns (`DEBT_FT_REGEX`, `CAP_FLOOR_REGEX`) | carried literally — `cap:loan_cap_rate`, `floor:loan_floor_rate` |
| IR LIBOR-transition battery (`EXCLUDE_REGEX_LIBOR_TRANSITION`, M29, gap G6) | carried literally — `libor-transition.json` (3) |
| IR syndication bank lists (`BANK_ENTITIES` density) | carried literally — `contextual:syndication_bank_list` (gap G10 entity member) |
| IR debt-expiry phrasing (`DEBT_EXP_REGEX`, cleaner target 9) | carried consolidated — survivor `contextual:debt_maturity_year` |
| IR weak-adjective tiers, debt lookbehinds (`IR_DEBT_LOOKBEHIND_TERM`) | dropped as records — matching restrictions, not generatable prose forms; their FP surface is the debt-context prose carried at `contextual:*` and the cap/floor records. Phrase-series only |
| IR/FX/CP/CR/EQ/crypto/misc/trading do-not-mitigate sets (`*_DO_NOT_MITIGATE_REGEX`) | carried elsewhere — non-use is the firm's own statement: each class's `denials/` family (class lanes), per the plan tree. Not FP |
| FX crypto/digital/virtual/single "currency" senses | carried consolidated — survivor `mentions:crypto_payment_mention` (mention mass, R-B14) |
| FX forward rate agreement cross-form | carried elsewhere — an IR instrument record (`entities/instruments/ir.json`, step-3 stock), not an FP form |
| FX net-investment-hedge policy phrasing | carried elsewhere — `shared/policy.json` (shared lane) |
| CP product-catalogue battery (`_NON_FINANCIAL_INSTRUMENT_TERMS`, gap G8) | carried literally — `catalogue.json` (4, incl. the freight-forwarder service sense) |
| CP physical-commercial / NPNS batteries (`PHYSICAL_COMMERCIAL_TERMS`, `COMMERCIAL_KEYWORDS`, `NPNS_KEYWORDS`) | carried elsewhere — `cp/npns.json` (R-B9 family, CP lane) and `contexts/contractual.json` (gap G2, contexts lane); the cascade files commercial-contract prose as world/NPNS, not first-kill FP |
| CP raw commodity names without attachment | dropped as records — a bare name is bag-of-words fence vocabulary (arrays surface, sibling lane); no skeleton exists to author. Bag-of-words only |
| CR credit agreement/facility/risk talk | carried elsewhere — `cr/context.json` (class risk context, CR lane; gaps cross-check) |
| CR creditdq cited-context shapes (FEATURES `creditdq.context`, M15) | carried literally — `counterparty.json` (3); the benign corroborator family itself is `shared/` (plan ruling: the pair is split by office) |
| CR "credit swap" + rate lookahead; CR strict/loose tiering | dropped as records — lookahead/tier configuration, not prose forms |
| EQ equity-compensation battery (gap G4) | carried elsewhere — `contexts/compensation.json` (contexts lane) |
| EQ naked ambiguous-base lists ("options and warrants") | carried consolidated — survivor `glue-spans:ambiguous_distribution_list` (the plan's ambiguous-distribution specimen form) |
| EQ index-by-underlying lookbehinds (`EQ_INDICES`, M34) | carried elsewhere — classing data on `entities/underlyings/` records (step-3 stock), not prose |
| EQ plain warrant/convertible mentions | carried elsewhere — `eq/issuer.json` + `eq/positions.json` liability-context forms (EQ lane) |
| EQ stock/share/dividend swap-forward restrictions | carried literally in part — `swap.json` (asset, debt-for-equity, real-estate senses) |
| GEN designation boilerplate strips (`GEN_HEDGES`) | carried literally — `boilerplate:designation_boilerplate_quoted`; the designation language proper is `shared/designation.json` (shared lane) |
| GEN verb-idiom forwards (`FWD_LOOKAHEAD`, `VERB_LOOKAHEAD`) | carried literally — `forward.json` (3) |
| GEN asset/land/property/real-estate swaps | carried literally — `swap.json` + `misc:property_tax` |
| GEN swap dealers/participants/markets prose | carried elsewhere — `contexts/business.json` (contexts lane) |
| GEN bare "notional" (`NOTIONAL_REGEX`) | carried literally — `mentions:notional_earnings_mention` |
| GEN unsafe singulars in table text | dropped as records — a table-engine number-agreement rule, not a prose form; the tables lane's engine discipline carries it |
| CRYPTO ecosystem mentions (blockchain, wallets, platforms) | carried literally — `mentions:blockchain_ecosystem_mention` |
| MISC suffix bans/restrictions (inflation/CPI, weather, property, longevity, catastrophe, economic; `VOLATILITY`) | carried literally — `misc.json` (7, incl. `energy_price_volatility`) |
| TRADING "market cap" / "trading cap" | carried literally — `cap:market_capitalization` |

### Exclusion batteries (`defs/exclusion_regex.py`)

| Battery | Disposition |
|---|---|
| Filing furniture (`EXCLUDE_REGEX_FILING`) | carried literally — `furniture.json` (3) |
| Forward-looking statements | carried elsewhere — `contexts/safe-harbor.json` (contexts lane) |
| Litigation incl. shareholder derivative actions | carried elsewhere — `contexts/proceedings.json` (contexts lane) |
| Competitor mentions | carried elsewhere — `contexts/competitors.json` (gap G3, contexts lane) |
| Non-financial "derivative" senses (28 keywords) | carried literally — `derivative.json` (3) |
| Plan assets (`EXCLUDE_PLAN_ASSETS_REGEX`) | carried literally — `cross-class.json` (plan-asset holdings, R-D8); the benefits-genre side is `contexts/benefits.json` |
| Bankruptcy battery | carried elsewhere — `contexts/bankruptcy.json` (gap G1, contexts lane) |
| Non-derivative instrument mass (~110 nouns, `NON_DERIVATIVE_REGEX`) | carried consolidated in part — survivors `cap:capex_cap_limit`, `lock:lockbox_arrangement`, `option:lease_renewal_option`, `calls-puts:earnings_conference_call`; the remainder dropped as records — a noun inventory whose detection surface is the bag-of-words fence arrays (sibling lane); no further skeletons are priced by the sources. Bag-of-words primary |
| Non-derivative treatment statements (`NON_DERIVATIVE_TREATMENT_REGEX`) | carried elsewhere — `shared/classification.json` (plan: classification statements are accounting facts the R-B7 gate reads, not FP mass) |
| AOCI noise (`AOCI_NOISE_REGEX`) | carried literally — `boilerplate:aoci_reclassification_talk` (R-D2) |
| Trading-entity names (`TRADING_ENTITIES`) | dropped as records — names are entity surface (step-3 `entities/institutions.json` stock); a name list is not a prose form and the generator never authors bare name lists as specimens |

### Shared core + cleaners (the FP specification of record, Intent 12)

| Apparatus | Disposition |
|---|---|
| `verb_core` potential/speculative apparatus (`POTENTIAL_INDICATORS`, `SPECULATIVE_PHRASES`, hypo battery) | carried literally — `modal.json` (3) + `generic:modal_risk_programme`; defeated by R-D4 |
| `verb_core` `GAP_CHAIN` glue spans | carried literally — `glue-spans.json` (2) |
| Immateriality (`IMMATERIAL_REGEX`, gap G11) | carried literally — `immaterial.json` (2); concedes-and-dismisses, never a denial (R-D7 converse) |
| Counterparty policy set (`COUNTERPARTY_REGEX`, stage-2 CREDIT) | carried literally — `counterparty.json` (3) |
| Termination nouns read as events; settlement lookaheads; suffix lookbehinds | dropped as records — restriction machinery over other forms, not forms; the one priced prose surface (debt maturity) is carried at `contextual:debt_maturity_year` |
| Valuation-model mentions (Black-Scholes family) | dropped as FP records — an evidence-tier context form, homed with the class valuation families (`shared/valuation.json`, shared lane), not first-kill FP mass |
| MinimalTextCleaner targets 1–2 (enumerators, dashed ranges) | dropped — typographic artifacts, not prose a generator authors; document-form layer's concern, named here so the drop is explicit |
| Cleaner target 3 (exhibit references), old-cleaner targets 3–4 (references, further-information) | carried literally — `references.json` (3) |
| Cleaner target 4 (standard IDs) | dropped as records — citation fragments are era-register slot fills (`eras/` stock), not templates |
| Cleaner targets 5–6 (MD/DM dates) | carried consolidated — survivor family `year-forms.json` (year-masking, M26) |
| Cleaner targets 7–11 (title years, maturity years, debt-expiry, P&L quants, debt-principal quants; gap G10) | carried literally — `contextual.json` (4) |
| Cleaner targets 14–18 (bare warrants/convertibles, sophisticated targets) | carried elsewhere — EQ lane families (see EQ mentions above) |
| Old-cleaner structure/header cleanup | carried consolidated — survivor family `furniture.json` |
| Old-cleaner standards material | carried elsewhere — `standards/` (pronouncement-as-subject, standards lane); its definition recital carried literally at `definitions:definition_recital` |

### Matrix / register rows touching this scope

| Row | Disposition |
|---|---|
| M24 false-friend senses, per base | carried literally — the ten per-base `wrong-sense/` files + `catalogue.json` + `misc.json` |
| M4 (`refer.py`: definitions + references) | carried literally — `definitions.json`, `references.json` |
| M26 / M29 year-masking + date families | carried literally — `year-forms.json` |
| M29 LIBOR-transition family | carried literally — `libor-transition.json` |
| M15 / FEATURES `creditdq.context` | carried literally — `counterparty.json` |
| FEATURES `boil.*` forms | carried literally — `boilerplate.json`, by section home on each record's provenance |
| M16 overlay assets; M34 margin loans | carried literally — `cross-class:overlay_manager_third_party`, `cross-class:margin_loan_context` |
| R-D8 cross-class presence specimens | carried literally — `cross-class.json` (4) |
| Intent 21 glue configurations | carried elsewhere — the glue-true/glue-elsewhere/glue-absent configurations are `gen/glue.json` (gen lane); only the ambiguous-distribution failure form files here (`glue-spans:ambiguous_distribution_list`) |
| Old2 `noise_definitions.py` stock (S1) | dropped as a population — superseded as FP specification by the tagger-side cleaner/guard record (Intent 12); its genre mass dispositions run through the matrix to `contexts/` and class `denials/`, not through this lane. Reason named per the census's split disposition for S1 |
| Compiler NEAR-trap specimen ("to lock in interest rates") | carried literally — `near-traps:lock_in_purpose_infinitive`, pinned apart from the IR rate-lock position family and the pipeline FP family per the trap lane's brief |

## Membership-cascade check

Every record above passed test (2) of the plan's cascade — grounds nothing and exists to be refused — with `grounds: fp-only` declared and the first-kill folder naming the earliest chain point of refusal. Forms the cascade instead files at (1) grounding or (3) world are dispositioned "carried elsewhere" above with their owning lane named; none was authored here. Debt-only prose went to IR context (not here), definitions to `no-state/` (here, per the cascade's FP leg for definitions), genres to `contexts/` (not here).
