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

## Anchoring correction (SPEC §7, owner rule 2026-11-30, retroactive)

The set as first issued (3cb6557 / dae3dd5) carried 49
unanchored leaves: the 42 statement-location cross leaves
(verb NEAR location, no derivative term), 2 AOCI phrase
leaves (the bare anchor and the bare reclassification
phrase), and in the table set the generic loc leaf and the
4 generic offsetting captions. Under §7 a search with no
anchored term is a generic search and measures nothing
about usage — those leaves are **unmarked**: their
built/verified standing is struck and they are re-issued
here in anchored form (the cross leaves gain a flat
`derivative AND` leg; the AOCI anchor is replaced by its
hedge-bound form; the reclassification phrase and the five
generic table leaves gain `AND derivative`). The anchored
leaves that stood — the fair-value form, the three
trading-value forms, the derivative-bound AOCI leaves, and
the table set's instrument-legged leaves — are unchanged.
The re-issued files supersede the queued sets at lane 02
before firing.

## Phrase-first rework (SPEC §7, owner rule 2026-11-30)

Phrase form first; NEAR is the list fallback. Applied to
this set before firing: the statement-location construction
(frame + location) is contiguous in its specimens
("recognized in earnings", "recognized in other
comprehensive income"), so the cross is re-expressed as
**54 phrase leaves** — six frames (recognized in, recorded
in, reported in, reflected in, included in, component of)
× nine location phrases, each under the flat `derivative
AND` anchor leg. A reduced NEAR set (21: seven verbs ×
income/earnings/balance) is retained and named
`statement-location-fallback` — it prices the interrupted
construction, where grammar inserts material between frame
and location ("recognized in the consolidated statements
of operations and comprehensive income"), its width pricing
the interruption. The fair-value leaf is re-expressed in
phrase form (`"fair value"` — the NEAR reconstruction of a
contiguous phrase is not spent). The trading-value NEARs
stand: their specimens are interrupted (strike/settlement
terms attach across amounts and contract lists). The set
now stands at 83 leaves (59 phrase, 24 near).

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

## Table shapes as phrase families (lane 13's commission, 118be71)

The pass-1 table shapes join the programme as phrase
families in the same three-leg form (leaves counted at lane
02 → hit sets at lane 13's intake → stage scoring):
`pricing/g2-table-leaves.json`, 22 leaves, kind `phrase`,
source `g2-table-lane08`. The shapes' caption language is
the leaf text: loc-table as `"location in statement of
financial position"` (generic, and per class under a quoted
instrument AND leg); notional-table as `"notional amount"`
per class; offsetting-table as its caption set (`"gross
amounts recognized"`, `"gross amounts offset"`, `"net
amounts presented"`, `"amounts subject to master netting"`,
plus `"gross amounts offset"` per ir/fx/cr); fv-hierarchy as
`"fair value hierarchy"` / `"recurring basis"` under a
derivative leg; effects-table as `"effect of derivative
instruments"` (and its OCI variant). basis_adj has no phrase
family — it stands eliminated at weight in pass 1, and its
route back is the specimen watch alone.

## Cascade-role classification (SPEC §7, owner rule 2026-11-30)

Cascade leaves anchor for usage and activity; a
phrase-existence form is a context/population leaf, never a
cascade leaf. Applied at this seat: the statement-location
cross (anchored form), the fair-value form, and the
trading-value forms are usage/activity forms — they require
an outcome verb in location proximity or an instrument in
price proximity — and keep role `evidence`. The AOCI phrase
leaves are phrase-existence forms and carry role `context`;
in the table set (`pricing/g2-table-leaves.json`) every
leaf is a caption-existence form and the whole set carries
role `context` — those leaves stage at lane 13 as
context/population, not as cascade candidates. Every leaf
record in both files carries its literal EFTS query
expression in its `query` field, as the rule's companion
requires.

## Present-usage lock (SPEC §7, owner rule 2026-11-30)

A good contiguous phrase is locked in by a present-usage
anchor — the filing's own year in the assertion's date
position, or a present-usage word. Applied at this seat in
`pricing/g2-locked-leaves.json` (12 leaves, family
`locked-position`): the attested present-position phrases
per class ("interest rate swaps outstanding", "foreign
exchange contracts outstanding", "futures contracts
outstanding", "credit default swaps outstanding", "total
return swaps outstanding", and kin), plus two word-locked
cascades (currently / presently composed with the
instrument and outstanding). These are the high-precision
locked forms. The year-in-date-position realization is
lane 02's to settle; these leaves carry the lock slot for
it. Every other phrase candidate at this seat — the 54-leaf
statement-location core, the tranche supplements, the
caption sets — stages as a population leaf, not the locked
form, and is accounted as such wherever it is staged.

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
