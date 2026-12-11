# Step 4 — TABLES lane dispositions

Scope: the tables tree (`generator2/data/tables/`, one file per kind) in the §4.6 record form — `{id, kind, caption, header_array, row_family, classes, eras, provenance}`. Header vocabulary is array data (`arrays/table-headers.json`, role `header`); row prose is template data; neither is embedded in a table record. A table record is data, never prose: no narrative text in any field beyond the caption, which is the CAPTION-licensed field of the record form (spec §7.1(d) names table captions an atomic home). Era variation is by era range on the record, never by era folder. The realization engine is a step-5 module (§1.3 resolution); this lane authors records only.

**Authored: 21 records over 7 kinds** — positions 9, comparative 2, aoci 2, maturity 2, hierarchy 1, impact 1, statements 4.

**Row-family convention (set by this lane; no sibling lane had landed one):** `row_family: "tables"` names the per-class tables family (`templates/<class>/tables.json`), resolved at render against each of the record's classes — the family stem is uniform across class scopes by the plan tree, so the stem is the complete reference. The one exception is the statements kind's non-derivative records, whose rows are document-genre rows: `row_family: "contexts/statements"`.

**Scope note (one file outside the tables tree):** `arrays/table-headers.json` was extended with four header arrays (`headers_comparative`, `headers_hierarchy`, `headers_impact`, `headers_statements`). Header vocabulary is array-kind data by the spec's own filing (D-S2), the foundations stock carried only three of the seven kinds' arrays, and no other step-4 lane owns that file — the tables lane is its only possible author. The three foundations arrays (`headers_positions`, `headers_aoci`, `headers_maturity`) are carried unchanged. New entries are composed from the tagger's named header-set families (level, location, value — `table_processor.py` via matrix Intent 10), the surviving carrier for headers.

## Dual-surface disposition per kind

Tables are the phrase-series surface's tabular form; the tagger reads tables as text (its TABLE evidence tier), so every kind below serves the phrase-series surface in tabular realization. The header arrays additionally cross-serve the bag-of-words surface: header vocabulary is anchor/fence vocabulary in the tagger's matching sets.

