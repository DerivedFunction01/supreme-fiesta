# Muse Origination Account — IR 0.9/0.9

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

## 2026-12-19 — second origination pass (o-0006 to o-0012)

Source: same drawn-face FN derivative-bearing sentences (fn-deriv-units-20261218.json), forms mined this run by originate_20261219.py; every form's anchor + lifecycle absent from cascade-catalog-20261217.json, all gemini-delta-account-*.md accounts, and the prior origination ledger. Full faces in origination-pricing-20261219.json; self-audit recompute from saved doc sets: clean, gate re-verified.

| id | form [lifecycle] | DEV P/R (TP/FP) | OOS P/R (TP/FP) | ALL P/R (TP/FP) | disposition |
|---|---|---|---|---|---|
| o-0006 | rate lock agreements [use] | 1.0/.0077 (2/0) | 1.0/.0145 (4/0) | 1.0/.0112 (6/0) | priced_not_adopted — fails ALL TP>=8 |
| o-0007 | prime rate swap [use] | 0/0 (0/0) | 1.0/.0036 (1/0) | 1.0/.0019 (1/0) | priced_not_adopted — fails DEV P, ALL TP>=8 |
| o-0008 | interest rate caps [use] | .925/.1429 (37/3) | .913/.1527 (42/4) | .9186/.1479 (79/7) | adoption_ready — clears full M-b gate; reported only, not adopted |
| o-0009 | interest rate contracts [use] | .8788/.1120 (29/4) | .8140/.1273 (35/8) | .8421/.1199 (64/12) | priced_not_adopted — fails DEV P, OOS P |
| o-0010 | libor interest rate forwards [use] | 1.0/.0039 (1/0) | 0/0 (0/0) | 1.0/.0019 (1/0) | priced_not_adopted — fails OOS P, ALL TP>=8 |
| o-0011 | derivatives interest rate lock [use] | 1.0/.0154 (4/0) | 1.0/.0145 (4/0) | 1.0/.0150 (8/0) | adoption_ready — clears full M-b gate; reported only, not adopted |
| o-0012 | derivatives interest rate lock commitments [use] | 1.0/.0154 (4/0) | 1.0/.0145 (4/0) | 1.0/.0150 (8/0) | adoption_ready — clears full M-b gate; reported only, not adopted |

Headline: o-0008 is this side's second distinct originated gate-clearer (79 TP at P .9186). o-0011 and o-0012 are one nested family on the identical 8-doc claim set, counted once as a family.

## 2026-12-20 — third origination pass (o-0013 to o-0014)

Source: same drawn-face FN derivative-bearing sentences (fn-deriv-units-20261218.json). The 20261219-form miner (top-500 scan, original core set and left window 4) found zero novel forms this run: its 15 distinct mined phrases all stand in the catalog, the prior ledger, or the gemini-delta accounts — that miner form is exhausted on this FN sentence set. This run widened the miner (core term 'protection' added, left window 6), yielding 2 novel forms, each with anchor + lifecycle absent from cascade-catalog-20261217.json, all gemini-delta-account-*.md accounts, and the prior origination ledger. Full faces in origination-pricing-20261220.json; self-audit recompute from saved doc sets: clean, gate re-verified.

| id | form [lifecycle] | DEV P/R (TP/FP) | OOS P/R (TP/FP) | ALL P/R (TP/FP) | disposition |
|---|---|---|---|---|---|
| o-0013 | interest rate protection [use] | .7778/.0270 (7/2) | .7143/.0364 (10/4) | .7391/.0318 (17/6) | priced_not_adopted — fails DEV P, OOS P |
| o-0014 | interest rate protection agreements [use] | .7500/.0232 (6/2) | .7143/.0182 (5/2) | .7333/.0206 (11/4) | priced_not_adopted — fails DEV P, OOS P |

Headline: no originated form clears the M-b gate this pass. The protection family (with singular o-0005, ALL TP 0 / FP 3) prices at P .73-.74 across its forms — a real TP-bearing family (17 TP at the loosest form) whose precision is structurally below the bar, not a zero-hit form.
