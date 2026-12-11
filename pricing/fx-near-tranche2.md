# FX NEAR/phrase tranche 2 — lane 03 sliding-window yield

Lane 05, 2026-11-30. Standing fill (NEAR-phrase testing from
incoming results): candidates derived from lane 03's
sliding-window fx set (8,058 candidates, master d8124ac) and
the transferred ir phrase templates (174 fx transfers).
Lane 03's counts are screening material; every price below
is this seat's, on pass 1's held bases against the register
reference, one row per accession as tranche 1 scored.
Script pricing/fx_near_tranche2.py; run of record
deriv-fx-neartr2-20261201T000258Z (complete, exit 0; first
fire failed on a totals-key defect in this seat's script,
second on per-case double counting on basis B — both cured
and re-fired). Data pricing/fx-near-tranche2-data.json
(sha256 40fccb61…ad22). Bases: A post-2001, 166 register
docs (39 ACTIVE / 116 INACTIVE / 2 EXITED); B pre-2001,
scored set 36 ACTIVE / 50 INACTIVE.

## Prices (register P / R on ACTIVE)

| candidate | A: P / R (A/I/E fired) | B: P / R (A/I fired) |
|---|---|---|
| t2_ph_economic_hedge | .262 / .872 (34/94/2) | .415 / .750 (27/38) |
| t2_ph_foreign_currency_hedge | .252 / .974 (38/111/2) | .408 / .806 (29/42) |
| t2_ph_currency_hedge | .248 / 1.000 (39/116/2) | .400 / .833 (30/45) |
| t2_ph_outstanding_derivative | .248 / 1.000 (39/116/2) | .400 / .833 (30/45) |
| t2_ph_not_designated | .377 / .667 (26/41/2) | .469 / .417 (15/17) |
| t2_hedg_fc_w5 | .646 / .795 (31/16/1) | .850 / .472 (17/3) |
| t2_use_carrier_w10 | .455 / .641 (25/28/2) | .733 / .611 (22/8) |
| t2_carrier_manage_w10 | .759 / .564 (22/6/1) | .808 / .583 (21/5) |
| t2_carrier_mitigate_w10 | .800 / .410 (16/3/1) | .500 / .056 (2/2) |
| t2_carrier_unrealized_w10 | .514 / .462 (18/16/1) | .773 / .472 (17/5) |
| t2_contract_hedge_and_carrier | .486 / .897 (35/35/2) | .565 / .722 (26/20) |
| t2_useofderiv_and_carrier | .303 / .513 (20/45/1) | .458 / .306 (11/13) |

## Findings

1. **The bare phrases do not survive register pricing.**
   Lane 03's screening showed P~1.00 for "foreign currency
   hedge", "currency hedge", "economic hedge" and
   "outstanding derivative(s)" on its mining basis; on the
   register bases they fire at P .25–.26 post-2001 — the
   phrases are ubiquitous mention prose. They are not
   leaves. "Foreign currency hedge" at R .974 is a
   spotting/recall form only.
2. **The prefix is load-bearing, priced.** The unprefixed
   use-frame (use NEAR10 carrier) prices P .455 post-2001
   against the prefixed family's fxstmt P .875 — the
   subject prefix is what separates usage from mention, in
   numbers, not only by rule.
3. **Activity-verb compositions survive in both eras:**
   carrier NEAR10 manage (.759/.564 post, .808/.583 pre)
   and carrier NEAR10 mitigate (.800/.410 post; pre-2001
   thin at 2 ACTIVE — a FAS 133+ form). The purpose/activity
   side is what the bare phrases lack.
4. **The tight hedge frame is a composition input:**
   hedg NEAR5 foreign-currency prices .646/.795 post and
   .850/.472 pre — wider recall than pass 1's w20 currency
   conjunction at lower precision; it enters a cascade in
   composition, not alone.
5. Era-split: carrier NEAR10 unrealized fails post-2001
   (.514) and prices pre-2001 (.773/.472) — prose-era MTM
   language; context material for that era only. The
   contract-to-hedge AND composition and the
   use-of-derivative AND composition fail both eras.

## Cascade classification and staging

- **Cascade candidates:** t2_carrier_manage_w10,
  t2_carrier_mitigate_w10 — the filer's own activity
  composed with the class phrase (activity side present).
- **Context/population:** t2_hedg_fc_w5 (composition input
  with a position/designation leg), t2_carrier_unrealized_w10
  (pre-2001 only).
- **Not staged:** the five bare phrases (mention mass;
  "foreign currency hedge" noted as a spotting form),
  t2_use_carrier_w10 (the prefix finding stands in its
  place), and the two failed AND compositions.
- Counting route: all three staged forms carry the
  "foreign currency" bigram side — they fire at population
  scale on the cascade re-expression (phrase as AND leg,
  NEAR over bare tokens), as tranche 1's bigram set; no
  bare-token form in this tranche counts as written.
