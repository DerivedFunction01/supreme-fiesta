# generator2 data shapes

All generator data lives under this directory as data files, loaded
by the package's data modules; no data is carried as Python literals
in engine code.

## Paradigm data (`paradigms/`)

One file per verb family, YAML or JSON, each record carrying the
`VerbParadigm` fields from `derivative_user/apps/generator2/contracts.py`: `lexeme`,
`base`, `third_singular`, `past`, `past_participle`,
`present_participle`, and `attestation` — the corpus or register
source the inflections are attested in. A record missing a form or
its attestation fails to load.

## Era registers (`eras/`)

One file per era id in `contracts.Era` (`pre2001`, `fas133`,
`fas161`, `offsetting_asu`): era-scoped frame sets, vocabulary
(standards language as the era attests it), designation-language
availability, and disclosure-placement habits. Each register carries
a `version` string that the state record stamps onto every specimen
it generates.

## Slot inventories

Subject forms, instrument compositions, and statement-location
frames are data in the same form: named records the engines draw
from, each record traceable to its attestation or curation source.
The old2 catalog (the recovered defs pools, census of record in
`census/generator2-source-census.md`) is the seed inventory for
curation; it is not the specimen space.

## Recovered template stock (`frames.json` variants, step 6h)

Frame family records carry a `variants` list: the old2
generator's literal sentence templates, recovered by AST
extraction from `main/old/old2/` and carried per the disposition
discipline (consolidation preserving form is the default; the
per-item ledger is the step-6h lane report). Each variant names
its source (`old2 <module>:<pool>[<index>]`), its normalized
slots, and — where the template carries a `{verb}` slot — the
lexemes and paradigm slot the renderer crosses through the
paradigm engine. A variant whose template needs a slot the
renderer does not carry names it in `pending_slot`: carried in
the data, never drawn. The drawing surface is
`derivative_user/apps/generator2/stock.py`; the slot vocabulary is
`derivative_user.apps.generator2.inventory.STOCK_SLOTS`. Clause and phrase pools the
templates draw (result phrases, designation clauses, time
prefixes, industries, litigation examples, and the rest) stand
as named lists in `slots.json`, each list's members traceable
to the same extraction. Three families are new with the stock:
`legal_proceedings`, `ownership`, and `forward_looking`
(document-role families realized from the recovered legal,
ownership, and prose pools).

## Persona name population (step 6h)

Persona and company names are drawn through the edgar package
(EdgarTools): `derivative_user/apps/generator2/names.py` loads the SEC company
tickers universe via `edgar.get_company_tickers()`, which the
package serves first from its bundled `company_tickers.parquet`
— locally cached package data, so the draw is deterministic
under the caller's seed and makes no network request. Proved
against edgartools 6.5.0: population 10,443 companies (cik,
ticker, exchange, company), identical seeded draws with the
network unusable. The edgar package is a declared dependency
of this tree (`edgartools>=6.5.0` in pyproject, landed at
step 8); where it is not installed, `names.draw_company_name`
falls back to the synthetic name-parts composition in
`slots.json` (`company_names`), the named degradation in
`derivative_user/apps/generator2/names.py`. No names.xlsx or LFS content is a
dependency of any form.

## Noise corpora (`noise/`)

`exposure_noise.json` and `nonfinancial_noise.json`: the seeded
corpora the plausibility-control noise arms draw from (plan step
4). Each record carries an `id` and a `text`. Each corpus carries
at least twelve distinct passages — the loader in
`derivative_user/apps/generator2/arms.py` refuses a smaller or duplicated corpus, so
the corpus cannot shrink back to the old 5-text cache (defect N1).

## False-positive seeds (`falsepos.json`)

