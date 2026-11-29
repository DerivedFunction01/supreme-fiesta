# Battery — acct-cik derivative libraries, extracted

Source: `~/workspace/acct-cik-scout2/main/database_filter/defs/` (read-only scout clone of acct-cik).
Extractor: `extract_battery.py` in this directory — it *imports* the defs modules and reads their live objects; nothing is hand-copied. Re-running it regenerates every JSON here.

**Backing rule (programme-wide): every entry in every file carries `backing="loose"`.** Acct-cik's own tier is preserved in each entry's `acct_cik_tier` field and confers no backing in this programme (SPEC.md §1). Promotion out of loose is earned later, per era, from stored EFTS counts and adjudicated specimens — never inherited from acct-cik's filing. Entries are deduplicated within each source list (acct-cik's lists contain occasional duplicates; e.g. CP context soft is 400 raw, 393 unique).

## Files

| File | Contents |
|---|---|
| `ir.json`, `fx.json`, `cp.json`, `cr.json`, `eq.json`, `crypto.json`, `misc.json`, `trading.json` | Per-class battery: context-term triples, instrument patterns by tier, named supporting lists |
| `gen.json` | General (class-independent) battery from `gen_regex.py`: generic/table patterns, hedging context, risk-management terms, derivative-standard cites |
| `core.json` | `derivatives_core.py`: BASE / SPEC_BASE / SUFFIX enums with group memberships, the BASE×SUFFIX generation rule and its expanded cross-products, the shared risk-phrase generator (`shared_context.py`) structure and inputs, and shared-context lists (subjects, termination verbs/nouns, currencies, entities, exchanges) |
| `oracle-subset.md` | Placeholder for the Campbell et al. Appendix 1 list — **not** in acct-cik; sourced from the paper by another lane |
| `_counts.json` | Machine-readable counts (the extractor's summary output) |

## Per-class structure

Each class file has three sections:

- **`context_terms`** — the class's `build_<class>_context_terms()` triple as exported at module level: `strict` / `soft` / `risk`. The `risk` list has exactly **1 entry per class**: a single generated pattern string (~5.5k chars) from `shared_context.build_risk_managment_phrase` — see the generator record in `core.json`.
- **`instrument_patterns`** — `strict` / `soft` / `loose`, taken from the compiled patterns returned by `build_<class>_regex()`. Acct-cik instruments are *generated pattern families*, not literal phrase lists, so each tier records the full pattern source, its top-level alternation branches, and a one-level-expanded branch list. Each branch is a regex fragment (prefix × base × suffix, with lookbehind restrictions), not a plain phrase.
- **`named_lists`** — every other module-level list of term strings (benchmark rates, currencies, commodities, units, bank entities, …), under its original constant name.

## Counts per class / tier

Context terms (unique entries) and instrument expanded branches:

| Class | Context strict | Context soft | Context risk | Named-list entries | Instrument branches (strict / soft / loose, expanded) |
|---|---|---|---|---|---|
| ir | 19 | 73 | 1 generated pattern | 187 | 5 / 5 / 4 |
| fx | 17 | 339 | 1 generated pattern | 39 (+9 generated dynamic patterns) | 7 / 7 / 3 |
| cp | 11 | 393 | 1 generated pattern | 418 | 6 / 9 / 286 |
| cr | 10 | 6 | 1 generated pattern | 0 | 3 / 3 / 3 |
| eq | 9 | 46 | 1 generated pattern | 59 | 14 / 16 / 16 |
| crypto | 12 | 12 | 1 generated pattern | 8 | 2 / 2 / 2 |
| misc | 6 | 19 | 1 generated pattern | 30 | 4 / 4 / 5 |
| trading | 7 | 16 | 1 generated pattern | 7 | 6 / 6 / 1 |
| gen | — (no triple; 80 context/hedging entries across its four lists) | | | 47 | generic 3, table 8, strict-context pair 2 patterns |

Core (`core.json`): 25 BASE enum members, 7 SPEC_BASE compound members, 13 SUFFIX members; expanded cross-products: 273 BASE×SUFFIX and 91 SPEC_BASE×SUFFIX generated combos; pools used by the generator: 21 ALL_BASE_TYPES, 19 BASE_TYPES, 11 ALL_SUFFIXES. Shared-context lists: 22 lists, 327 entries (incl. 39 currencies as structured rows, 28 termination verbs, 29 termination nouns).

Risk-phrase generator (`core.json → risk_phrase_generator`): **not enumerated** — mitigation verbs (26) × glue-unit chains of 0–6 GENERIC_RISK_GLUE units (60 units, repetition allowed) × final risk term (15) gives a form-1 upper bound of ≈1.85×10¹³ phrases before the second pattern form. The generator's structure and all its input lists are recorded verbatim instead; per class, acct-cik materialises exactly one generated pattern string, which is in the class file.

Total entries carrying a `backing` field across all battery JSONs: **3,354, all `loose`**.

## What could not be extracted cleanly — named, not dropped

1. **Per-class `DERIVATIVES` configs are function-local.** Each `build_<class>_regex()` instantiates its strict/soft/loose `DERIVATIVES` configs (PREFIX, STANDALONE_BASES, STANDALONE_SUFFIXES, ADDITIONAL_BASES) as local variables; they are not importable objects. Consequence: per-class instruments are extracted as the *compiled pattern sources + branches* those configs generate, not as config-level term lists. The generation rule itself, its pools, and its defaults are fully recorded in `core.json`; the class-specific prefixes are recoverable from the recorded pattern sources but are not broken out as separate lists.
2. **SPEC_BASE members are compound alternations, not phrases.** `SPEC_BASE` values are `build_compound(...)` outputs (e.g. TRADING_OPTION is a nested compound of 15+ style adjectives × `options?`). Recorded verbatim as pattern strings in `core.json`; their BASE×SUFFIX cross-product (91) is a formal expansion, not acct-cik text.
3. **MULTI_BASE patterns (double/triple-base enumerations) are recorded as a rule, not enumerated.** They are pattern families over the base pool with gap/separator machinery (`MultiBaseGenerator`); the generator logic is described in `core.json` and the patterns appear inside the class instrument pattern sources where configs include them.
4. **`gen` has no strict/soft/loose instrument triple.** `gen_regex.py` exposes a generic pattern, a table pattern, and a strict-context pattern pair instead; recorded as found, not forced into the class shape.
5. **CP's loose instrument pattern is the commodity-name alternation** (`build_cp_regex()` returns `build_regex([_COMMODITY_NAMES, "freight"])` as its third element) — its 286 expanded branches are commodity names, which is why CP loose dwarfs the other classes' branch counts.
6. **Out of scope for this extraction (present in defs/, not instrument/context battery):** `exclusion_regex.py`, `acct_std.py`, `contract.py`, `hypo.py`, `regul.py`, `refer.py`, `verb_core.py`, `verb_regex.py`, `prefiltered_lib.py` (the EvidenceReason/NoiseReason taxonomy — a companion plan artifact, not battery), `table_definitions.py`, and `derivative_lib.py` (an aggregator that re-exports the class regexes; it contains no terms of its own). These are named here so their absence from the JSONs is a recorded scope line, not a silent drop.
7. **Module-level quirk preserved as found:** in `ir_regex.py` the unpacking `IR_REGEX, IR_SOFT_REGEX, IR_LOOSE_REGEX = build_ir_regex()` assigns the STRICT pattern to the name `IR_REGEX` (the builder returns STRICT, SOFT, LOOSE). The battery records tiers from the builder's return order, not from the constant names.
