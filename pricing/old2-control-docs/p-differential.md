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
