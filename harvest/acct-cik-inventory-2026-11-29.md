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