- **positions** — phrase-series (tabular); headers cross-serve bag-of-words. The class-rowed position mass.
- **comparative** — phrase-series (tabular); headers cross-serve bag-of-words. Prior-period columns are historical by R-A1; the kind carries no state of its own.
- **aoci** — phrase-series (tabular); the reclassification record's rows are the surface R-D2's residue signature is read off (evidence for the classifier's AOCI reads, never grounds for present use).
- **maturity** — phrase-series (tabular); the maturity buckets are the tabular form of the tagger's MAT_FUT evidence family.
- **hierarchy** — phrase-series (tabular); the level vocabulary cross-serves bag-of-words.
- **impact** — phrase-series (tabular); the FAS 161 gains/losses location form.
- **statements** — noise-arm tabular: phrase-series form, grounds nothing; the non-derivative statement mass a specimen carries instead of or around derivative content.

## Carried literally (mined table constructions — one record each, form unchanged)

- `pos_balance_sheet_location` — mined IR T12: FAS 161 balance-sheet location + fair-value tables, designated / not-designated split (fas161, offsetting_asu).
- `pos_protection_bought_sold` — mined CR: the FAS 161 bought/sold protection split as row structure (the table engine's LACKS item 3 in the CR mined record), FY2011 specimen (fas161, offsetting_asu).
- `pos_futures_stance` — mined CP T2: futures purchased/sold stance as table rows; R-B11's stance fact in tabular form (fas133 onward).
- `pos_open_by_quarter` — mined CP T4: open positions tabled by quarter with floor/ceiling pairs (fas133 onward).
- `pos_summary_pre133` — mined IR T5: pre-133 accrual hedge accounting with a swaps summary table, FY1997 (pre2001 only; classes ir/fx — the pre-133 combined interest-rate-and-currency surface).
- `pos_credit_exposure_by_rating` — mined CR: total credit-related product exposure by counterparty credit rating (fas133 onward).
- `mat_fx_agreements` — mined FX: two-leg foreign exchange agreements (receive/pay rows, average contractual rate) inside the market-risk maturity table with expected-maturity buckets and a fair-value column (all eras; the specimen carries DM, pre-2001 attested).
- `stmt_eps_equivalents` — mined EQ T4: antidilutive common-stock-equivalents table (FELINE PRIDES / Upper DECS specimen, issuer side; all eras).

## Carried consolidated (old2's eleven table builders → the seven kinds; survivor named per item)

- derivative position builder → `pos_gross_net` (positions).
- notional-vs-FV builder → `pos_notional_vs_fair_value` (positions; all eras — the SFAS 119-era summary form is era-continuous).
- asset/liability FV builder → consolidated into `pos_balance_sheet_location` (positions): the FAS 161 location form is the same table with the designation split the mined record attests; one survivor, no second record.
- FX exposure builder → `pos_fx_exposure` (positions; fas133 onward).
- YoY comparative builder → `cmp_year_over_year` (comparative).
- three-year comparative builder → `cmp_three_year` (comparative).
- AOCI reconciliation builder → `aoci_rollforward` (aoci; classes ir/fx/cp/cr — derivative AOCI components; non-derivative AOCI is never evidence, R-D2).
- AOCI reclassification builder → `aoci_reclassification` (aoci).
- maturity builder → `mat_expected_maturity` (maturity).
- FV hierarchy builder → `hier_fair_value_levels` (hierarchy).
- derivative impact builder → `imp_gains_losses` (impact).
- Statement builders (old2 `noise_definitions.py`: balance sheet, income statement, cash flow) → `stmt_balance_sheet`, `stmt_income_statement`, `stmt_cash_flow` (statements, noise-arm kinds per spec §1.3).

## Era assignments priced, not defaulted

- `aoci_reclassification` carries **offsetting_asu only**: the standalone reclassification-detail table is the ASU 2013-02 form. The pre-2013 reclassification presentation is consolidated into `aoci_rollforward`'s rows (its header array already carries the reclassification line) — named here, not silently era-extended.
- `hier_fair_value_levels` carries **fas161 + offsetting_asu**: the FAS 157 hierarchy form's first year (2008) falls inside the era register's fas133 span, but the form's attested disclosure mass is the FAS 161 register onward; the 2008 tail is dropped from this record with that reason rather than era-extended on a boundary year.
- FAS 161 tabular kinds (`pos_gross_net`, `pos_balance_sheet_location`, `pos_protection_bought_sold`, `imp_gains_losses`) carry fas161 + offsetting_asu: the tabular disclosure shape itself postdates old2 and the earlier eras' position presentation rides the prose families and `pos_notional_vs_fair_value` / `pos_summary_pre133`.

## Dropped with reason

- **Tagger table machinery** (`table_processor.py` `TableToTextConverter`, `prefilter_database.py` table stripping, `old/database_filter/table_cleanup.py`) — pipeline machinery over real filings (the Intent 17 boundary, matrix Intent 10's exception noted): the generator has no filing input for it to operate on. Its header knowledge is the carried part, as the header arrays.
- **old2 table substrate classes** (`table_definitions.py` `FinancialStatementTable` / `GenericTable` / `HTMLTableConverter`, and the tagger's `defs/table_definitions.py` duplicate copy) — rendering machinery, not data; the duplicate copies collapse into the step-5 table engine's substrate (matrix Intent 10), never into records.
- **Alt table-as-text generators** (`generate_derivative_table_text`, `generate_noise_table_text`) — pattern-expansion machinery; the greenfield renders tables through the one engine (spec §6.4). Their attested forms are the kind records above.
- **CR maximum-potential-payout line** (mined CR T28's companion form) — attested in the mined record as a full prose form, not as a table; it belongs to the CR class templates lane, not the kind tables. No table record manufactured for it.
- **Per-class table-row families** — not authored here by design: class-specific row families live in `templates/<class>/tables.json` (§4.6) and are the class lanes' step-4 scope; this tree holds the kind tables only.

## Verification

- `tables.table_records()` loads 21 records (positions 9, statements 4, aoci 2, comparative 2, maturity 2, hierarchy 1, impact 1); every record's declared kind equals its file kind; every `header_array` resolves to a role-`header` array.
- `validate.validate_all()` over the whole data tree: **0 findings** (no-bare-literal incl. fixity, slot-resolution, attestation, name-form, category membership).
- No venue gate per the lane brief — the union gates once at fan-in. pytest is not installed on the agent VM, so the package test modules were not run locally; the loader + validator smoke above is the pre-check, and the fan-in gate is the verdict.
