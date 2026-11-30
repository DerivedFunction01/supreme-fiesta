# CR NEAR re-expression specification (lane 14, family owner)

Findings first. Every CR NEAR leaf whose query carries a quoted
phrase in either operand is **unmeasured, not zero**: a NEAR
composition with a quoted operand returns empty on EFTS by
construction (lane 02's `harvest/NEAR-COUNTS-REPORT.md` — exact
separation over the battery's 181 NEAR leaves, 63 bare-operand
nonzero / 118 quoted-operand zero, no exceptions). CR's block is
**57 leaves**: 48 prefixed usage-verb compositions (the ndv
family, counted in run nd3l and held unmerged at
`scratch/efts-counts/counts-nd3l.json`) and 9 mined / draw leaves
in the master. The family's remaining 2 NEAR leaves are
bare-operand (`cr.near_credit_swap`, `cr.near_participation_swap`)
and stand validly counted; they are not in this block. This
specification rewrites the 57 in the register's adopted cascade
form for lane 13's adoption record and lane 02's counting —
counts first on the re-expressed set, hits after. The
machine-readable set is `pricing/cr-near-reexpression.json`
(57 entries, leaves.json schema, each naming the leaf it
supersedes for measurement). The entries carry kind `near` —
the harvest ranks three kinds only (near / phrase / term, by
sort order alone; counting reads the query), and the set rides
the rank of the NEAR leaves it supersedes. The first firing
(run derivative-efts-counts-ndx-20261130T041758Z) completed its
counts phase in full and then failed in its hits-ordering
phase on that rank (kind `cascade` absent from the battery's
table); the correction is recorded here so the label is never
mistaken for a counted form.

**Cascades are written flat — a parenthesized group is an
empty term on EFTS.** The first firing's counts were all zero
for a second mechanism, isolated by lane 02's spot battery: a
cascade carrying its NEAR legs in grouping parentheses
(`"credit default swap" AND (swap NEAR(20) notional)`) counts
0, while the identical cascade written flat
(`"credit default swap" AND swap NEAR(20) notional`) counts
1,722 — NEAR binds tighter than AND, so the flat form measures
the intended conjunction. Every query in the set is therefore
written with no grouping parentheses (the NEAR(n) syntax
parentheses are EFTS's own and stand). The as-fired zeros are
mechanism zeros of the parenthesis kind; the measurement of
record is the de-parenthesized recount (run
derivative-efts-counts-ndx2-20261130T075426Z).

## What does not change

This lane's document-side prices stand untouched: pass 2 and
pass 3 fired locally over collected bodies, not on EFTS counts,
so the anchor set's NEAR prices (participation NEAR30 family
5/0; cds_phrase NEAR20 notional and fair value 2/0 each) are
register-basis prices and are not repriced by the mechanism.
What the mechanism voids is the counts side only: the recorded
zeros for these leaves in the master, and any draw or hit
tranche resting on them. The FAS 133 CR draw and pass 3's EFTS
participation leg re-gate on the re-expressed counts.

## The cascade rules

- **R1 — destination leaves** (`"instrument phrase" NEAR(w)
  destination`): the instrument phrase becomes an AND leg; the
  destination becomes a bare-token NEAR leg between the
  instrument's head token (`swap`) and the destination's head
  content token at the leaf's own width; where the destination
  is itself a phrase ("protection sold", "fair value"), the
  phrase is carried as a further AND leg so its content still
  confines the document.
- **R2 — subject-phrase leaves** (`"reference entity /
  obligation" NEAR(w) credit`): the subject phrase becomes an
  AND leg; the class token `credit` becomes a bare-token NEAR
  leg against the phrase's head noun at the leaf's width.
- **R3 — prefixed usage-verb leaves** (the ndv family,
  `"credit default swap(s)" NEAR(w) "<subject> <verb>"`): the
  cds phrase becomes an AND leg; the attestation becomes two
  bare-token NEAR legs — subject-to-verb at a tight width (4
  for Company forms, 2 for we forms) and instrument-to-verb at
  the leaf's own width (20 / 30) — so a counted document
  carries the phrase, a first-person usage attestation, and
  proximity between the instrument token and the verb.

## The relaxation, stated

A cascade is not the original leaf. The original binds the
destination or attestation within w words of the instrument
phrase; the cascade binds the phrase and the destination
content to the same document and keeps a proximity measure
only where a bare-token NEAR leg survives (R1/R2: phrase-head
to destination; R3: subject-to-verb and instrument-to-verb).
The counted population is therefore a superset of the original
leaf's intent, by the register's adopted design: counts on the
cascade measure the population the draw then samples, and the
draw's blind reads price the sample — the cascade is a
selection form, not a verdict form, exactly as the co-fire
stratum was. Two further collapses are named: the auxiliary in
the has-forms ("has entered into") carries no token leg, so
each has-form shares its cascade with the plain past form —
the 48 ndv leaves map to 36 distinct cascade queries (45
distinct queries across the full 57-leaf set), counted
once per distinct query with leaf provenance preserved 1:1 in
the JSON; and R1's fair-value leg reads the destination
through its head token `value`, the phrase AND leg carrying
the full "fair value" confinement.

## Counting order

Counts fire on the re-expressed set in this order: (1) the
first-draw FAS 133 pair — `cr.ndx_cds_near_notional`,
`cr.ndx_cds_pl_near_notional`, `cr.ndx_cds_near_fv`,
`cr.ndx_cds_pl_near_fv`; (2) the mined NEAR(15) five; (3) the
ndv family. On the counts landing, the FAS 133 draw
(`pricing/cr_draw_fas133.py`) re-gates first and pass 3's
participation leg prices against the same return.
