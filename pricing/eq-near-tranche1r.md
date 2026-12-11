# EQ NEAR tranche 1R — anchored re-runs of the unmarked forms (owner anchor rule, SPEC §7, 2026-11-30)

Tranche 1's audit (`pricing/eq-near-tranche1.md`) unmarked two completed forms as generic searches — no anchored term — and struck their survivor staging. This tranche re-runs both families in anchored form (every form carries an instrument noun, a class/underlying term, "derivative(s)", a hedging form, or "notional"). It also carries the anchored corrections for tranche 2's generic leaves, named before that tranche prices, so no generic count prices at this seat.

## The ASR family (replacing unmarked `accelerated NEAR repurchase @10`)

| Form | Anchor | What it spots |
|---|---|---|
| forward NEAR repurchase @15 | forward (instrument noun) | the ASR's forward leg and own-share forward repurchases |
| option NEAR repurchase @15 | option (instrument noun) | ASR structures stated through their option leg |
| accelerated NEAR derivative @20 | derivative | ASRs the filing itself classes as derivative transactions |

## The conversion-option family (replacing unmarked `conversion NEAR liability @10`)

| Form | Anchor | What it spots |
|---|---|---|
| conversion NEAR option @10 | option (instrument noun) | the conversion option itself — the R-B7 complex's instrument |
| option NEAR liability @10 | option | conversion-option liabilities in liability wording |

## Tranche 2 leaf corrections (named before pricing; the generic leaves do not price)

- `conv_liability` ("conversion liability") — generic as written; covered by tranche 2's anchored `conversion_option_liability` and this tranche's forms. Dropped.
- `bifurcated_conv` ("bifurcated conversion") and `bifurcation` ("bifurcation") — generic as written; the family's anchored forms are tranche 1's `bifurcated NEAR derivative @10` (stands, anchored on "derivative") and the conversion-option forms above. The leaf counts, when they return, stand as raw populations only.
- `asr` ("accelerated share repurchase") and `accelerated_repurchase` ("accelerated repurchase") — the ASR leaves carry no anchor token strictly read; their counts stand as raw populations, and the family's priced forms are this tranche's anchored set.
- Tranche 2's remaining leaves anchor as written (option / warrant / call — instrument nouns; equity / stock / index — class and underlying terms) and price normally. Margin-loan leaves remain excluded under lane 13's verdict.

Disposition on return: the anchored forms price keep / spotter / context / drop in the anchor form and stage survivors at lane 13, replacing the struck staging.
