# Saturation test, corpus leg — pass 1

## Findings

1. **No saturation in the named cases.** In every ir and fx cell with bodies held, the single most common instrument construction covers effectively every ACTIVE body (top-1 share 0.93-1.0), but the mass does not concentrate there: the top-5 constructions cover each body ~4.2-4.8 times over and the top-20 ~7-11 times over (shares are coverage-with-overlap: summed body counts of the top-k constructions over bodies held). An ACTIVE body is evidenced by many constructions at once — the distribution is broad, with 19-25 distinct constructions firing per ir/fx cell and a long tail (tail bands in the data file). Saturation — a handful of constructions carrying the class — does not hold on the corpus leg.
2. **The contrast classes are thinner, not more saturated.** cp/cr/eq cells hold fewer ACTIVE bodies (2-10 per cell outside pre-2001 cp) over 5-16 distinct constructions; their top-5 coverage (~2.5-4.3x) is lower than ir/fx's — the classes differ in evidence density, not in concentration shape.
3. **Zero-leaf ACTIVE bodies exist and are cp-shaped**: 3 in pre2001/cp (of 44) and 2 in fas133/cp (of 8) are ACTIVE bodies in which NO construction of the class's battery fires — their evidence sits entirely outside the battery, the corpus leg's named coverage residue. All other cells: zero.
4. **fas133/cr emits no cell**: zero ACTIVE cr bodies held in the joined population (the standing degenerate cell), named here as a population fact, not a zero measurement.

## Basis

Population: gold ACTIVE_YE bodies held in the two fixture stores (pre-2001 corrected + post-2001 fixture), per era x class. Constructions = the class's battery leaf ids. Shares: top-k share = (sum of body counts of the k most frequent constructions) / bodies held, so overlap between constructions on one body counts multiply. Run derivative-mining-saturation-20261130T170816Z on local-main, exit 0, instrument wall 22.8 s. Data: mining/saturation-corpus.json (per-cell top-20 constructions with body counts and tail bands). Numbers feed lane 13's coverage curve; construction identities are battery leaf ids.

## Cells

| cell | bodies | zero-leaf | distinct | top-1 | top-5 | top-20 |
|---|---|---|---|---|---|---|
| asu/cp | 2 | 0 | 8 | 1.0 | 3.5 | 5.0 |
| asu/cr | 3 | 0 | 6 | 1.0 | 3.0 | 3.3333 |
| asu/eq | 8 | 0 | 12 | 0.875 | 2.875 | 4.25 |
| asu/fx | 10 | 0 | 19 | 1.0 | 4.7 | 8.6 |
| asu/ir | 13 | 0 | 23 | 1.0 | 4.2308 | 9.0769 |
| fas133/cp | 8 | 2 | 8 | 0.75 | 1.75 | 2.5 |
| fas133/eq | 5 | 0 | 12 | 0.8 | 2.6 | 4.0 |
| fas133/fx | 16 | 0 | 20 | 1.0 | 4.25 | 6.8125 |
| fas133/ir | 21 | 0 | 23 | 1.0 | 4.5238 | 9.8571 |
| fas161/cp | 9 | 0 | 13 | 1.0 | 4.1111 | 6.3333 |
| fas161/cr | 4 | 0 | 9 | 1.0 | 4.25 | 6.0 |
| fas161/eq | 2 | 0 | 5 | 0.5 | 2.5 | 2.5 |
| fas161/fx | 12 | 0 | 19 | 1.0 | 4.0 | 7.0833 |
| fas161/ir | 13 | 0 | 24 | 1.0 | 4.2308 | 10.5385 |
| offsetting/cp | 8 | 0 | 15 | 1.0 | 3.25 | 6.0 |
| offsetting/cr | 2 | 0 | 10 | 1.0 | 3.5 | 6.0 |
| offsetting/eq | 6 | 0 | 16 | 1.0 | 2.8333 | 5.3333 |
| offsetting/fx | 9 | 0 | 19 | 1.0 | 4.7778 | 10.1111 |
| offsetting/ir | 14 | 0 | 25 | 1.0 | 4.2857 | 8.2143 |
| pre2001/cp | 44 | 3 | 14 | 0.9318 | 2.75 | 4.2045 |
| pre2001/cr | 5 | 0 | 5 | 1.0 | 3.6 | 3.6 |
| pre2001/eq | 10 | 0 | 9 | 0.9 | 3.4 | 3.9 |
| pre2001/fx | 30 | 0 | 20 | 1.0 | 4.3 | 7.2333 |
| pre2001/ir | 29 | 0 | 24 | 1.0 | 4.5862 | 9.0 |

fas133/cr: no cell — 0 ACTIVE bodies held.

## Top constructions, named cells (ir / fx)

- asu/fx: fx.near_currency_forward (10), fx.currency (10), fx.foreign_currency (10), fx.foreign_exchange (9), fx.fc_risk (8)
- asu/ir: ir.swap (13), ir.interest_rate (13), ir.irs_pl (11), ir.irs (9), ir.near_ir_swap (9)
- fas133/fx: fx.currency (16), fx.foreign_currency (16), fx.foreign_exchange (16), fx.near_currency_forward (13), fx.fx_contracts (7)
- fas133/ir: ir.swap (21), ir.interest_rate (21), ir.irs (19), ir.near_ir_swap (19), ir.irs_pl (15)
- fas161/fx: fx.currency (12), fx.foreign_currency (12), fx.foreign_exchange (12), fx.fc_risk (7), fx.near_currency_swap (5)
- fas161/ir: ir.interest_rate (13), ir.swap (11), ir.near_ir_swap (11), ir.irs_pl (10), ir.irs (10)
- offsetting/fx: fx.currency (9), fx.foreign_currency (9), fx.near_currency_forward (9), fx.foreign_exchange (9), fx.near_fx_notional (7)
- offsetting/ir: ir.interest_rate (14), ir.swap (13), ir.irs_pl (11), ir.irs (11), ir.near_ir_swap (11)
- pre2001/fx: fx.currency (30), fx.foreign_currency (30), fx.near_currency_forward (26), fx.foreign_exchange (25), fx.near_currency_swap (18)
- pre2001/ir: ir.interest_rate (29), ir.swap (28), ir.irs (26), ir.near_ir_swap (26), ir.irs_pl (24)
