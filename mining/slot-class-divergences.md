# Slot-class divergences — generator slots vs class-by-underlying-risk

For lane 13's instrument-classification census (owner
direction 2026-11-30). Population: acct-cik's class
generators (defs/ir_regex.py, fx_regex.py, eq_regex.py and
the resolved generator pools) and the counted battery's own
assignments (harvest/build_leaves.py). A divergence is a
generated instrument whose slot class differs from its class
by underlying risk. Slot classes are candidates, not
assignments, until the census verdicts.

## Divergences named

1. **Cross-currency interest-rate swaps — slot ir, risk fx.**
   ir_regex's core terms carry
   `(?:(?:cross|multi)[- ])?currency\s+interest(?:[- ]rate)?`
   (ir_regex.py line 80, in the resolved pool
   strong_core_terms), so the ir generator composes currency
   interest-rate swap forms in the ir slot. The fx generator
   composes the same family in the fx slot
   (`(?:cross|multi)[- ]currency(?:\s+interest[- ]rate)?`,
   fx_regex.py line 30). By underlying risk the
   cross/multi-currency forms are **fx**: the currency
   exchange is the risk borne. The counted battery already
   classes currency forms fx throughout (fx.currency_swap,
   fx.cross_currency, 20 leaves). Whether a specific filing's
   form also grounds ir is the R-B1 construction question,
   never the phrasing's class. The unqualified
   `currency interest rate` form (no cross/multi prefix) is
   generated in the ir slot without distinguishing the
   single-currency case; see the aligned case below.
2. **Basis swaps — slot ir, conditionally fx.** The battery
   and generator slot basis swaps ir (ir.basis_swap). A
   same-currency basis swap is ir by underlying; a
   **cross-currency basis swap is fx**. The slot assignment
   over-claims the unqualified form.
3. **Total return swaps — slot eq, underlying-open.** The
   battery classes the unqualified form eq
   (eq.total_return_swap). A total return swap's class is
   its underlying's: equity TRS eq, credit/bond TRS cr,
   commodity TRS cp. The slot's eq assignment over-claims
   the unqualified form; qualified forms should slot by the
   stated underlying.

## Aligned cases checked, not divergences

- **Single-currency forms in the ir slot stand.**
  ir_regex's `single[- ]currency` core term and its own
  test ("single currency basis swap", STRICT in ir) mark
  the sub-form with no fx leg; ir is its class by
  underlying.
- **eq's commodity literals are exclusions, not claims.**
  eq_regex lines 38–47 (commodity, energy, oil, gas, power,
  bond, debt, credit, gold, silver) are lookbehind
  restrictions on "market index" in EQ_INDICES — the eq
  slot actively excludes cp/cr-underlying indices from its
  index forms (its own counter-case: "commodity market
  index swap" → NONE). Aligned with class-by-underlying.
- **This seat's growth sets assert no slot classes.** The
  407 growth-queue leaves (mining/growth-leaves.json) are
  class gen throughout; the GP compounds whose underlying
  is open (index futures/option, volatility forms) ride gen
  until the census verdicts, per the coordinator's note.
