# The ("interest rate") NEAR notional pair — lane 14 pricing, 2026-12-06

Findings first. **The pair is the cleanest broad IR anchor in the battery's measured set, and the battery does not hold it.** Priced in the derived form (the anchor chain interest → rate crossed with notional) at width 20: 1,381 hits — 1,142 ACTIVE_YE, 81 EXITED_YE, 158 INACTIVE — **FP share .173**, lower than any broad leaf in the FP/FN census (ir.near_swap_notional .210, ir.cash_near_swaps .183, ir.swap .484, ir.interest_rate .729) while carrying more ACTIVE hits than any swap-headed notional form. Its sole-coverage contribution against the census union is zero — it catches none of the 44 sole-missed cells and no ACTIVE cell the union does not already hold. The pair's value is precision concentration for the decision layer: 1,142 ACTIVE cells behind one leaf at .173 is a feature a P .8992 line can credit, where the leaves that currently carry that mass cannot be credited at their FP shares. Machine account: ir-pair-interest-rate-notional-20261206.json.

## Battery check

No standing leaf holds the pair in any spelling. The scan over all 489 queries of the battery of record finds no leaf pairing the "interest rate" phrase with notional: the notional NEAR family is headed by instrument nouns (swap at 20/35, credit default swap at 15/20, commodity, foreign exchange, callable swap, constant maturity swap) and by the activities phrases, and the only leaves carrying the class-name phrase are ir.interest_rate (the bare context phrase) and ir.near_ir_swap. No standing disposition catches the pair: the loose-anchor census holds no leaf of this form — notional is a prose-bearing derivative term and the class leg is the class's own name as a token chain, so the pair stands outside the loose-anchor class entire (the carve-back's ground, confirmed on the census's own boundary) — and the FP/FN census carried the reverse direction (notional NEAR(20) "interest rate") only as a missed-form stem over the 44 sole-missed cells, where it fired zero times.

## Price

| form | hits | ACTIVE_YE | EXITED_YE | INACTIVE | FP share |
|---|---|---|---|---|---|
| "interest rate" NEAR(20) notional | 1,381 | 1,142 | 81 | 158 | .173 |
| "interest rate" NEAR(35) notional | 1,498 | 1,228 | 90 | 180 | .180 |

Width 20 is the operating point: widening to 35 adds 86 ACTIVE hits and 39 non-ACTIVE, and the FP share rises. The pair's geometry explains the price — on ACTIVE cells the minimal gap between the class-name phrase and a notional occurrence has median 5 tokens (a proximal pair on the evidence side), while the long-gap mass sits in the INACTIVE hits (all-hit median gap 11, 44.2% beyond 15), where "interest rate" and "notional" co-occur at distance in risk-factor and debt prose. The width is therefore not buying ACTIVE coverage across lists; it is priced as a proximal pair, and no set-conjunction form is needed for it.

## FN profile and sole coverage

The anchor (the class-name phrase) occurs in 476 ACTIVE_YE cells where notional never comes within 35 tokens; every one of those cells is caught by other positive leaves. Against the FP/FN census's positive union (1,724 of 1,768 reachable ACTIVE_YE cells), the pair's unique contribution is zero at both widths, and it catches none of the 44 sole-missed cells — consistent with that set's basis (fragment bodies with no rate-instrument language at all; the pair cannot fire where the class name itself is absent). The FN side of the pair is therefore fully union-compensated, and the pair enters the battery as a precision instrument: it does not move the coverage ceiling, it lowers the FP cost of the mass under it.

## Basis

Gold frame and token cache as in the FP/FN census (7,128 reachable keys; the 442 unreachable keys count as non-hits). Gap measured edge-to-edge between the phrase span and the nearest notional occurrence; NEAR priced at the stated widths on the same convention as the census evaluator, the operand-length difference (at most 2 tokens) immaterial at widths 20/35.