The tagger-cleaned false-positive family's seed data (plan step
4): per-family templates plus the shared vocabularies (years,
quants, P&L terms, debt-title adjectives and nouns, entity names)
the templates draw from, each family record naming the cleaner
target or detector it seeds from. Loaded by
`derivative_user/apps/generator2/falsepos.py`. Step 6e extended the file with the
boil form set (lane 09's priced set, one family per form), the
refer family, the creditdq context and trap forms, overlay
assets, the per-base false-friend senses, and the crypto
non-use forms; the added vocabularies are months, ASU numbers,
and crypto asset names.

## Non-user false-positive forms (`nonuser.json`)

The mined non-user families' seed data (step 6j): one record per
form a filer writes while holding no position in the named
class — NPNS elections, exchange definitions, classification
reasoning, loan-agreement senses, translation accounting,
mention mass. Each record carries its target class, its attested
eras (generation refuses any other era), the exact loose phrases
a naive query would hit (`naive_query_terms`), its mining
source, and its templates. The module's own vocabularies
(exchanges, commodities, currencies, indices, defeating
provisions) extend the false-positive file's shared vocab.
Loaded by `derivative_user/apps/generator2/nonuser.py`. The guard tranche in the
same file carries the tagger guard inventory's exclusion-
battery shapes (safe-harbor legends, filing furniture,
litigation, plan assets, modal shapes, treatment statements,
non-financial senses) with `target_class: "ALL"` — the shape
grounds nothing in any class — and its guard source cited per
record.

## Gen family data (`genuse.json`)

The gen specimen family's seed data (step 6e): the generic
instrument terms — whole instrument phrases only, under the
max-munch rule — and the per-form templates for the four gen
states (held, exited, inactive, dedesignated). Loaded by
`derivative_user/apps/generator2/genuse.py`.

## Inventory classes (`derivative_user/apps/generator2/inventory.py`)

Three inventories are classes, because per-item rules operate on
their records; their data files carry the records and the module
carries the rules:

- `compositions.json` — instrument compositions: a base crossed
  with class context, under suffix-protection and class-anchoring
  rules; CP records keyed to a commodity also carry its units and
  cost types, and a realization naming another unit fails. The
  file is the one merged home (step 6d): the old2 `common_data`,
  tagger `derivatives_core`, and tagger `defs/old/` pools stand
  collapsed into one record set, every record in battery shape
  (id + payload + `sources` provenance). The same file carries
  `generic_compositions` (bare generic forms, no risk class —
  the gen seed inventory) and `compound_contexts` (the generator
  grid's compound families plus old2's prefix sets, as
  combination-only context records that ground no class alone).
- `commodities.json` — the CP commodity catalog: the generated
  catalog from `pricing/commodity_name_generator.py` (384 names)
  is the composition vocabulary's source of record; old2's
  7-name set folds in as a subset.
- `exposures.json` — exposure compositions: the hedged items a
  class can hold, each with the position roles it pairs with; a
  persona's exposure composition keys resolve here.
- `frames.json` — frame families: era availability,
  statement-location placement, and role restrictions per family,
  checked before a family's builder runs.

Closed reference lists (months, subject forms, company-name
parts, counterparty and method lists) stay in `slots.json` as
plain data: no per-item behavior exists to house in a class.
Step 6i merged the alt's `bert/template/common.py` lists into
the same home (currencies and currency pairs, geographies,
cities, states, quarters, volume and money units, balance-sheet
locations, materiality terms, adverb sets), and the months list
now carries the alt's abbreviated forms alongside the full
names.

Step 6m added the fixture-mined EQ compositions (`equity_collar`,
`covered_call`, `prepaid_forward`, `equity_index_futures`) and
exposure compositions (`eq_investee_shares`,
`eq_annuity_guarantees`, `eq_variable_contract_liabilities`) to
the two files above; their `sources` cite the mining record
(census/mined-templates-eq.md) per record, as no old2 carrier
exists for them. The constructions drawing on them stand in
`derivative_user.apps.generator2.eqforms` and `derivative_user.apps.generator2.eqprograms`.

## Alt template stock (`altstock.json`)

The acct-cik alt generator's literal template stock (step 6i):
one group per source module (`hedges.py`, `w_emb.py`,
`other.py`) carrying every pattern list and slot list
literally, the builders' in-code phrase lists under
`inline_phrases`, and their in-code string stock under
`fragments`. Expansion products — lists the source materializes
by composing the carried lists — stand per group under
`products` as carried-consolidated records with their expansion
counts and basis; the single drop stands under `dropped` with
its reason. Loaded and drawn by `derivative_user/apps/generator2/altstock.py`.
`bert/template/tabular.py`'s lists stand in `tables.json` under
`alt_stock` instead (the table home), and `common.py`'s lists
in `slots.json` (above).

## Pool inventory (`pools.json`)

The tagger's regex-pool phrase inventory (step 6i): the
`database_filter/defs/` pools materialized on the venue by
executing the builders in the source venv, then crossed through
the `augment_data.clean_terms` bridge (matrix M26), so records
carry plain-text phrases with per-class provenance — never
regex syntax. Entries the bridge cannot clean stand under
`not_carried` with their counts and the reason (regex machinery
stays classification-side, per the port map). Loaded by
`derivative_user/apps/generator2/inventory.py` (`PoolRecord`, `load_pool_records`);
the false-positive glue family draws its vocabulary from the
carried `derivatives_core` VERB_LOOKAHEAD record. The
`GEN_HEDGES` denotation stands transcribed as the
`gen_hedge_terms` vocabulary in `falsepos.json`.

## Atomization (`atoms.json`)

The atom layer's records (step 6n), built by
`derivative_user.apps.generator2.atoms.build_records` and regenerated with
`python -m derivative_user.apps.generator2.atoms`: one record per carried template
across the three template stocks — the frames variants above,
the alt pattern entries, and the `falsepos.json` templates.
A decomposed record carries the template's atom skeleton (the
text with each `{field}` annotated `{field:kind}` over the
typed atom vocabulary in `derivative_user.apps.generator2.atoms.ATOM_KINDS`) and its
slot map; a non-decomposable record carries its per-item reason
instead (fixed text whose wording is the form, a pending slot
with no injection source in the current value machinery, or a
slot standing outside the atom vocabulary). Atomic mode — the
stock renderer's, the FP family's, and the alt renderer's
atomic draws — renders the decomposed records' skeletons,
injecting each atom from the specimen's own state first and
the stock's carried sources second; the non-decomposable
remainder keeps the whole-template draw. The alt expansion
products and the builders' `fragments` phrase stock are not
template surfaces and carry no records here: the templates
they compose into are the pattern entries, which do.

