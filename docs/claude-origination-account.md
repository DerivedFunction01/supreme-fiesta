# Claude Origination Account — IR 0.9/0.9

Versioned account of forms originated by this side from its own evidence, priced standalone on the drawn face under the full M-b gate (DEV P >= .9 AND OOS P >= .9 AND ALL TP >= 8). Originated forms are reported when they clear the gate, never adopted by the pricer.

## 2026-12-18 — first origination pass (o-0001 to o-0005)

Source: drawn-face FN set (63 ACTIVE_YE docs, fn_features.json); derivative-bearing sentences extracted to fn-deriv-units-20261218.json. Every form below has anchor + lifecycle absent from cascade-catalog-20261217.json and from all gemini-delta-account-*.md accounts. Full faces in origination-pricing-20261218.json; ledger in origination-ledger.jsonl.

| id | form [lifecycle] | DEV P/R (TP/FP) | OOS P/R (TP/FP) | ALL P/R (TP/FP) | disposition |
|---|---|---|---|---|---|
| o-0001 | forward sales of mortgage-backed securities [use] | 1.0/.0077 (2/0) | 1.0/.0109 (3/0) | 1.0/.0094 (5/0) | priced_not_adopted — fails ALL TP>=8 |
| o-0002 | floating-to-fixed interest rate swap [use] | 1.0/.0270 (7/0) | 1.0/.0145 (4/0) | 1.0/.0206 (11/0) | adoption_ready — clears full M-b gate; reported only, not adopted |
| o-0003 | interest rate swap agreement [use] | .8039/.1583 (41/10) | .7903/.1782 (49/13) | .7965/.1685 (90/23) | priced_not_adopted — fails DEV P, OOS P |
| o-0004 | interest rate cap agreement [use] | .625/.0193 (5/3) | .6923/.0327 (9/4) | .6667/.0262 (14/7) | priced_not_adopted — fails DEV P, OOS P |
| o-0005 | interest rate protection agreement [use] | 0/0 (0/0) | 0/0 (0/3) | 0/0 (0/3) | priced_not_adopted — fails DEV P, OOS P, ALL TP>=8 |

Headline: o-0002 is this side's first originated form to clear the M-b gate.
