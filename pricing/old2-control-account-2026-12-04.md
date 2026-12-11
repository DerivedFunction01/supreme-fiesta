# old2 plausibility control — full-run account (lane 11, Item 3, 2026-12-04)

Instrument: `pricing/old2_control.py` (smoke instrument at 398d2de91,
reused; one fix, §Run). Output of record:
`pricing/old2-control-docs/full.jsonl` (390 records, seed 20261205).
Aggregates re-derived by `pricing/old2-control-docs/analyze_full.py`;
the demotion list, watch list and P differential below are its
verbatim output fragments. Reading form is the smoke's: every firing
split (a) prose frame alone, (b) with an instrument leg, (c) silent.

## Findings

1. **The binding control convicts 52 existence leaves.** Of 580
   cascade-eligible standing leaves, **52 fired on arm A** (the
   no-position control, state-proven zero instruments on 120/120
   docs) in at least one variant — the demotion list in §Demotion.
   They are demoted out of any usage cascade into the
   population/context class. A further 8 leaves firing on arm A are
   already context/population standing and 0 are cascade candidates,
   so no other arm-A firing changes class.
2. **The convictions are policy-frame convictions, as the smoke
   predicted.** Arm A union: pure variant 9 leaves, policy variant
   60 leaves (of 60 union). `gen.derivative` fires on 120/120 arm-A
   docs (both variants); the per-category policy enumeration in the
   policy variant carries nearly the whole list (ir.swap 15/60,
   ir.collar 15/60, ir.floor 15/60, gen.forward 30/60, gen.designated
   24/60 prose-only, gen.hedging_instruments 29/60 prose-only).
3. **Arm C is NOT silent at full scale — new defect, named in
   §Defects (N1).** Lane 03's smoke verdict (arm C the only fully
   silent arm) does not survive scale: 2 leaves fire, in 20/40 docs.
4. **Arm P discriminates.** 24 leaves are silent on arm A but fire
   on the positive control of their own class (ir 6, fx 6, cp 2,
   eq 6, gen 4) — the discriminator candidates in §P differential;
   16 of the 24 are precision-track.
5. **Arm M is carried under lane 03's corrected naming** (§Arms):
   exposure+mitigation-evidence prose with zero instruments, not
   focus-scoped exposure. Its 63-leaf union fires do not demote.

## Run

Full counts as specified, no halving (measured ~0.55 s/doc in the
pilot): A 120 (60 pure / 60 policy), B 120, M 60, C 40, P 50
(10 per class IR/FX/CP/EQ/GEN), seed 20261205 throughout. The CLI's
single `--docs` cannot express differing per-arm counts, so each arm
ran as its own invocation (`--arms X`) at the same seed and the five
outputs were concatenated in arm order into `full.jsonl`; record
shape is identical to `smoke.jsonl`. One instrument fix, documented
here: arm M's loop capped its count at the five Noise Only archetype
indices (smoke behaviour); it now cycles the indices, which is the
only way the specified 60 M docs can be expressed. No other
instrument change; no EFTS/SEC fetch anywhere.

## Arms

- **A — no-position financial prose (binding).** As smoke: all-zero
  archetype, instruments == [] on 120/120, fresh exposure counts
  all-zero 120/120. Claims the instrument half strictly; GEN
  exposure half fails by generator design (defect D2).
- **B — USER archetypes as generated.** 120 docs, 7–26 instruments
  per doc by JSON count distribution, generator-stated positions.
  Carries positions, so B firings never demote.
- **M — Noise Only family, corrected naming (lane 03 input).**
  All 60 records carry MitigationEvidence, so M docs fail the
  generator's own is_noise_only predicate, and exposure_map reads
  True well beyond any focus class (IR 60/60, GEN 60/60, FX 53/60,
  CP 39/60, EQ 27/60). Carried as **exposure+mitigation-evidence
  prose with zero instruments** (60/60), never as focus-scoped
  exposure and never as position-free.
- **C — non-financial noise (weak arm).** State-clean on every leg
  (40/40), but see defect N1 on its firing.
- **P — positive control.** Exactly one instrument of the named
  category on 50/50, exposure_map True for that category only
  50/50. State record is the proof; the JSON derivatives count is
  not (defect D5, corrected form).

## Proof summary (per arm, from generator state)

