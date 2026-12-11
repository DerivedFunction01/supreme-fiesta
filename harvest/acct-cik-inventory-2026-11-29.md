# acct-cik module-list inventory — first edition, 2026-11-29 (lane 02)

Standing artefact (SPEC §7 convergence look): refreshed when acct-cik's
lists change, each refresh dated; lanes cite the inventory date they
reconciled against. Source tree: `~/workspace/acct-cik-scout2/main/
database_filter/` (the loose source's own checkout). Nothing here
promotes: acct-cik material enters the programme loose, and promotion
stays per (term × class × era) on stored counts and specimens.

## Lanes' named relevant sets (carried as lanes report them)

- **Lane 02 (harvest & store), named 2026-11-29**: ir_regex, fx_regex,
  cp_regex, cr_regex, eq_regex, crypto_regex, gen_regex,
  derivatives_core, derivative_lib, regex_lib, prefiltered_lib,
  shared_context, verb_core, verb_regex, exclusion_regex, hypo, regul,
  trading_regex, misc_regex, acct_std, contract, table_definitions,
  refer. The hourly mechanical comparison (`harvest/acct_cik_diff.py`,
  scripted, zero agent turns) runs against this set; its dated outputs
  land in `harvest/acct-cik-diffs/` and new gaps append to
  `harvest/acct-cik-growth-queue.csv` (lane 13's growth queues).

## Lane 02 scoping (first pass)

Lane 02's relevant set — the modules its harvest/store work reconciles
against: the per-class regex libraries (`ir_regex`, `fx_regex`,
`cp_regex`, `cr_regex`, `eq_regex`, `crypto_regex`, `gen_regex`), the
cores (`derivatives_core`, `derivative_lib`, `regex_lib`), the taxonomy
(`prefiltered_lib` — EvidenceReason/NoiseReason), subjects and shared
context (`shared_context`), verbs (`verb_core`, `verb_regex`), and the
context families (`exclusion_regex`, `hypo`, `regul`, `trading_regex`,
`misc_regex`, `acct_std`, `contract`, `table_definitions`, `refer`).

## Module inventory (mechanical, top-level list assignments)

| Module | Lines | Top-level lists | Entries | Note |
|---|---|---|---|---|
| acct_std.py | 472 | 18 | 262 | accounting-standard context |
| contract.py | 145 | 3 | 76 | contract forms |
| cp_regex.py | 1054 | 5 | 98 | CP class library |
| cr_regex.py | 176 | 0 | — | composes at function level |
| crypto_regex.py | 137 | 1 | 8 | crypto class library |
| derivative_lib.py | 181 | 0 | — | function-level |
| derivatives_core.py | 780 | 3 | 45 | core alternations |
| eq_regex.py | 406 | 3 | 53 | EQ class library |
| exclusion_regex.py | 432 | 7 | 98 | exclusion/false-friend forms |
| fx_regex.py | 372 | 0 | — | function-level composition |
| gen_regex.py | 346 | 3 | 42 | general class |
| hypo.py | 82 | 3 | 36 | hypothetical forms |
| ir_regex.py | 524 | 4 | 34 | IR class library (+ bank-name noise lists) |
| misc_regex.py | 219 | 3 | 15 | |
| prefiltered_lib.py | 1392 | 5 | 32 | EvidenceReason/NoiseReason taxonomy + example prose |
| refer.py | 265 | 1 | 18 | exhibit/reference nouns |
| regex_lib.py | 138 | 0 | — | builders only |
| regul.py | 171 | 2 | 62 | regulatory context |
| shared_context.py | 666 | 21 | 255 | SUBJECTS, determiners, comparison phrases |
| table_definitions.py | 145 | 0 | — | function-level |
| trading_regex.py | 141 | 1 | 7 | trading-purpose forms |
| verb_core.py | 303 | 7 | 103 | verb classes |
| verb_regex.py | 725 | 0 | — | function-level composition |

Counts are top-level list literals only; modules marked function-level
build their vocabularies inside functions, so their true list sizes are
larger — the hourly mechanical comparison runs against this same
extraction, so drift reads consistently.

### Extraction-completeness additions (G-NU-1, 2026-11-29)

The verb/negation and prefilter modules, carried in full:

| Module | Lines | Lists | Entries | Note |
|---|---|---|---|---|
| defs/verb_core.py | 303 | 7 | 103 | **negation apparatus**: NEGATIVE_CONTRACTIONS (17), NEGATIVE_AUXILIARY (18), _DENIAL_MODIFIERS (46), SPECULATIVE_PHRASES (6), POTENTIAL_SUFFIX_ADVERBS (4), ROUTINE_SUFFIX_ADVERBS (9), ACTIVE_INDICATORS (3); build_negation_prefix_pattern() composes them |
| defs/verb_regex.py | 725 | 71 list literals at any depth | 347 | function-level composition; the top-level-only count of 0 in the first table is the extraction bound, superseded by this row |
| prefilter_tagging.py (database_filter root) | 738 | 4 | 23 | COUNTERPARTY_POLICY_TERMS (14), _HEDGING_CORE (2), _AUTH (3), _NOT_AUTH (4) |
| prefilter_evidence.py (database_filter root) | 966 | 9 | 56 | NOTIONAL_TERMS, FAIR_VALUE_TERMS, ACTIVE_PREPOSITIONS, ACTIVE_ADJECTIVES, FINANCIAL_OUTCOME_VERBS, BALANCE_SHEET_LOCATIONS, REM_TERM_PHRASES, STRICT_FV_HIERARCHY_TERMS, TRADING_VALUE_TERMS |

**Live-question settlement (lane 11's first look)**: the absence
vocabulary is NOT absent from acct-cik — verb_core carries a
substantial negation apparatus (81 entries across the three negation
lists plus the negation-prefix builder) and prefilter_tagging carries
an explicit not-authorised set. Lane 11's "absence vocabulary absent"
finding is a finding about the battery extracts, which never pulled
these modules; against acct-cik itself the vocabulary exists and
enters the programme loose like everything else. All four modules are
in the hourly diff's extraction set from this edition.

## Reconciliation, per tracked list (both directions)

### Currency-specific list (SPEC §7; programme leaves fx.cur_*, added 2026-11-29)
- acct-cik fx_regex names 2 of the 12 specifics: euro, yen.
- Programme carries all 12 (euro, Japanese yen, pound sterling, Canadian
  dollar, Australian dollar, Swiss franc, Mexican peso, Chinese yuan,
  renminbi, Brazilian real, Korean won, Indian rupee).
- Gap direction: programme ⊃ acct-cik on this list — 10 specifics are
  programme-only as listed forms; no acct-cik currency form is missing
  from the programme list.

### Commodity-specific list (programme leaves cp.com_*, added 2026-11-29)
- acct-cik cp_regex carries commodity-specific vocabulary inside its
  patterns: natural gas (10 mentions), corn (6), copper (3), aluminum,
  cattle, coal, coffee, crude (oil), electric(ity), gold, propane,
  silver, soy(bean), wheat.
- Not found in cp_regex: gasoline, heating oil.
- Programme carries all 16 as standalone leaves. Gap direction:
  gasoline and heating oil are programme-only; the rest stand in both,
  acct-cik's as pattern components, the programme's as counted leaves.

### Self-reference list (register/SELF-REFERENCE.md, 8 forms)
- acct-cik's only subject alternation is shared_context SUBJECTS.
  Exposed: we/us, the Company, the registrant, the partnership, the
  Trust, the Corporation. Partial: our (determiner only).
- Named gaps in acct-cik: **the Bank**, **the Fund** — no subject form;
  banks appear as counterparty/noise lists, funds as exclusion context.
  Both forms are priced in the register from specimens and occur in the
  held panel-population bodies (the Bank 97/487 bodies, the Fund 29/487).

### EQ seed set (programme's 20 eq leaves vs acct-cik eq_regex)
- Programme carries contract-form seeds: equity swap/forward, total
  return swap, warrant liability forms, NEAR forms, plus valuation
  guards (stock options, Black-Scholes, Monte Carlo).
- acct-cik eq_regex seeds the programme does NOT carry: conversion
  option liability, bifurcated conversion (option/derivative), call/put
  warrants as instruments, call spreads, capped calls, accelerated
  share repurchases, margin loans, market-index forms.
- Gap direction: acct-cik ⊃ programme on EQ seeds — the named set above
  is the growth queue for EQ vocabulary before EQ draws size against
  the set; entry stays loose, priced per (term × class × era).

## Prose-capture inventory

- Store: `web_data.db`, SQLite (database.py; expected local to the
  acct-cik working dir or on Drive — **absent from this checkout**; its
  size is therefore not measurable here and stands as the named gap).
- Shape: per-filing, keyed by **url** (TEXT PRIMARY KEY). Tables:
  `webpage_result(url, matches)` — the matched sentence spans per
  filing; `report_data(url, cik, year)` — the filing keying;
  `category(url, categories)` and `attributes(url, attributes)` —
  classifier outputs per filing; `discarded_sentences(id, url,
  sentence, discard_reason)` — the rejected spans with reasons.
- Intake form for lane 03's tagging corpus: join webpage_result to
  report_data on url for (cik, year)-keyed spans; discarded_sentences
  is the negative-side corpus with its reason labels.

## Coverage-gap account (addendum, 2026-11-29, lane 02)

Owner's gap question: acct-cik covers statement/section families no
lane holds as independent work — usable with EFTS from the recall
side. Method: every acct-cik module/family in this inventory checked
against the lanes' recorded scopings (lanes/*.md convergence and
scope sections, this date); a family is a gap when no lane claims it
as primary or working set. Fixture coverage is a signature census
over the pre-2001 store's 487 held bodies (bodies carrying the
family's signature forms; signature per family named in its row).
Each gap enters `harvest/acct-cik-growth-queue.csv` as an item for
the owning-or-new lane; lane 13 prices the precision side from this
account. Nothing here promotes — EFTS forms enter loose.

| # | Gap family (acct-cik source) | Surface it covers | Fixture coverage (of 487 bodies) | Recall-side EFTS form (loose) | Scoping touches (no primary) |
|---|---|---|---|---|---|
| G1 | Trading-purpose / trading statement — `defs/trading_regex.py` (TRADING_CORE_TERMS + TRADING_BASES builders; strict/soft/loose forms; acct-cik's fallback classification category, mostly figured out there) | Derivatives held for trading; trading-purpose clauses; trading-statement presentation | trading-purpose forms in 185 bodies (38.0%) | `trading` leaf family — phrase/NEAR forms over trading-purpose terms × derivative bases; its own family, never folded into a class | boundary-watch lane 06; watch lane 09 (purpose family); lane 11 reads its battery extract for nonuse keys, excluded as work; out of scope lanes 05, 10 |
| G2 | Statement-location apparatus (PnL/AOCI) — `prefilter_evidence.py` BALANCE_SHEET_LOCATIONS × FINANCIAL_OUTCOME_VERBS (BS_LOC_REGEX composition), FAIR_VALUE_TERMS, TRADING_VALUE_TERMS | Where a derivative outcome lands: earnings/PnL vs comprehensive income/AOCI vs balance sheet — the statement location of record | outcome-verb × location composition in 325 bodies (66.7%); AOCI phrase in 188 bodies (38.6%) | statement-location leaf family — NEAR forms (outcome verb NEAR location noun) + AOCI phrase leaves | AOCI *forms* are worked from gen_regex vocabulary (04 corroboration-only; 10 reclassification leaves + mechanical signature jointly with 08/09; 13 era doctrine; 14 era-bound note); the location-composition apparatus itself is no lane's detector set |
| G3 | Adoption-impact clauses — `defs/acct_std.py` second half (ADOPTION_VERBS_*, IMPACT_PHRASES, IMPACT_RESULT_PHRASES, EFFECT_*, ASSESSMENT_*, ADOPTION_PERMISSION_PHRASES) | Standards-adoption clauses: adoption statements, no-material-effect and impact assessments (transition-era) | FAS-133 adoption forms in 321 bodies (65.9%) | adoption-impact leaf family — phrase forms | PARTIAL gap: acct_std is lane 09's primary scoped to issuer terms + standard-id forms, lane 10's watch for ASC 815/SFAS 133 context; lane 09's transition seeds come from exclusion_regex — the impact apparatus is unheld |
| G4 | Contract-form family — `defs/contract.py` (CONTRACTUAL_KEYWORDS_*; built as exclusion regexes) | Contract/documentation clauses (ISDA, master/netting agreements, swap agreements as documents) | ISDA/master/swap-agreement signatures in 229 bodies (47.0%) | contract-form leaf family — phrase forms; downstream it is documentation-context evidence | watch lane 09 (definitions/headers); in lane 06's convergence scope; context lane 03; out lanes 05, 10 |
| G5 | Hypothetical/illustration family — `defs/hypo.py` (HYPOTHETICAL_*) | Hypothetical sensitivity/illustration clauses ("a hypothetical adverse change…") | 108 bodies (22.2%) | hypothetical leaf family — phrase forms; primarily a context/elimination asset downstream | in lane 06's convergence scope; context/stoppers lane 03; out lane 10 |
| G6 | Misc family — `defs/misc_regex.py` (volatility/variance with rate/price/currency restrictions, PROPERTY, MISC_* terms) | Volatility/variance and property miscellany around risk prose | volatility forms in 390 bodies (80.1%) | misc leaf family — term/phrase forms | excluded lane 11 (no NU form keys on it); out lanes 09, 10; context lane 03 |
| G7 | Reference/incorporation family — `defs/refer.py` (EXHIBIT_NOUNS, reference/definition regexes) | Exhibit references and incorporation-by-reference clauses — where a filing points outside its body (the EX-13 sole-carrier finding's mechanism) | incorporation/reference forms in 487 bodies (incorporation alone 486, per the EX-13 overlap census) | reference leaf family — phrase forms; recall use is document-set routing, not usage evidence | watch lane 09; context lane 03 |

Claimed, not gaps (account completeness): the per-class libraries
(lanes 04/05/06/14/15 primaries); gen_regex, acct_std's standard-id
half, exclusion_regex, regul (lane 09 primary); the verb/negation
apparatus and prefilter_tagging (lane 11 primary; lane 03 non-use
basis); prefiltered_lib taxonomy (lanes 09/03); shared_context
(lanes 03/06/15); derivatives_core / derivative_lib / regex_lib
(lane 03 and the class lanes); table_definitions — lane 08's table
side (the claim rests on lanes 09/10's scopings naming it; lane 03
watch-only); crypto_regex (lane 06 separation boundary; the
programme's own class). acct-cik's root pipeline modules
(database.py, webpage.py, table_processor.py, classify_users.py and
kin) are machinery, not vocabulary families — outside this account;
web_data.db's shape stands in the prose-capture inventory above.

## Seeding source of record (owner ruling, 2026-11-29)

**acct-cik's generator is the seeding source of record.** Campbell's
keyword list is not a seed source. Lanes draw seeds from the
generator's output, never from a hand list.

- **The generator**: `DerivativeGenerator` in
  `defs/derivatives_core.py`, driven by per-class `DERIVATIVES`
  configs in the class modules (ir/fx/cp/cr/eq/crypto/gen/trading/
  misc). It composes the variant space from the `Groups` pools —
  CORE_UNAMBIGUOUS_BASES, AMBIGUOUS_BASES, TRADING_BASES ×
  UNAMBIGUOUS_SUFFIXES, AMBIGUOUS_SUFFIXES, MISC_SUFFIXES — crossed
  with each config's prefixes, at strict/soft/loose settings, with
  `MultiBaseGenerator` producing the double/triple-base forms.
- **Output form**: generated regex pattern strings per class ×
  strictness. Programme-side, the materialised output of record is
  the battery extracts (`battery/<class>.json`, built by
  `battery/extract_battery.py`); the generated lists are the seed
  population for lane 03's derivation and for new leaf families —
  the instruments family intake at lane 02 draws from this output.
- **Watch scope**: the hourly mechanical diff
  (`harvest/acct_cik_diff.py`) now carries a generator-pool watch
  alongside the list diffs: the Groups pools are extracted per run,
  pool terms the programme has not drawn (absent from the leaf
  vocabulary and the battery extracts) append to the growth queue as
  `generator-pools` items — the untested seed population, named.
  First pass (2026-11-29): 8 undrawn pool terms (core option;
  special futures / special other / special swap; special spread;
  trading collar; trading option; the activities suffix).

## Stripper apparatus (addendum, 2026-11-29, owner direction) — the false-positive guards

Named as a distinct apparatus so lanes 09/03 draw the guard sets from
here rather than re-deriving them. Three components:

1. **`defs/exclusion_regex.py` — the exclusion set proper** (432 lines).
   Entity-name exclusion (`build_entity_exclusion_regex`, over
   `defs/shared_context.py`'s `TRADING_ENTITIES` — names/acronyms
   containing Futures/Swaps/Options/Derivatives/Exchange trigger words),
   forward-looking boilerplate, filing boilerplate, legal/litigation,
   competitor, non-financial, plan-assets, bankruptcy,
   `build_non_derivative_instrument_regex`,
   `build_non_derivative_treatment_regex`, `AOCI_NOISE_REGEX`;
   `aggregate_discards()` composes them.
2. **The prefilter guard sets** (`defs/prefiltered_lib.py`, consumed by
   `prefilter_tagging.py` + `prefilter_evidence.py`): the tag-and-kill
   apparatus — `NoiseReason`/`EvidenceReason` taggers, the evidence sets
   (STRONG / FLOW / TIME_KILLED / POLICY_KILLED / FLUFF /
   IMMATERIAL_KILLED), the killer sets (FLOW_KILLERS ⊆ TIME_KILLERS ⊆
   POLICY_KILLERS), deadweight marking (`mark_as_deadweight`,
   `parse_noise_tags`). `prefilter_tagging.py` also consumes component 1
   (AOCI_NOISE, PLAN_ASSETS, NON_DERIVATIVE_TREATMENT) and the class
   guards below.
3. **The regex guards proper** (`defs/regex_lib.py`'s `add_restrictions`
   + the per-class guard sets): `add_restrictions` wraps a base with
   negative lookaheads/lookbehinds at assembly. Per-base coverage —
   every class module carries a DO_NOT_MITIGATE guard (ir, fx, cp, cr,
   eq, crypto, trading), plus class-specific exclusions: ir's
   LIBOR-transition exclusion, cp's non-derivative-commercial and
   product-catalogue exclusions, eq's equity-comp exclusion
   (`EXCLUDE_REGEX_EQUITY_COMP`), acct_std's accounting-standard
   exclusion.

**Keying (the guard account's per-base rows cite this)**: the stripper
does NOT key off the generator's `Groups.AMBIGUOUS_BASES` as a list —
no reference to it exists in exclusion_regex, prefiltered_lib,
prefilter_tagging or prefilter_evidence. The keying is per named base
and per named list: entity exclusions key off `TRADING_ENTITIES`;
`add_restrictions` guards attach to specific BASE values at generator
assembly (the strict suffix restrictions and the swap guard in
`derivatives_core.py`), and the generator's strict path is where the
ambiguous bases receive those restrictions (strict assembly admits
AMBIGUOUS_BASES under the restricted suffixes). The stripper modules
themselves hold hand lists.

**Provenance state (owner, 2026-11-29)**: every guard in this apparatus
enters the guard account as **(a) inherited-unprovenanced** — acct-cik's
tagging was exercised against filings but its provenance was never
recorded nor reproduced, so the guards are hand lists with no test
record and nothing inherited rides as if tested. Guards move off (a)
only when lanes 09/03 price them (cascade-priced, pass named). The
battery-side mirror is `harvest/leaf-provenance.json`: per leaf, the
states attained — (a) inherited-unprovenanced, (b) EFTS-translated
(counts/hits recorded, job named), (c) cascade-priced (P/R on gold,
pass named), (d) ML-derived (pass named) — rebuilt by
`scratch/build_provenance.py` after every counts merge.

## Function-level decomposition (2026-11-30, lane 02)

The five modules the mechanical table carries as function-level, decomposed
to named families at the grain of the list-bearing modules, so the
checklist's population (SPEC §7) names every family these modules hold.
Read from the source tree named in the header; section names are the
modules' own.

### cr_regex — CR class library (build_cr_regex / build_cr_context_terms)

- **CR core prefix compositions**: (credit | basket | first-to-default) ×
  (default | linked | based | protection) prefixes over the
  derivatives_core bases (core unambiguous bases less forward/collar;
  swap/collar ambiguous; double-base multi) — strict and soft identical by
  construction, plus the loose variant.
- **CR specific instrument phrases**: credit-linked debt (credit-linked ×
  shared_context debt terms); credit (default) swap(s)/derivative(s) with
  the rate-suffix exclusion.
- **CR context — explicit instruments**: credit default, credit-linked
  debt, basket default, first-to-default, credit derivatives.
- **CR context — indices**: CDX, iTraxx, Markit CDX.
- **CR context — CDS mechanics**: reference entity/obligation; protection
  buyer/seller/sold/bought.
- **CR context — broad terms**: credit protection/linked/slope/curve/
  tranche, total return, credit index/indices, credit events, recovery
  rates.
- **CR risk glue**: the index family inside the risk-management phrase.
- **CR do-not-mitigate subjects**: credit, counterparty, default (× the
  verb_core strict do-not-mitigate set).

### fx_regex — FX class library (four builders)

- **FX dynamic descriptive patterns** (build_fx_dynamic_pattern):
  forward/foreign/currency stacks × exchange/currency(-rate) heads,
  cross/multi-currency compounds (incl. cross-currency interest rate),
  FX, forex, guarded forward rates.
- **CURRENCY_TERM restriction**: "currency" with the single/crypto/
  digital/virtual lookbehind exclusions — a guard family, carried as one.
- **FX specific phrases**: the net-investment-hedge forms (hedges of net
  investments with its lookarounds; net investment hedges).
- **Forward-types family**: the non-deliverable/forward-type prefixes ×
  forward/option/swap bases.
- **Currency-name family** (build_currency_patterns): per-currency basic
  terms, name phrases (U.S. Dollar / Euro / Japanese Yen forms), adjective
  forms, and ISO code-pair forms (USD/EUR class, both orders) — generated
  from the currency objects; the module's own static lists name only euro
  and yen of the specifics (standing inventory note), the generated family
  is the checklist unit. Plus the currency-name prefix generator (name ×
  standalone option base).
- **FX context sets** (build_fx_context_terms_advanced): core, accounting,
  transaction, risk, and debt term sets, strict/soft partitioned.
- **FX risk glue**: the FX glue set inside the risk-management phrase.
- **FX do-not-mitigate subjects**: foreign/cross/multi-currency,
  CURRENCY_TERM, exchange rates, (foreign|forward|currency|cross-currency)
  exchange, fx, forex.

### derivative_lib — composition layer

No class vocabulary of its own; its families are compositions and the
glue sets it alone holds:

- **Cross-class unions**: STRICT / SOFT / SOFT_CATEGORY / ALL regexes —
  compositions of the class libraries' corresponding tiers; the checklist
  carries the classes' families, not these unions, as test units.
- **CATEGORY_MAP routing**: eight classes × (strict, soft, strict-context,
  context, loose, risk) slots; trading carries strict/soft only.
- **GLUE_MAP vocabularies** (the module's own terms): ir — rate compounds
  and interest exchange; fx — forward/foreign compounds, CURRENCY_TERM,
  fx, forex, exchange/forward rates; cp — the commodity regex by
  reference; eq — equity/equities, stocks, shares; crypto — crypto
  (currency), digital assets; cr — credits, defaults; misc — inflation,
  volatility; trading — trading, speculative.
- **Hedging-context gatekeeper** (find_hedging_context): the tier
  composition itself (strict ∨ general strict-context; soft ∧
  hedging-context; sentence-level double-base / precise-loose-general ∧
  context) — apparatus over derivatives_core families.
- **Denial target** (create_target): strict ∪ precise-loose-general ∪
  absence nouns (all suffixes less liability/asset) — the non-use/absence
  apparatus family.

### regex_lib — builders only

No term vocabulary; the families are mechanisms, carried as mechanisms:

- **Alternation builder**: longest-first (max-munch) alternation assembly.
- **Restriction builder** (add_restrictions): lookahead/lookbehind guard
  attachment — the mechanism every class's exclusion guards ride.
- **build_regex**: word-boundary compilation wrapper.
- **Compound builder**: prefix × core × suffix composition with separator
  control.
- **Flattening helpers**: to_list / to_build_alternation / plural.
- **SENTENCE_SPLIT_PATTERN**: the one pattern with lexical content — the
  sentence-segmentation family and its abbreviation-protection sets
  (initials; 2-, 3-, 4-letter acronyms; title/corporation abbreviations).

### table_definitions — table apparatus, no vocabulary

Zero term families. Two apparatus components: **GenericTable** (the SEC
`<TABLE>`/`<CAPTION>`/`<S>`/`<C>` layout builder) and **HTMLTableConverter**
(grid-to-generic conversion; header-row detection). The checklist carries
this module as table apparatus — its ground is the table-era work, not an
EFTS vocabulary test.
