# IR priced positive-use anchor set — lane 04's supply for lane 02's NEAR-draw form

Joinable form: `pricing/ir-anchor-set.csv` (12 rows: four anchors ×
two widths, plus the any-anchor and ≥2-anchor combination rows at
both widths; built by `pricing/build_ir_anchor_set.py` from pass
3's deposited data). This is the anchor set lane 13's NEAR-draw
form (SPEC §7) asked for: the forms carrying ACTIVE-side prices on
the ir side, in a shape lane 02 can build NEAR leaves from.

## The set

The instrument operand as priced is the bare token set
{swap, swaps}; the anchor operands are pass 1's definitions,
unchanged through passes 2–3:

| anchor | operand | priced widths | era bound |
|---|---|---|---|
| notional | term "notional" | NEAR 20, NEAR 35 | all eras — the pre-133 anchor of record |
| designated | term "designated" | NEAR 20, NEAR 35 | **post-2001 only** — collapses pre-133 |
| fair value | phrase "fair value" | NEAR 20, NEAR 35 | all eras priced |
| outstanding | term "outstanding" | NEAR 20, NEAR 35 | all eras priced |

Widths are token windows in the passes and word distances in the
EFTS NEAR form; NEAR 20 is the headline width, NEAR 35 the priced
sensitivity width. Prices in the CSV are pass 3's combination
prices (carrier & anchor, fixture basis: panel join 196, register
join 150) — the anchors were priced in combination, per
derivation-by-combination, and the ≥2-anchor row is the
verdict-grade combination (panel fp 0 at w20 on that basis).
Fair value is the strongest single anchor (w20: P 1.000 / R .756,
register 40 ACTIVE fired); designated is era-bound (lane 03's
pre-2001 mining: 1.5% of swap occurrences within 20 words pre-133,
era recall .05) and must not be built into pre-133 draw cells;
notional is the anchor that stands in that era (20.2% within 20
words).

## How the draw cells compose

In draw use the instrument operand is replaced by the target
instrument phrase, quoted, and the anchor set rides it unchanged:

- **IR × callable swaps** — "callable swap" / "callable swaps"
  NEAR(20) × {notional, designated, "fair value", outstanding},
  each anchor a leaf; the cell's positive-use side is any-anchor,
  its verdict-grade side ≥2 anchors. (EFTS existence 592 filings,
  zero register gold — the draw's purpose.)
- **IR × CMS swaps** — "constant maturity swap(s)" NEAR(20) × the
  same anchor set. (Existence 468, zero gold.)
- **EXITED × ir** — the instrument side stays the plain swap forms
  and the anchor set rides whole: the anchors spot positive use,
  and the EXITED cell's specimens are the ones whose positive-use
  spotting is historical — the draw pairs the anchor hits against
  the era's filings under selection symmetry, and the reads make
  the ACTIVE/EXITED call. Named honestly: no anchor or anchor
  combination priced an EXITED separation in passes 1–3 (the
  sentence-scale ratio rule also failed, pass 3), so this cell
  rides the anchors as its positive-use spotter, not as a priced
  EXITED detector.

The instrument phrase carries the class context, so the NEAR
composition satisfies the generic-instruments-require-context rule
by construction: no bare instrument token is drawn without its
anchor context.

## Extension — the prefixed usage-verb family (SPEC §7 amendment, 0425471)

Joinable form: `pricing/ir-anchor-set-verbs.csv` (16 rows; built
by `pricing/build_ir_anchor_verbs.py` from the venue scan
`pricing/ir_verbs.py`, run deriv-ir-verbs-20261129T214009Z;
ir-verbs-data.json sha256 15dbe342…e0649f). Under the amendment an
anchor phrase carries a prefix word that blocks negation: the
anchor side recalls the positive verbs of usage in their
first-person forms over the self-reference subjects — **we / the
Company / the registrant / the partnership / the Bank / the Fund**
— and a phrase enters this set only with its prefix attached, so
a negated statement cannot match the positive form. The family
below was generated with subject-verb agreement over those
subjects (we use / the Company uses / we have entered into / the
Company has entered into, and kin) and priced on the fixture
population: a form fires where its contiguous prefixed phrase
stands within 35 tokens of an IR instrument token. That NEAR-35
composition is this family's priced width; NEAR 20 enters
undesignated and gets both widths counted, per the standing
derivation. The notional and fair-value anchors above stand as
priced and are untouched by this extension.

Family spotting (fixture basis; panel join 196; register join at
scan time 170 — 56 ACTIVE / 101 INACTIVE / 4 EXITED / 9
UNRESOLVED, the register having grown past pass 3's join):

- **Family union: 276 docs, panel P .851 / R .733; register
  44/56 ACTIVE, 18/101 INACTIVE, 3/4 EXITED fired.** Occurrence
  anywhere without the NEAR composition fires on 927 docs at
  panel P .439 and is not an anchor form — the prefix alone does
  not anchor; the prefix in NEAR composition does.
- Strongest members: **entered into** (past; 193 docs, P .962 /
  R .581, register 32 ACTIVE and 3 of the 4 EXITED joins — the
  family's EXITED carrier), **use** (99, .833/.291), **enter
  into** (81, .885/.267), **have/has entered into** (67, panel
  P 1.000, fp 0), **utilize** (45, .750/.105).
- Priced and weak, named so the draw does not lean on them:
  **maintain** (.400 near instruments — policy-flavoured),
  **engage in** (P 0.0 near instruments — generic
  hedging-activity language), **employ/employed** (attested in
  register evidence, negligible near instruments).
- Register-evidence attestation, independent of the scan: 12
  prefixed forms appear in the IR register's own evidence text
  (34 mentions), including "the company enters into", "we
  entered into", "the company has entered into", "the company
  holds", "the company uses", "we use".

In draw composition these phrases take the anchor side exactly as
the priced anchors do — instrument phrase NEAR prefixed verb
phrase — and the prefix requirement binds them in that position:
no bare verb anchors a draw.

## Standing caveats for the builder

- Existing EFTS leaves cover the plain-swap compositions
  (ir.near_swap_notional / _designated / _outstanding /
  ir.near_swap_fv, all counted in the merged basis — lane 02's
  correction: the fair-value leaf's counts stand there; their
  absence in this lane's pass-3 read was on the register-join
  basis, not the counts basis) — the new leaves are the
  instrument-phrase compositions, which do not exist yet.
- Designated's era bound is a property of the anchor, not of the
  instrument: it applies to the callable/CMS cells in their
  pre-2001 slices exactly as it does to the plain carrier.
- Prices are the pass-3 fixture basis; on the draw's own served
  population the anchors re-price as any candidate does.