## Table data (`tables.json`)

The table engine's data (`derivative_user/apps/generator2/tables.py`, step 6c): per
kind, the lead-in forms and column headers the realized table
rides under, plus the income-statement locations the AOCI
reclassification kind names and the statement line items the
statement kinds carry. Lead-ins and headers are the inherited
table-text stock — the alt generator's table text and the
tagger's header vocabularies — carried as data; amounts are
never data, since every figure is drawn at generation time and
recorded in the table's state.

## Mined CP constructions (step 6m)

The fixture-mined CP templates (census/mined-templates-cp.md)
land as seven compositions in `compositions.json` (commodity
collar, costless collar, basis swap, floor, three-way collar,
forward freight agreement, weather derivative — each citing its
mined template in `sources`), two table kinds in `tables.json`
(`notional_stance`: purchased/sold notional rows, T2;
`production_share`: open collar positions by quarter with
floor/ceiling pairs, T4), and the specimen families in
`derivative_user/apps/generator2/commodity.py` (the NPNS election's documentary
forms, the not-designated book with regulatory offset, the
physical-book and program stance forms, exchange settlement,
the capped trading program, input-cost hedges, the weather
product line).

## Gate note

`derivative_user/` is in the finalized gate's lint/format path
list (`check.py`'s PY_PATHS names the package root); the
package's tests run inside the finalized gate by explicit path
alongside the root suite.

## Credit constructions (step 6m-CR)

The mined CR constructions (`derivative_user/apps/generator2/credit.py`, census
`mined-templates-cr.md`) ride on three data additions: the
basket, index, equity-underlying TRS, and insured compositions
in `compositions.json` (the TRS keys class by underlying — the
credit-underlying form is `total_return_swap`, the
equity-underlying form is `equity_total_return_swap`); the
era credit-event sets in `slots.json` (`credit_events`,
`credit_events_pre2001`, `credit_events_short`); and two
composition keys homed in `credit.py` itself
(`swap_participation_protection`, `credit_contingent_feature`),
kept out of the draw pool on the embedded.py precedent.

## Standards-update catalog (`standards_updates.json`)

The pronouncement catalog for the standards-update family
(`derivative_user/apps/generator2/standards.py`, step 6k): one record per
pronouncement — citation form (sfas / asu / fsp / eitf / sab /
dig), number, title, subject phrase, issuance month and year,
the first fiscal year a calendar-year filer must adopt, early
adoption permission, a derivative-subject flag, and the era
registers whose specimens may cite it. Dates and era gating are
construction rules in the builder, not prose conventions: a
record never serves a fiscal year before its issuance or past
its recency bound, ASU records serve only the fas161 and
offsetting registers, and no SFAS record serves the offsetting
register. The file's `provenance` field carries the sourcing:
the FASB / SEC staff record per pronouncement, cross-checked
against the fixture stores' attested update passages and the
tagger's standards vocabulary (`acct_std.py`).