| arm | n | words | instruments == 0 | fresh counts all 0 | exposure_map all False | json derivatives == 0 | mitigation all "none" |
|---|---|---|---|---|---|---|---|
| A | 120 | 40–221 | 120/120 | 120/120 | 0/120 — GEN True 120/120 (D2) | 120/120 | 0/120 — GEN "unknown" follows D2 |
| B | 120 | 165–2165 | 0/120 | 0/120 | 0/120 (IR 119, FX 118, CP 92, EQ 84, GEN 120 True) | 2/120 | 0/120 |
| M | 60 | 93–435 | 60/60 | 0/60 (exposures by construction) | 0/60 (IR 60, GEN 60, FX 53, CP 39, EQ 27 True) | 60/60 | 0/60; MitigationEvidence 60/60 |
| C | 40 | 52–58 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 |
| P | 50 | 46–391 | 0/50 (exactly 1 each) | 0/50 | 0/50 — True for the instrument's category only, 50/50 | 14/50 (D5) | 0/50 |

Per-doc firing means: A 7.0 (3.9 prose-only / 3.2 with-instrument),
B 28.3 (16.8 / 11.5), M 11.4 (5.8 / 5.6), C 0.5 (0.2 / 0.2),
P 8.5 (4.2 / 4.3). Arm A per variant: pure mean 3.0 fired/doc
(40–65 words), policy mean 11.0 (42–221 words).

## Three-way split

Arm A pooled — the binding read (609 standing leaves:
24 prose-only, 36 with-instrument-leg, 549 silent), per tier
(track × class):

| tier | total | (a) prose-only | (b) with-instr | (c) silent |
|---|---|---|---|---|
| precision cp | 29 | 1 | 1 | 27 |
| precision cr | 83 | 1 | 0 | 82 |
| precision crypto | 16 | 0 | 0 | 16 |
| precision eq | 63 | 0 | 4 | 59 |
| precision fx | 46 | 3 | 5 | 38 |
| precision gen | 51 | 9 | 5 | 37 |
| precision ir | 97 | 2 | 9 | 86 |
| recall cp | 98 | 2 | 1 | 95 |
| recall cr | 11 | 0 | 0 | 11 |
| recall eq | 15 | 0 | 2 | 13 |
| recall fx | 9 | 0 | 0 | 9 |
| recall gen | 53 | 3 | 3 | 47 |
| recall ir | 38 | 3 | 6 | 29 |

Arm A by form: phrase 11 (a) / 12 (b) / 198 (c) of 221; NEAR
7 / 14 / 341 of 362; term 6 / 10 / 10 of 26 — the term form is the
weakest discriminator on the control (16 of 26 term leaves fire).
Arm A by cascade standing: cascade-eligible 16 / 36 / 528 of 580;
cascade candidate 0 / 0 / 11; context/population 8 / 0 / 10 of 18.

Other arms, totals (a)/(b)/(c) of 609: B 74 / 92 / 443;
M 20 / 43 / 546; C 1 / 1 / 607; P 34 / 41 / 534. Per-tier tables
for every arm are in `analyze_full.py`'s output (track × class,
form, and cascade groupings for A/B/M).

## Demotion list

Every cascade-eligible leaf that fired on arm A in either variant —
**52 leaves** — demoted out of any usage cascade into the
population/context class. Rate is docs fired / docs in the variant;
(a)/(b) split the fired docs by leg.

