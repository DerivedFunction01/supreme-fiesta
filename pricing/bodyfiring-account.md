# Lane 12 — body-firing account (pass-1 follow-on 1, priced)

Findings first. Measurements: pricing/bodyfiring-results.md (+
bodyfiring-data.json), run derivative-bodyfiring-lane12-20261130T075924Z
on local-main, 553 bodies (222 regbodies + 331 store), 4,695 gold head
rows, 0 paragraph errors. Regbodies cells govern where the two
populations differ in size (store gold-matched cells run 8–29 filings
per era against regbodies' 37–70). active_share = P(gold ACTIVE_YE |
set fires) over gold-matched filings.

## Findings

1. **The hypo apparatus prices at zero as a discriminator, in every
   composition.** Tier 3 fires on ~everything (69/70, 68/69, 37/37
   regbodies filings by era); tier 2 on most of the modern corpus
   (57/69 in 2009-18, 35/37 in 2019+); the composed forms
   (HYPO_NOISE8 at threshold 8, HYPO_SCORE_TG as the tagging stage
   composes it) fire on 51–97% of filings per era with active_share at
   or below base rate — and fire_rate_active 0.83–1.00 in the modern
   eras, so as a discard the apparatus would kill nearly every ACTIVE
   book it met. Pre-2001 the direction inverts (HYPO_NOISE8 fired set
   is ACTIVE-leaning: ir 0.61, cp 0.72): methodology-vocabulary density
   tracks disclosure volume, which tracks having a book. Tier 1
   (strict artifacts) is the exception in frequency only — 3 fires in
   221 regbodies filings — and two of the three are ACTIVE in ir/fx/eq
   (2009-18), i.e. the "hypothetical derivatives" phrase appears
   inside real users' methodology discussion. No tier, in no
   composition, separates in either direction.
2. **VaR is a precision spotting form pre-2009, and the combination
   sharpens it.** Bare VaR, regbodies pre-2001: active_share ir 0.77,
   fx 0.85, cp 0.85 (13 fires; cr the exception at 0.38, as pass 1
   found on the cited basis); store 2001-08: ir 0.80 on 5 fires. The
   combination (VaR sentence ∧ anchor-dated ∧ book-referencing) fires
   only pre-2009 in both populations (regbodies pre-2001: 3; store
   2001-08: 3) at ir 6/6 ACTIVE pooled, fx/cp 5/6 pooled, cr/eq 0/6
   pooled. Post-2008 the combination never fires — the anchor-dated
   book VaR sentence leaves the surface (VaR migrates to tables and
   undated forms), so no post-2008 price exists; that is an absence
   of the form, not a zero price. Recall is the cost: fire_rate_active
   0.07–0.11 — a spotting form, never a screen.
3. **The composed CREDITDQ reason is not the object pass 1
   eliminated.** Pass 1 eliminated CREDITDQ *shapes cited in cr
   evidence text* (collateral/netting stems on cr rows, 0/29). The
   composed reason (CREDIT noise survived ∧ quant present, evidence
   stage tier 3) fires on 8 of 553 bodies — and every fired filing has
   at least one ACTIVE host class (host_share 1.00 in every era with a
   fire, both populations). As cr evidence its pooled regbodies price
   is 5 ACTIVE / 2 INACTIVE on 7 fires: thin, and confounded — the
   pre-2001 pair is ACTIVE in all five classes (dealer books, where
   the credit paragraph carries values beside a real book). Neither
   eliminated nor kept as cr evidence: the cell is too thin to carry
   either verdict, and the two objects must not be conflated in
   either direction. As creditdq.context the body price is exact:
   precision 8/8 fired filings with an ACTIVE host, recall 2–8% of
   ACTIVE filings — a perfect-precision, very-low-recall corroborator,
   kept in the FEATURES-registered form on this price.
4. **The counterparty surface itself (CPOLICY / CREDIT_NOISE) is
   ubiquitous mass.** It fires on 81–100% of filings per era at
   active_share ≈ base rate, cr active_share 0.00–0.09 — eliminated as
   cr evidence on the body price, confirming pass 1. Its context
   value is inverted: it fires on 83–100% of ACTIVE books, so presence
   corroborates almost nothing; *absence* over a claimed book is the
   anomaly worth a second look. CREDIT_NOISE and CPOLICY track each
   other nearly exactly (the surface is what earns the noise tag).
5. **Sensitivity carries nothing alone; one sub-form leans.**
   SENS active_share flips sign by class and era (pre-2001 cp 0.83;
   2019+ cp 0.00 on 0/9; store pre-2001 ir 0.00 on n=2). The ir column
   alone never leans negative in the governing cells (0.67 / 0.50 /
   0.67 / 0.78 by era) — carried as ir-only corroboration, priced as
   a lean, never a signal. Everything else in the set is eliminated
   as a standalone form, confirming pass 1's cited-basis price.
6. **The documentation family (contract.py forms) prices at zero.**
   CONTRACT4 saturates at body level (fires on ~every filing);
   CONTRACT_TG (tagging-stage threshold 2) is sparse and mixed
   (13 / 0 / 3 / 10 fires by era, no class separation). Neither form
   discriminates; the family stays context vocabulary, as pass 1
   disposed it.

## Pass report — kept / eliminated / carried

- **Kept (priced):** the VaR combination as a pre-2009 spotting form
  for ir/fx/cp (ir 6/6, fx/cp 5/6 pooled; cr/eq excluded at 0/6);
  bare VaR as its pre-2001 control (ir/fx/cp 0.77–0.85); CREDITDQ in
  the creditdq.context form only (host precision 8/8, recall 2–8%).
- **Eliminated (priced):** hypo tiers 1–3 and both composed hypo
  forms as discriminators in either direction (saturation +
  direction inversion by era); CPOLICY / CREDIT_NOISE as cr evidence
  (cr active_share 0.00–0.09 on mass firing) and as positive
  corroboration (presence is base-rate); CONTRACT4 and CONTRACT_TG
  as signals (saturation / no separation); SENS as a standalone form
  in every class.
- **Carried (named, unpriced or thin):** CREDITDQ as cr evidence —
  7 governing fires price neither way; the cell thickens only with
  more dealer-book gold, and the pass-1 elimination of the
  evidence-cited shapes stands untouched beside it. The VaR
  combination post-2008 — zero fires, form absent from the sentence
  surface; a table-form VaR probe is a different pass, not this
  one's residue. SENS-for-ir as a corroboration lean (0.50–0.78,
  era-stable in sign, small n).

Pass-1 follow-on 1 is discharged on these prices. Follow-ons 2 and 3
closed earlier (creditdq.context registered with backfill filed;
contingent-features hunt priced). Lane 12's pass-1 programme is
complete; the context sets plug into lane 14's cascade at the prices
above.
