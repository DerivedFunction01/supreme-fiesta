# G2 statement-location leaf family (lane 08, owner direction 2026-11-30)

Findings first. Fifty leaves: the statement-location family
built as an EFTS leaf set in its NEAR shape by construction —
an outcome verb NEAR(10) a location noun — crossed from the
scoped source lists in `prefilter_evidence.py`
(FINANCIAL_OUTCOME_VERBS × BALANCE_SHEET_LOCATIONS), plus
the FAIR_VALUE / TRADING_VALUE forms and the AOCI phrase
leaves. The commission's basis is pass 1's fire: location-
bound forms are the precision instruments of the table eras
(loc_table strongest in every era, zero-to-near-zero INACTIVE
fires at weight), so this family is a precision-side set —
its hit population is expected to be small and clean, and
draws from it enter gold rather than the pool drawing from
the CSV. Machine-readable set: `pricing/g2-location-leaves.json`
(source `g2-location-lane08`). Standing form: leaves → lane
02 counts → hit sets to lane 13 → stage scoring.

## Construction

- **statement-location cross (42, kind near).** The source
  verbs are two-word forms (recognized in, recorded in,
  reflected in, reported in, included in, classified as,
  component of); their head verbs are the bare NEAR operands
  (recognized, recorded, reflected, reported, included,
  classified, component). The source locations reduce to
  their head nouns (balance, earnings, equity, income,
  operations, sheets — income carrying other / comprehensive
  / net income; balance + sheets carrying "balance sheets").
  Full cross, one width (10, the tranche-1 statement-location
  width). Class is `all`: the family is class-generic by
  construction — a location-bound outcome sentence prices the
  filing's derivative reporting, and class attribution is
  the stage scoring's work at lane 13, not the leaf's.
- **fair-value (1, kind near).** `"derivative instruments"
  AND fair NEAR(3) value` — the FAIR_VALUE phrase
  reconstructed in NEAR form (fair NEAR value at width 3),
  class carried by the quoted AND leg in the cascade form.
- **trading-value (3, kind near).** The TRADING_VALUE_TERMS'
  head nouns in instrument proximity: swap NEAR(20) strike,
  option NEAR(20) strike, futures NEAR(20) settlement.
- **AOCI phrases (4, kind phrase).** The joint item's anchor
  phrase and its derivative-bound forms:
  `"accumulated other comprehensive income"`, the same AND
  derivative, `"reclassified from accumulated other
  comprehensive income"`, and `"other comprehensive income"
  AND "interest rate swap"`.

All NEAR leaves are form-checked at this seat: bare-token
operands both sides, widths in the query, flat cascades, no
grouping parentheses — the two mechanism-zero forms from
lane 02's NEAR-COUNTS-REPORT excluded by construction.

## Yield accounting

Per tranche on the counts' return: leaves counted, nonzero
share by family, and the count scale against the family's
precision expectation (a location leaf counting in the
millions is a form failure, not a yield — the population it
should name is derivative reporters, and its scale is read
against the battery's known leaves). Survivors' hit sets go
to lane 13 for stage scoring against gold; draws from this
family's hit population enter gold in the gold-variety
programme's form.