- `cp.commodity_derivative` [precision/cp] arm-A: policy 1/60 (a:0 b:1) — query: `"commodity derivative"`
- `cp.near_comm_designated` [recall/cp] arm-A: policy 11/60 (a:11 b:0) — query: `commodity NEAR(20) designated`
- `cp.near_comm_fv` [recall/cp] arm-A: policy 2/60 (a:2 b:0) — query: `commodity NEAR(20) "fair value"`
- `cp.near_deriv_comm` [recall/cp] arm-A: policy 2/60 (a:0 b:2) — query: `derivative NEAR(15) commodity`
- `eq.equity_derivative` [recall/eq] arm-A: policy 1/60 (a:0 b:1) — query: `"equity derivative"`
- `eq.equity_swap` [recall/eq] arm-A: policy 2/60 (a:0 b:2) — query: `"equity swap"`
- `eq.near_equity_forward` [precision/eq] arm-A: policy 2/60 (a:0 b:2) — query: `equity NEAR(15) forward`
- `eq.near_equity_swap` [precision/eq] arm-A: policy 3/60 (a:0 b:3) — query: `equity NEAR(15) swap`
- `eq.nt_equity_forward` [precision/eq] arm-A: policy 1/60 (a:0 b:1) — query: `equity NEAR(10) forward`
- `eq.nt_equity_swap` [precision/eq] arm-A: policy 3/60 (a:0 b:3) — query: `equity NEAR(10) swap`
- `fx.currency_forward` [precision/fx] arm-A: policy 2/60 (a:0 b:2) — query: `"currency forward"`
- `fx.currency_option` [precision/fx] arm-A: policy 2/60 (a:0 b:2) — query: `"currency option"`
- `fx.currency_swap` [precision/fx] arm-A: policy 4/60 (a:0 b:4) — query: `"currency swap"`
- `fx.near_currency_forward` [precision/fx] arm-A: policy 11/60 (a:0 b:11) — query: `currency NEAR(15) forward`
- `fx.near_currency_swap` [precision/fx] arm-A: policy 5/60 (a:0 b:5) — query: `currency NEAR(15) swap`
- `gen.cash_flow_hedge` [recall/gen] arm-A: policy 2/60 (a:2 b:0) — query: `"cash flow hedge"`
- `gen.dedesignation` [precision/gen] arm-A: policy 1/60 (a:1 b:0) — query: `dedesignation`
- `gen.deriv_contracts` [recall/gen] arm-A: policy 2/60 (a:0 b:2) — query: `"derivative contracts"`
- `gen.deriv_instruments` [recall/gen] arm-A: pure 4/60 (a:0 b:4); policy 2/60 (a:0 b:2) — query: `"derivative instruments"`
- `gen.derivative` [precision/gen] arm-A: pure 60/60 (a:0 b:60); policy 60/60 (a:0 b:60) — query: `derivative OR derivatives`
- `gen.designated` [precision/gen] arm-A: policy 24/60 (a:24 b:0) — query: `designated`
- `gen.forward` [precision/gen] arm-A: policy 30/60 (a:0 b:30) — query: `forward OR forwards`
- `gen.futures` [precision/gen] arm-A: policy 11/60 (a:0 b:11) — query: `future OR futures`
- `gen.hedge` [precision/gen] arm-A: pure 7/60 (a:7 b:0); policy 47/60 (a:47 b:0) — query: `hedge OR hedges`
- `gen.hedge_accounting` [precision/gen] arm-A: policy 11/60 (a:11 b:0) — query: `"hedge accounting"`
- `gen.hedging` [precision/gen] arm-A: pure 16/60 (a:16 b:0); policy 48/60 (a:48 b:0) — query: `hedging`
- `gen.hedging_instruments` [recall/gen] arm-A: policy 29/60 (a:29 b:0) — query: `"hedging instruments"`
- `gen.no_longer_designated` [precision/gen] arm-A: policy 2/60 (a:2 b:0) — query: `"no longer designated"`
- `gen.nu_deferred_hedging` [precision/gen] arm-A: policy 1/60 (a:1 b:0) — query: `deferred NEAR(10) hedging`
- `gen.nu_hedging_activities` [precision/gen] arm-A: pure 4/60 (a:4 b:0); policy 3/60 (a:3 b:0) — query: `hedging NEAR(6) activities`
- `gen.nu_not_derivatives` [precision/gen] arm-A: pure 26/60 (a:0 b:26); policy 27/60 (a:0 b:27) — query: `not NEAR(10) derivatives`
- `gen.option` [precision/gen] arm-A: policy 19/60 (a:0 b:19) — query: `option OR options`
- `gen.tail_derivative_activities` [recall/gen] arm-A: pure 3/60 (a:0 b:3); policy 5/60 (a:0 b:5) — query: `"derivative activities"`
- `ir.cand_cap_designated_w20` [precision/ir] arm-A: policy 5/60 (a:0 b:5) — query: `cap NEAR(20) designated`
- `ir.cand_lock_swap_w20` [precision/ir] arm-A: policy 1/60 (a:0 b:1) — query: `lock NEAR(20) swap`
- `ir.cand_rate_lock_w10` [precision/ir] arm-A: policy 3/60 (a:3 b:0) — query: `rate NEAR(10) lock`
- `ir.cap` [precision/ir] arm-A: policy 11/60 (a:0 b:11) — query: `cap OR caps`
- `ir.collar` [precision/ir] arm-A: policy 15/60 (a:0 b:15) — query: `collar OR collars`
- `ir.floor` [precision/ir] arm-A: policy 15/60 (a:0 b:15) — query: `floor OR floors`
- `ir.ircollar` [recall/ir] arm-A: policy 1/60 (a:0 b:1) — query: `"interest rate collar"`
- `ir.irfloor` [recall/ir] arm-A: policy 2/60 (a:0 b:2) — query: `"interest rate floor"`
- `ir.lock_agreements` [recall/ir] arm-A: policy 2/60 (a:2 b:0) — query: `"lock agreements"`
- `ir.nd_swap_near35_designated` [precision/ir] arm-A: policy 3/60 (a:0 b:3) — query: `swap NEAR(35) designated`
- `ir.nd_swap_near35_fv` [precision/ir] arm-A: policy 1/60 (a:0 b:1) — query: `swap NEAR(35) "fair value"`
- `ir.near_swap_designated` [recall/ir] arm-A: policy 3/60 (a:0 b:3) — query: `swap NEAR(20) designated`
- `ir.near_swap_fv` [recall/ir] arm-A: policy 1/60 (a:0 b:1) — query: `swap NEAR(20) "fair value"`
- `ir.rate_lock` [recall/ir] arm-A: policy 3/60 (a:3 b:0) — query: `"rate lock"`
- `ir.rate_lock_nd_fv` [recall/ir] arm-A: policy 1/60 (a:1 b:0) — query: `"rate lock" AND "fair value" AND lock NEAR(20) value`
- `ir.swap` [precision/ir] arm-A: policy 15/60 (a:0 b:15) — query: `swap OR swaps`
- `ir.swap_agreements` [recall/ir] arm-A: policy 2/60 (a:0 b:2) — query: `"swap agreements"`
- `ir.swaption` [precision/ir] arm-A: policy 9/60 (a:0 b:9) — query: `swaption OR swaptions`
- `ir.tail_swaption` [recall/ir] arm-A: policy 9/60 (a:0 b:9) — query: `swaption`

