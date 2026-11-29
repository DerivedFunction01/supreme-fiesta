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

## Standing caveats for the builder

- Existing EFTS leaves cover the plain-swap compositions
  (ir.near_swap_notional / _designated / _outstanding in the merged
  counts; ir.near_swap_fv exists as a leaf but its counts are
  absent from the merged basis) — the new leaves are the
  instrument-phrase compositions, which do not exist yet.
- Designated's era bound is a property of the anchor, not of the
  instrument: it applies to the callable/CMS cells in their
  pre-2001 slices exactly as it does to the plain carrier.
- Prices are the pass-3 fixture basis; on the draw's own served
  population the anchors re-price as any candidate does.
