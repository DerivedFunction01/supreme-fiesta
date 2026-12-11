# Gentemplate revision 2 — register account (lane 11; A4 of the v2.8 augmentation plan)

Generator: pricing/family_gentemplate_rev2_generator.py.
Register: pricing/family-gentemplate-rev2-register.json —
**253 leaves, 68 attested, validation failures 0 after
dispositions**. Counts queue: pricing/family-gentemplate-rev2-
queue.json (lane 02, counts-first). Pricing at lane 14 by the
chain method; lane 03 rates on landing. Prices below are
register-evidence basis over chain heads.

## What revision 2 changes (R-01 / R-02 / R-03)

**(1) Schema (R-01).** Every leaf carries the delta compiler's
fields — era_scope, year_lock_scope, slice_id, role,
pack_group — alongside this programme's attested/generated
provenance with seed keys (the distinction the delta's catalog
lacks; rev1's 54/234 marking carries forward: rev2 68/253).

**(2) Compile-time validators (R-01) — the falsifier fires.**
The ported validators (EFTS-syntax law; Gate-7 checklist:
modal-bare ban in active roles, banned bare phrases,
anti-bleed class-token bound, census bound) convicted **12 of
the first-pass 265 leaves**, so the schema is not bookkeeping:
- 8 eq "equity contracts" crossings — unbounded under the
  delta's census bound ("equity"/"contracts" carry no bound
  token): **dropped** (the phrase was the weakest eq form;
  eq keeps swaps/options/warrants/derivatives/total return/
  swap agreements).
- 2 axis-B NEAR leaves (cr gain NEAR swap, eq loss NEAR swap)
  — anti-bleed conviction: a bare "swap" is no cr/eq class
  anchor: **dropped as mis-crossings**.
- 2 axis-C fragments ("amounts reclassified", "ineffective
  portion") — unbounded alone: **re-formed as AND-bound
  leaves** with "derivative".
After dispositions the register compiles clean (0 failures).

**(3) Axes B/C added (R-02).** The two discourse functions
rev1 has no counterpart for, generated as axes, not copied
leaves (the delta's forms were verified on its gold; their
precision here is unmeasured until lane 14 prices them):
- **Axis B — P&L mechanics (16 leaves):** attested exact forms
  price strongly ACTIVE on evidence — hedge ineffectiveness
  52 ACT / 0 INACT, derivatives not designated as hedging
  instruments 23/0, unrealized loss on derivative 23/4,
  unrealized gain 11/3, loss on derivatives 11/1; change in
  fair value of derivative splits 17/14 (the mechanics phrase
  is state-mixed, as a mechanics form should be). Plus 8 class
  NEAR chains (gain/loss/settlements NEAR class core).
- **Axis C — AOCI mechanics (10 leaves):** reclassified from
  aoci 32 ACT / 8 INACT / 7 EXIT, reclassified from
  accumulated other comprehensive 6/0, amounts reclassified
  (AND-bound) and ineffective portion (AND-bound; the exact
  fragment priced 19/2), the AOCI×derivative AND leaf, plus 5
  class NEAR chains (core NEAR reclassified/comprehensive).
  Axis-level read: mechanics leaves fire where positions
  exist — they are **corroboration/intersection material for
  the chain method, not standalone realizations**; lane 14
  prices them as such (their role field reads positive as
  generated candidates; the chain placement is lane 14's).

**(4) Alias leaves (R-03).** 9 leaves in generator2's
alias-binding form: introduction phrase AND alias phrase
(document-level binding: "interest rate swaps" AND "the
swaps"). Correction (2026-12-04, on lane 02's full-collection
report): the two cp pairs initially shared one leaf_id
(gt2_alias_cp_the_contracts) because the id carried the alias
only, so their counts merged on the first form (4,206) and
the second form was never separately counted. Leaf ids now
carry the introduction form as well (253 unique ids over 253
leaves), the queue is re-filed with the full schema on every
leaf (year_lock_scope and slice_id were missing from the
queue JSON as first filed), and the renamed second cp form
(gt2_alias_cp_commodity_contracts__the_contracts) goes to
lane 02 for its own counts fire — the alias axis is priced
from body counts alone, so no count may stand for two forms. Evidence attestation is near-absent by construction —
adjudicators quote position sentences, not definitions (2
attested introduction shapes in evidence: (the "swaps") 1
ACTIVE FY1999 ir, (the "agreements") 1 ACTIVE FY1999 ir) — so
the alias axis stands as generated forms whose falsification
is the counts screen on bodies, named as such.

**(5) Bare-plural defect cured.** Entry verbs cross only with
suffix-bearing phrases or singular+article shapes. The cured
forms price as the precision shapes they are: "entered into
an interest rate swap" **53 ACT / 2 INACT / 3 EXIT** (rev1's
defective bare-plural crossing "entered into interest rate
caps" fired 6 INACT / 0 ACT); "entered into interest rate
swap agreements" 17/3/3; "entered into a credit default swap"
6/1/1. Usage axis totals 208 leaves; lock axis carries rev1's
10 unchanged in form, now schema-bearing.

## Cap and screening

253 leaves on the register's face. Lane 02 fires counts for
all; only leaves with nonzero counts in their class partitions
pass to hit sets. Lane 14 prices class and state separately
per leaf, axes kept distinct — the axis dimension (usage vs
mechanics vs alias) is part of the pricing question, as the
verb dimension was in revision 1.