## Watch list (no demotion)

Leaves firing only on arm B or arm M — **108 leaves**. These do NOT
demote: arm B carries generator-stated positions and arm M carries
exposures (and mitigation evidence), so neither is the no-position
control. Reported for the owning lanes' attention:

- `cp.aluminum_near_contracts` [recall/cp, cascade-eligible] B 1/120 — query: `aluminum NEAR(15) contracts`
- `cp.aluminum_near_options` [recall/cp, cascade-eligible] B 1/120 — query: `aluminum NEAR(15) options`
- `cp.aluminum_near_swaps` [recall/cp, cascade-eligible] B 1/120 — query: `aluminum NEAR(15) swaps`
- `cp.coffee_near_swaps` [recall/cp, cascade-eligible] B 1/120 — query: `coffee NEAR(15) swaps`
- `cp.com_aluminum` [precision/cp, cascade-eligible] B 4/120 — query: `"aluminum"`
- `cp.com_coffee` [precision/cp, cascade-eligible] B 3/120 — query: `"coffee"`
- `cp.com_copper` [precision/cp, cascade-eligible] B 2/120 — query: `"copper"`
- `cp.com_corn` [precision/cp, cascade-eligible] B 1/120 — query: `"corn"`
- `cp.com_crude_oil` [precision/cp, cascade-eligible] B 6/120 — query: `"crude oil"`
- `cp.com_electricity` [precision/cp, cascade-eligible] B 11/120 — query: `"electricity"`
- `cp.com_gasoline` [precision/cp, cascade-eligible] B 9/120 — query: `"gasoline"`
- `cp.com_natural_gas` [precision/cp, cascade-eligible] B 2/120 — query: `"natural gas"`
- `cp.com_soybeans` [precision/cp, cascade-eligible] B 1/120 — query: `"soybeans"`
- `cp.commodity_price_risk` [precision/cp, context/population] B 66/120 — query: `"commodity price risk"`
- `cp.copper_near_futures` [recall/cp, cascade-eligible] B 1/120 — query: `copper NEAR(15) futures`
- `cp.copper_near_swaps` [recall/cp, cascade-eligible] B 1/120 — query: `copper NEAR(15) swaps`
- `cp.corn_near_options` [recall/cp, cascade-eligible] B 1/120 — query: `corn NEAR(15) options`
- `cp.crude_oil_near_contracts` [recall/cp, cascade-eligible] B 1/120 — query: `"crude oil" AND oil NEAR(15) contracts`
- `cp.crude_oil_near_futures` [recall/cp, cascade-eligible] B 1/120 — query: `"crude oil" AND oil NEAR(15) futures`
- `cp.gasoline_near_contracts` [recall/cp, cascade-eligible] B 1/120 — query: `gasoline NEAR(15) contracts`
- `cp.gasoline_near_forwards` [recall/cp, cascade-eligible] B 1/120 — query: `gasoline NEAR(15) forwards`
- `cp.gasoline_near_futures` [recall/cp, cascade-eligible] B 1/120 — query: `gasoline NEAR(15) futures`
- `cp.natural_gas_near_futures` [recall/cp, cascade-eligible] B 1/120 — query: `"natural gas" AND gas NEAR(15) futures`
- `cp.near_comm_contract` [recall/cp, cascade-eligible] B 3/120, M 2/60 — query: `commodity NEAR(10) contract`
- `cp.near_comm_notional` [recall/cp, cascade-eligible] B 11/120 — query: `commodity NEAR(20) notional`
- `eq.black_scholes` [precision/eq, cascade-eligible] B 5/120, M 1/60 — query: `"black scholes"`
- `eq.equity_derivatives` [recall/eq, cascade-eligible] B 7/120 — query: `"equity derivatives"`
- `eq.equity_forward` [recall/eq, cascade-eligible] B 3/120, M 3/60 — query: `"equity forward"`
- `eq.gq_index_bare_near` [precision/eq, cascade-eligible] B 2/120 — query: `stock NEAR(15) index`
- `eq.gq_index_near_deriv` [precision/eq, cascade-eligible] B 4/120 — query: `index NEAR(20) derivative`
- `eq.monte_carlo` [recall/eq, cascade-eligible] B 6/120, M 1/60 — query: `"monte carlo"`
- `eq.near_equity_contract` [precision/eq, cascade-eligible] B 16/120, M 5/60 — query: `equity NEAR(15) contract`
- `eq.near_warrant_deriv` [recall/eq, cascade-eligible] B 1/120 — query: `warrant NEAR(20) derivative`
- `eq.nt_black_scholes` [precision/eq, cascade-eligible] B 5/120, M 1/60 — query: `black NEAR(5) scholes`
- `eq.nt_forward_purchase` [precision/eq, cascade-eligible] B 1/120, M 1/60 — query: `forward NEAR(15) purchase`
- `eq.nt_index_derivative` [precision/eq, cascade-eligible] B 4/120 — query: `index NEAR(20) derivative`
- `eq.stock_options` [recall/eq, cascade-eligible] B 46/120, M 5/60 — query: `"stock options"`
- `eq.warrants_outstanding` [recall/eq, cascade-eligible] B 3/120, M 2/60 — query: `"warrants outstanding"`
- `fx.cross_currency` [precision/fx, cascade-eligible] B 2/120 — query: `"cross currency swap"`
- `fx.cur_australian_dollar` [precision/fx, cascade-eligible] B 14/120 — query: `"Australian dollar"`
- `fx.cur_brazilian_real` [precision/fx, cascade-eligible] B 10/120 — query: `"Brazilian real"`
- `fx.cur_canadian_dollar` [precision/fx, cascade-eligible] B 11/120 — query: `"Canadian dollar"`
- `fx.cur_chinese_yuan` [precision/fx, cascade-eligible] B 14/120 — query: `"Chinese yuan"`
- `fx.cur_euro` [precision/fx, cascade-eligible] B 20/120 — query: `"euro"`
- `fx.cur_indian_rupee` [precision/fx, cascade-eligible] B 10/120 — query: `"Indian rupee"`
- `fx.cur_japanese_yen` [precision/fx, cascade-eligible] B 16/120 — query: `"Japanese yen"`
- `fx.cur_korean_won` [precision/fx, cascade-eligible] B 10/120 — query: `"Korean won"`
- `fx.cur_mexican_peso` [precision/fx, cascade-eligible] B 10/120 — query: `"Mexican peso"`
- `fx.cur_swiss_franc` [precision/fx, cascade-eligible] B 10/120 — query: `"Swiss franc"`
- `fx.currency_swaps` [recall/fx, cascade-eligible] B 1/120 — query: `"currency swaps"`
- `fx.fc_derivatives` [recall/fx, cascade-eligible] B 11/120 — query: `"foreign currency derivatives"`
- `fx.fc_risk` [precision/fx, context/population] B 108/120 — query: `"foreign currency risk"`
- `fx.fx_forward` [precision/fx, cascade-eligible] B 1/120 — query: `"foreign exchange forward"`
- `fx.near_currency_contract` [precision/fx, cascade-eligible] B 16/120, M 3/60 — query: `currency NEAR(15) contract`
- `fx.near_fx_notional` [precision/fx, cascade-eligible] B 15/120 — query: `"foreign exchange" NEAR(20) notional`
- `gen.accum_oci` [precision/gen, cascade-eligible] B 58/120, M 4/60 — query: `"accumulated other comprehensive income"`
- `gen.cash_flow_hedges` [recall/gen, cascade-eligible] B 34/120, M 2/60 — query: `"cash flow hedges"`
- `gen.deriv_fin_instruments` [recall/gen, cascade-eligible] B 120/120 — query: `"derivative financial instruments"`
- `gen.designated_hedging_instr` [recall/gen, cascade-eligible] B 6/120 — query: `"designated as hedging instruments"`
- `gen.not_designated_hedging_instr` [recall/gen, cascade-eligible] B 2/120 — query: `"not designated as hedging instruments"`
- `gen.notional` [precision/gen, cascade-eligible] B 114/120 — query: `notional`
- `gen.nu_respectively_notional` [precision/gen, cascade-eligible] B 32/120 — query: `respectively NEAR(15) notional`
- `gen.nu_zero_notional_first` [precision/gen, cascade-eligible] B 2/120 — query: `zero NEAR(5) notional`
- `gen.nu_zero_notional_last` [precision/gen, cascade-eligible] B 2/120 — query: `zero NEAR(12) notional`
- `gen.zero_not_0` [precision/gen, cascade-eligible] B 80/120 — query: `0 NEAR(10) notional`
- `gen.zero_not_none` [precision/gen, cascade-eligible] B 1/120 — query: `none NEAR(10) notional`
- `ir.cand_basis_swap_w10` [precision/ir, cascade-eligible] B 2/120 — query: `basis NEAR(10) swap`
- `ir.cand_cap_notional_w20` [precision/ir, cascade-eligible] B 16/120 — query: `cap NEAR(20) notional`
- `ir.cand_floor_notional_w20` [precision/ir, cascade-eligible] B 13/120 — query: `floor NEAR(20) notional`
- `ir.cand_forward_agreement_w6` [precision/ir, cascade-eligible] B 11/120, M 2/60 — query: `forward NEAR(6) agreement`
- `ir.cand_lock_notional_w20` [precision/ir, cascade-eligible] B 16/120 — query: `lock NEAR(20) notional`
- `ir.cand_risk_notional_w20` [precision/ir, cascade-eligible] B 11/120 — query: `risk NEAR(20) notional`
- `ir.cand_swaption_notional_w20` [precision/ir, cascade-eligible] B 12/120 — query: `swaption NEAR(20) notional`
- `ir.cand_swaptions_notional_w20` [precision/ir, cascade-eligible] B 7/120 — query: `swaptions NEAR(20) notional`
- `ir.interest_rate_lock` [recall/ir, cascade-eligible] B 7/120, M 1/60 — query: `"interest rate lock"`
- `ir.interest_rate_lock_commitment` [recall/ir, cascade-eligible] B 1/120 — query: `"interest rate lock commitment"`
- `ir.interest_rate_locks` [recall/ir, cascade-eligible] B 3/120 — query: `"interest rate locks"`
- `ir.ir_contracts` [precision/ir, cascade-eligible] B 7/120 — query: `"interest rate contracts"`
- `ir.ir_futures` [precision/ir, cascade-eligible] B 4/120 — query: `"interest rate futures"`
- `ir.ircap` [recall/ir, cascade-eligible] B 9/120, M 1/60 — query: `"interest rate cap"`
- `ir.irfloors` [recall/ir, cascade-eligible] B 4/120 — query: `"interest rate floors"`
- `ir.irs` [recall/ir, cascade-eligible] B 7/120, M 2/60 — query: `"interest rate swap"`
- `ir.irs_pl` [recall/ir, cascade-eligible] B 4/120 — query: `"interest rate swaps"`
- `ir.lock_agreement` [recall/ir, cascade-eligible] B 4/120, M 2/60 — query: `"lock agreement"`
- `ir.lock_nd_fv` [recall/ir, cascade-eligible] B 6/120 — query: `"interest rate lock" AND "fair value" AND lock NEAR(20) value`
- `ir.lock_nd_notional` [recall/ir, cascade-eligible] B 5/120 — query: `"interest rate lock" AND lock NEAR(20) notional`
- `ir.nd_swap_near35_notional` [precision/ir, cascade-eligible] B 12/120 — query: `swap NEAR(35) notional`
- `ir.nd_swap_near35_outstanding` [precision/ir, cascade-eligible] B 8/120, M 1/60 — query: `swap NEAR(35) outstanding`
- `ir.near_ir_swap` [recall/ir, cascade-eligible] B 7/120, M 2/60 — query: `"interest rate" NEAR(6) swap`
- `ir.near_swap_notional` [recall/ir, cascade-eligible] B 10/120 — query: `swap NEAR(20) notional`
- `ir.near_swap_outstanding` [recall/ir, cascade-eligible] B 5/120 — query: `swap NEAR(20) outstanding`
- `ir.nu_zero_swaps` [precision/ir, cascade-eligible] B 6/120 — query: `0 NEAR(10) swaps`
- `ir.rate_lock_nd_notional` [recall/ir, cascade-eligible] B 11/120 — query: `"rate lock" AND lock NEAR(20) notional`
- `ir.rate_locks` [recall/ir, cascade-eligible] B 4/120 — query: `"rate locks"`
- `ir.swap_agreement` [precision/ir, cascade-eligible] B 1/120, M 2/60 — query: `"swap agreement"`
- `ir.tail_swaptions` [recall/ir, cascade-eligible] B 10/120 — query: `swaptions`
- `t08.n1_cp_futures_open` [precision/cp, cascade-eligible] B 3/120 — query: `"commodity" AND futures NEAR(15) outstanding`
- `t08.n1_cp_loc_recognized` [precision/cp, cascade-eligible] B 1/120 — query: `"commodity" AND recognized NEAR(10) balance`
- `t08.n1_cp_notional` [precision/cp, cascade-eligible] B 7/120 — query: `"commodity" AND futures NEAR(20) notional`
- `t08.n1_cp_swap_notional` [precision/cp, cascade-eligible] B 9/120 — query: `"commodity" AND swap NEAR(20) notional`
- `t08.n1_eq_notional` [precision/eq, cascade-eligible] B 7/120 — query: `"warrant" AND derivative NEAR(20) notional`
- `t08.n1_fx_loc_recognized` [precision/fx, cascade-eligible] B 1/120 — query: `"foreign exchange" AND recognized NEAR(10) balance`
- `t08.n1_fx_notional` [precision/fx, cascade-eligible] B 49/120 — query: `"foreign exchange" AND derivative NEAR(20) notional`
- `t08.n1_ir_loc_recognized` [precision/ir, cascade-eligible] B 1/120 — query: `"interest rate swap" AND recognized NEAR(10) balance`
- `t08.n1_ir_notional` [precision/ir, cascade-eligible] B 5/120 — query: `"interest rate swap" AND swap NEAR(20) notional`
- `term.t1.fx_currency_matured` [precision/fx, cascade candidate] B 2/120 — query: `currency NEAR(15) matured`
- `term.t1.fx_forward_settled` [precision/fx, cascade candidate] B 1/120 — query: `forward NEAR(10) settled`
- `term.t1.ir_swap_december` [precision/ir, context/population] B 5/120, M 1/60 — query: `swap NEAR(20) december`

