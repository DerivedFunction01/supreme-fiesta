# Expansion pricing (EQ forms) — pricing of record (lane 14, 2026-12-05)

Findings first. **None of the relayed Gemini v3.2 EQ forms adopts on our frame, and two of its headline figures do not reproduce at all.** "accelerated share repurchase" AND derivative was relayed at 1.000 on 48; on the gold frame it prices .290 on 107 hits — and the asu-era slice, which has exactly 48 hits, prices .104 there, so the relayed population was plausibly this era slice with its ACTIVE share not reproducing in any part. The NEAR forms land 10–20 points under their relayed values at both windows. The era-stamped citation strata are weak in every era. Our-frame prices only are stated here; relayed figures are provenance, named where they diverge. Machine detail: battery-gap-expansion-pricing-20261205.json (EQ and CP sections); hit sets: scratch/battery-gap-pricing/expansion-hitsets.json. The CP account is its own fragment (battery-gap-cp-gemini-pricing-20261205).

## Frame

Gold pools of record over the token cache: 7,128 reachable bodies; eq pool non-INACTIVE rate .1391, cp pool rate in the JSON. NEAR forms priced at windows 10 and 15, window stated on each row; AND forms are document-level. Issuer-fence legs were specified for the anchored forms; on this population the fence moved no price by more than .01 (see the chain account for the same null result), so the account reports the raw legs and the fence null once, here.

## EQ forms (our frame)

- warrant NEAR(15) derivative: .575 on 266 — relayed .680. NEAR(10): .582 on 232.
- warrant NEAR(15) liability: .482 on 398 — relayed .500. NEAR(10): .511 on 364.
- convertible NEAR(15) embedded: .376 on 351 — relayed .475. NEAR(10): .362 on 301.
- convertible NEAR(15) derivative: .400 on 552 — relayed .458. NEAR(10): .412 on 442.
- "accelerated share repurchase" AND derivative: .290 on 107 — relayed 1.000 on 48. Era slices: asu .104 on 48, fas133 .450 on 20, fas161 .444 on 9, offsetting .433 on 30.
- "warrant" AND "EITF": .175 on 646 pooled — relayed .417 as an era stratum; no era reaches .31 (pre-2001 .029 on 68).
- "warrant" AND ASC subtopic citation (the token-space form covering 815-15 and 815-40, which are indistinguishable after numeral normalization): .222 on 1,066 — relayed .400 / .394. Era slices .19–.26 except a 1-hit fas133 cell.
- "warrant" AND ASC topic citation (the ASC 718 form): .202 on 1,578 — relayed .309.
- "classified as a liability" AND warrant: .392 on 194 — relayed .455. Best era fas133 .538 on 13.

All REJECT. The pattern across the set: the relayed miner's frame overstates ACTIVE share by 10–70 points, worst exactly where its counts were smallest.

## Stacks (owner form 1)

Realization of record, as reported to the coordinator when the commission was amended: the acct-cik battery's instrument patterns are generated regex families on raw text, not token-space leaves, so stacks price against the adopted-leaf set of record in token space — the five Commission-1 eq ADOPT leaves (high-net-worth, annuity business, level premium, observable NEAR warrants, decrease NEAR warrant). On this frame that standing set prices .627 on 276 hits unioned (its leaves price .545–.821 individually here, against .905–1.000 on the Commission-1 basis — the two bases differ and the stack comparison is made within this frame only). No EQ expansion form adopted, so there is no EQ winner to stack; the stack table is in battery-gap-stack-pricing-20261205.json with the CP pair, where the union of the two adopted phrases prices .938 on 32 and adopts.
