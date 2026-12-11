# EQ chain pricing — pricing of record (lane 14, 2026-12-05)

Findings first. **Four chains adopt, all of them equity-swap / equity-contract chains closing on "fair value"; every warrant and convertible chain rejects at every window, fenced or not.** The mined warrant chains that read 31/0 on lane 03's fixture basis price .50–.69 on the full gold frame. Widening the per-hop window from 40 to 160 monotonically dilutes the warrant chains (more INACTIVE mass enters faster than ACTIVE mass), and the issuer fence moves no warrant chain by more than .01 — the issuer-side explanation of chain failure is not supported on this frame: full chains complete inside ordinary third-party and mixed prose in INACTIVE cells, not only in own-instrument prose. Machine detail: battery-gap-eq-chain-pricing-20261205.json; hit sets: scratch/battery-gap-pricing/eq-chain-hitsets.json.

## Population and semantics

59 chains: lane 03's mined candidates (pooled and per-era) ∪ lane 11's 41 trace-only chains ∪ the 3 Gemini-link chains. Semantics: lane 11's chained NEAR — the instrument and treatment terms must each fall within the per-hop window of a shared anchor occurrence — priced at per-hop windows 40, 80 and 160, each raw and with the issuer fence applied at the instrument occurrence (possessive within 5 tokens before, or "issued" within 3 tokens either side). Lane 03's single-window-40 form rides along as its own column. Frame: the gold eq pool of record, 7,128 reachable bodies of 7,570 cells, pool non-INACTIVE rate .1391. Every chain row also carries its strongest single link priced alone.

## Adoptions

- equity swaps | swaps | fair value — 1.000 on 20 at window 40; .933 on 30 at 80; .946 on 37 at 160. ADOPT at every window, both legs.
- equity swaps | swap | fair value — 1.000 on 9 at 80; 1.000 on 17 at 160. ADOPT.
- equity contracts | swaps | fair value — .938 on 16 at 80; .926 on 27 at 160. ADOPT.
- equity contracts | forwards | fair value — 1.000 on 7 at 80; .923 on 13 at 160. ADOPT.

These are total-return / equity-swap disclosures: when a filing walks an equity swap through to its fair value, the cell is an eq user. Their strongest single links price far lower alone (equity swaps .836), so the chain form is doing real work here — the one place in this commission where it does.

## The warrant chains

Representative full-chain prices (raw leg): warrants|derivative|fair value .617 / .557 / .495 at windows 40 / 80 / 160 (379 / 499 / 624 hits); warrant|liability|fair value .576 / .522 / .430; warrants|derivatives|earnings .755 / .548 / .492; warrants|futures|fair value is the strongest warrant chain and still rejects (.810 / .889 / .800). The three Gemini-link chains price with the population: warrant|liability|fair value .576 at 40 (above), warrant|derivative|classified as a liability 0.000–.652 by window on 4–23 hits, warrant|liability|classified as a liability .538 / .595 / .603. Against their strongest single links (.139–.359) the chains lift precision three- to four-fold — chaining is a real effect — and still land 20–40 points under the bar, because the same three-term walk completes in earnout, compensation, and terminated-financing prose in INACTIVE cells. Lane 11's trace specimens of exactly this completion (CIK 1367083 FY2012, 1029744 FY2017, 1392972 FY2021) are the named mechanism. No chain holds as a stratum.

## Verdict census

59 chains × 3 windows × 2 legs = 354 leg-prices: 16 ADOPT (the four chains above, counting windows and legs), 338 REJECT, 0 HOLD-AS-STRATUM. Lane 03's single-window-40 column agrees with the window-40 raw leg by construction.