## Arm P differential

Leaves silent on arm A but firing on the positive control of their
own class are the discriminator candidates: **24** in total
(ir 6, fx 6, cp 2, eq 6, gen 4; cr and crypto have no
positive-control docs — the generator's categories are
IR/FX/CP/EQ/GEN — so their differential is undefined, not zero).

- ir: 6 discriminator candidates (3 precision-track, 3 recall-track) of 27 leaves firing on P/IR.
- fx: 6 discriminator candidates (6 precision-track, 0 recall-track) of 29 leaves firing on P/FX.
- cp: 2 discriminator candidates (1 precision-track, 1 recall-track) of 31 leaves firing on P/CP.
- eq: 6 discriminator candidates (4 precision-track, 2 recall-track) of 35 leaves firing on P/EQ.
- gen: 4 discriminator candidates (2 precision-track, 2 recall-track) of 24 leaves firing on P/GEN.
- cr: no positive-control docs for this class — differential undefined.
- crypto: no positive-control docs for this class — differential undefined.

Precision-track discriminator candidates:

- `ir.cand_floor_notional_w20` [precision/ir, cascade-eligible] P/IR 1/10 — query: `floor NEAR(20) notional`
- `ir.cand_forward_agreement_w6` [precision/ir, cascade-eligible] P/IR 2/10 — query: `forward NEAR(6) agreement`
- `ir.cand_lock_notional_w20` [precision/ir, cascade-eligible] P/IR 1/10 — query: `lock NEAR(20) notional`
- `fx.cur_australian_dollar` [precision/fx, cascade-eligible] P/FX 2/10 — query: `"Australian dollar"`
- `fx.cur_japanese_yen` [precision/fx, cascade-eligible] P/FX 1/10 — query: `"Japanese yen"`
- `fx.cur_swiss_franc` [precision/fx, cascade-eligible] P/FX 1/10 — query: `"Swiss franc"`
- `fx.fc_risk` [precision/fx, context/population] P/FX 10/10 — query: `"foreign currency risk"`
- `fx.near_currency_contract` [precision/fx, cascade-eligible] P/FX 2/10 — query: `currency NEAR(15) contract`
- `t08.n1_fx_notional` [precision/fx, cascade-eligible] P/FX 1/10 — query: `"foreign exchange" AND derivative NEAR(20) notional`
- `cp.commodity_price_risk` [precision/cp, context/population] P/CP 10/10 — query: `"commodity price risk"`
- `eq.black_scholes` [precision/eq, cascade-eligible] P/EQ 1/10 — query: `"black scholes"`
- `eq.gq_conv_option_any_near` [precision/eq, cascade-eligible] P/EQ 1/10 — query: `conversion NEAR(15) option`
- `eq.near_equity_contract` [precision/eq, cascade-eligible] P/EQ 1/10 — query: `equity NEAR(15) contract`
- `eq.nt_black_scholes` [precision/eq, cascade-eligible] P/EQ 1/10 — query: `black NEAR(5) scholes`
- `gen.notional` [precision/gen, cascade-eligible] P/GEN 4/10 — query: `notional`
- `gen.zero_not_0` [precision/gen, cascade-eligible] P/GEN 3/10 — query: `0 NEAR(10) notional`

