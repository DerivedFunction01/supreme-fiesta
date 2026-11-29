# Generator-space grid — for lane 13's instrument-saturation table

Source: acct-cik's DerivativeGenerator space, extracted by introspection
+ static read of `defs/derivatives_core.py` and the per-class
`*_regex.py` DERIVATIVES configs (2026-11-29). Artefact:
`harvest/generator-grid.csv` (179 rows). Rebuild:
`scratch/build_generator_grid.py`.

## The grid's three layers

1. **Compound families (SPEC_BASE)** — the generator's prefixed forms,
   named as it names them, expanded to modifier × head cells:
   SPECIAL_SWAP (4 modifiers × swap), TRADING_OPTION (22 × option,
   incl. barrier / lookback / binary / digital / knock-in / knock-out /
   range accrual), CORE_OPTION (5 × option), SPECIAL_FUTURES (7 ×
   futures), SPECIAL_SPREAD (12 × spread), SPECIAL_OTHER (5 prefixes ×
   6 heads), TRADING_COLLAR (12 × collar, incl. costless /
   participating / zero-cost). 103 cells.
2. **Plain bases by group** — CORE_UNAMBIGUOUS (12), UNAMBIGUOUS (15),
   AMBIGUOUS (7: option, lock, cap, floor, put, call, hedge), TRADING
   (5), MISC (warrant, spread), NON_BASES (5, compounding-only), each
   combinable with the suffix groups: UNAMBIGUOUS (contract,
   instrument), AMBIGUOUS (agreement, arrangement), MISC (commitment,
   transaction, position, obligation, activity, asset, liability,
   involvement, holding).
3. **Per-class configs (30)** — each class module's DERIVATIVES
   instances with their PREFIX set named as the module names it
   (fx: forward_types / currency_name_prefixes / fx_prefixes /
   naked_prefixes; cp: general_commodity_prefix / _FREIGHT /
   _GEN_COMMODITY / _SOFT_PRICE; cr + crypto: strict_core_terms; eq /
   gen / trading / misc likewise), its base set expression and its
   LOOSE flag — the strict/soft/loose axis of the grid.

## Join form

Lane 13's table joins on the family name as the generator names it
(SPEC_BASE family, BASE group member, or the class config's PREFIX set)
— a form absent from gold is stated as a **zero against its grid cell**,
never omitted: the grid is the denominator. The head/tail split reads
off the joined table: saturated = mass + no novelty; thin-but-live =
specimens, no depth; unrepresented = the cell exists here and reads
zero on both the gold side and (where counted) the EFTS side — lane
02's tail counts (34 leaves, fired 2026-11-29) are the EFTS side for
the undrawn pool cells (the SPECIAL_* / TRADING_* bare surfaces and the
activities suffix expansions).
