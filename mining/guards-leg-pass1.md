# Guards leg — pass 1 (lane 03)

Owner stripper direction: standalone bases price through regex guards (the tagger's FP stripper), not as bare candidates. Lane 09 supplied the guard sets as data (`pricing/guards-export.json`) under a binding span convention; this leg prices base-alone vs base+guards per (base × basis) and returns, per base, **separated** or **inseparable noise** with failed guards named. Data: `mining/guards-leg.json`; script `mining/guards_leg.py`; run of record `derivative-mining-guards-20261129T192945Z` on local-main (MSI), exit 0, wall 61 s. Era: **pre-2001** throughout (the held store carries no post-2001 bodies). Lane 09's dispositions are post-2001 prices and are carried beside each verdict, era-separated, never merged.

## Findings

1. **No base separates pre-2001.** All nine guarded bases (option, forward, derivative, hedge, call, lock, cap, floor, put) price **inseparable** at the survival cut (held-out precision ≥ .80, ≥ 3 pricing-half firings) under the leg's verdict rule: separation is the guards' act — the guarded form must survive where the alone form does not, or survive with a material precision lift (≥ .05) over alone on the same basis. The survivals both forms share on B-cr and B-eq are the basis base rate, not separation (pricing-half target shares .923 and .846; a ubiquitous token prices at that rate in either form).
2. **The stripper's direction is real for forward and put, below the cut.** Forward carries the leg's largest substantive lift: A-fx .417 → .600 and A-cp .583 → .667 toward ACTIVE, on firings cut from 36 to 25 — the FLS and verb-sense strips remove exactly the non-contract mass, and do not reach the cut in this era. Put lifts A-fx .538 → .700, A-cp .538 → .636 on the verb+particle strips. Lock lifts A-fx .400 → .667 but on 3 pricing firings — a specimen reading, not a price.
3. **Option's separation is a post-2001 fact, not a pre-2001 one.** Lane 09 prices option SEPARATED post-2001 (strip precision .947; inh_nonderiv_inst strips 3,006 occurrences). Pre-2001 the same guards move A-basis precision by ≤ .016 and change the filing-level keep by one filing per A basis: the comp-plan mass is present in ACTIVE filings too (inh_nonderiv_inst strips 505 in-target vs 280 off-target occurrences on A-cp) but almost never exhausts a filing's occurrences. The guards are not failing; their target mass is era-late.
4. **Derivative and hedge guards are inert at filing level pre-2001.** Guarded ≡ alone on all seven bases for both — the invalid senses (derivative suit / works; hedge-fund entities, economic-hedge prose) do not occur in these bases' bodies at a level that moves any filing's keep. This extends lane 09's post-2001 verdict (derivative does not separate by senses) to the era where the senses are absent outright.
5. **Floor's guards are counterproductive toward ACTIVE pre-2001 — the leg's one failed-guard naming with mass behind it.** grw_floor_space strips 5 in-target / 0 off-target occurrences on A-cp and grw_floor_plan 3 / 0; A-cp precision falls .700 → .667, A-fx .500 → .471. Named back to lane 09 for re-form or drop on the joint price.
6. **inh_npns (forward) has zero filing-level effect pre-2001** — prices with and without it are identical on every basis (3 off-target strips on A-fx, none decisive). Lane 09's priced-and-dropped disposition stands; in this era it is a no-effect guard rather than a harmful one.
7. **Strips-leg consequence.** No separated form enters the direction-pairing strips leg from the pre-2001 era. The forms lane 09 priced as separated (option, forward) are post-2001 forms; they enter the strips leg on lane 09's prices when post-2001 bodies land, batch-wise under the batch feed — not from this leg. The strips leg's pass-1 defect verdict (the strips stage as originally specified destroys every priced pool) is untouched by this pass.

## Prices (pricing half; precision toward target / firings)

| base | A-fx alone → guarded | A-cp alone → guarded | verdict | lane 09 (post-2001) |
|---|---|---|---|---|
| forward | .417/36 → .600/25 | .583/36 → .667/24 | inseparable (lift +.183 / +.083) | SEPARATED (FLS + verb) |
| put | .538/13 → .700/10 | .538/13 → .636/11 | inseparable (lift +.162 / +.098) | strip leg, base out |
| lock | .400/5 → .667/3 | .250/4 → .000/3 | inseparable (specimen firings) | strip leg, base out |
| option | .395/38 → .405/37 | .579/38 → .595/37 | inseparable (lift ≤ .016) | SEPARATED (.947) |
| call | .478/23 → .500/22 | .667/27 → .667/27 | inseparable | strip leg, base out |
| cap | .583/12 → .583/12 | .750/12 → .727/11 | inseparable | strip leg, base out |
| floor | .500/18 → .471/17 | .700/20 → .667/18 | inseparable (guards harmful, finding 5) | strip leg, base out |
| derivative | .424/33 → .424/33 | .613/31 → .613/31 | inseparable (guards inert) | NOT SEPARATED by senses |
| hedge | .455/33 → .455/33 | .688/32 → .688/32 | inseparable (guards inert) | NOT SEPARATED by senses |

Full per-basis rows (all seven bases, target shares, per-guard first-fire attribution on the pricing half) are in `mining/guards-leg.json`. The 23 battery bases lane 09 lists as `unpriced_bases` carry no guard set and are outside this leg; their alone-side prices stand in the generator-space account, never read as guards pairs.

## Method notes

Span convention as exported: base token `\b<base>s?\b` case-insensitive; occ guards overlap the token span; win guards match within ±200 chars; first-fire attribution; a filing keeps the base on ≥ 1 surviving occurrence. Population and split are the bake-off's (the standing seven bases over the current register, derivation/pricing halves by `split_basis`). The run's first verdict rule — survival of the guarded form alone — credited B-cr/B-eq base-rate survivals to the guards; the rule was corrected and the run re-fired before this record stood (commit history carries both); every number above is from the corrected run.