## Defects — carried from the smoke, unchanged, and how each bounds this run

- **D1 (was smoke 2) — GEN exposure half on arm A.** The policy
  layer manufactures a GEN ExposureEvidence whenever a policy object
  exists: arm A's exposure_map reads GEN True on 120/120 docs and
  its mitigation GEN reads "unknown". Bound: arm A claims the
  instrument half strictly (clean 120/120) and the IR/FX/CP/EQ
  exposure halves; no GEN exposure claim is made from arm A.
- **D2 (was smoke, arm A thin prose) — thin prose bound.** The pure
  variant is 40–65 words (mean 49) against the policy variant's
  42–221 (mean 152); its union is 9 leaves against the policy
  variant's 60. Bound: arm A's convictions are policy-frame
  convictions; a leaf silent on arm A is silent on thin + policy
  prose, not on the full financial-prose surface.
- **D3 (was smoke 1) — LFS names.xlsx seam.** The generator still
  runs from `pricing/old2-control-docs/run-cwd/` with the minimal
  synthetic names.xlsx and the locally authored
  non_financial_noise.parquet. Bound: company names are synthetic
  (12 names) and arm C's texts are the 5 locally authored texts
  recycled — which is the direct cause of new defect N1.
- **D4 (was smoke 3) — broken simple-notional factory.**
  `generate_simple_notional_sentence_scenario` still constructs
  IRInstrument with a duplicate category keyword; arm P still uses
  the lane-03-authorized deepcopy-and-set replication through
  ScenarioBuilder. Lane 03 confirmed the defect from source.
  Bound: arm P's construction is a replication of the factory's
  intent, state-verified per record (exactly 1 instrument, 50/50).
- **D5 (was smoke 4) — arm P JSON under-report, CORRECTED
  (lane 03 input).** The JSON derivatives count is unreliable in
  BOTH directions, not only under-reporting. Re-derived from
  smoke.jsonl: count 0 on 3/8 records, exact (1) on 4/8, and 2
  (over-report of a single instrument) on 1/8 — unreliable on half
  the smoke records. The full run reproduces the class: against a
  state-proven exactly-one instrument on 50/50 records, the JSON
  count reads 0 on 14, exact 1 on 22, and 2 on 14 — unreliable on
  28/50. Bound: no reading in this account rests on the JSON
  derivatives count for arm P (or, by extension, arm B's
  distribution in the proof table, which is reported as the JSON's
  face only); the state record is the proof.

## Defects — new at full scale (named, not filtered)

- **N1 — arm C is not silent.** Two leaves fire on the
  non-financial arm: `cp.com_coal` (prose-only) and `ir.floor`
  (instrument leg on the ordinary word "floor"), together in
  20/40 arm-C docs. The cause is on the face of D3: the noise
  cache holds 5 locally authored texts, recycled across 40 docs,
  and those texts carry "coal" and "floor" in ordinary senses.
  Bound: arm C at this scale is a 5-text cache, not a
  non-financial population; its two firings convict nothing about
  the leaves (both are absent from arm A and from the demotion
  list) and the smoke's "arm C fully silent" statement is
  superseded for the full run.
- **N2 — document text files are not run-scoped.** doc_ids are
  per-invocation counters (a-pure-01, …), so the full run's texts
  under `pricing/old2-control-docs/texts/` supersede the smoke's
  texts for every shared doc_id; smoke.jsonl's fired lists stand,
  but its text files for shared ids no longer correspond. Bound:
  text-level re-checks of the smoke must be re-derived from
  smoke.jsonl, not from the texts directory. The full run's own
  texts correspond to full.jsonl entire.

## Lane 03 validation inputs carried

The construction validates (lane 03, independent): arm A claims the
instrument half strictly and correctly; defect D4 confirmed from
source; defect D5 corrected as above; arm M renamed as above. This
account carries all four in the forms lane 03 stated them.
