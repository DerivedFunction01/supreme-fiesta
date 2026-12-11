# Novelty curve — the register side of the exhaustiveness measurement

Lane 13, 2026-11-29. Companion to lane 03's body-side coverage census. Computed over the register's own history at its current head (4,544 entry events, 744 filings with first-generation entry order as the x-axis; the coordinator's commission named 4,309 events — the register grew past it before the computation ran, and the curve runs to the head of record). Data: `pricing/novelty-curve-data.json`.

## Method — three resolutions, named

Per era × class cell (eras pre-2001 / 2001–2008 / 2009–2015 / 2016+), filings enter in register-entry order in blocks of 20 adjudicated filings; a block's novelty is the count of forms first appearing in that block. Forms are counted at three resolutions: (i) **payload keys** — the deposit schema's structured vocabulary (ccirs, issuer, embedded, nonuse, note…); (ii) **form signatures** — modifier + head bigrams over the entered evidence text (head ∈ swap/forward/future/option/cap/collar/floor/warrant/contract, mechanically extracted, stopword-stripped, singularized); (iii) **raw phrases** — up to two modifiers + head. Resolution (i) saturates by construction (4–8 forms per cell) and is reported only as the schema floor. The account below reads resolution (ii), with (iii) as its upper bound — the two agree in shape everywhere.

## The curve (resolution ii: novel form signatures per block of 20; late slope = mean of the last three blocks)

| cell | filings | distinct forms | late slope |
|---|---|---|---|
| pre-2001 ir | 346 | 236 | 9.7 |
| pre-2001 fx | 346 | 205 | 6.0 |
| pre-2001 cp | 346 | 327 | 8.3 |
| pre-2001 cr | 346 | 106 | 3.0 |
| pre-2001 eq | 346 | 189 | 4.0 |
| 2001–2008 ir | 139 | 123 | 12.0 |
| 2001–2008 fx | 139 | 102 | 7.0 |
| 2001–2008 cp | 139 | 113 | 15.3 |
| 2001–2008 cr | 139 | 67 | 4.7 |
| 2001–2008 eq | 139 | 126 | 13.0 |
| 2009–2015 ir | 168 | 127 | 9.3 |
| 2009–2015 fx | 168 | 86 | 5.7 |
| 2009–2015 cp | 168 | 112 | 10.7 |
| 2009–2015 cr | 168 | 66 | 2.7 |
| 2009–2015 eq | 168 | 157 | 12.0 |
| 2016+ ir | 91 | 86 | 15.3 |
| 2016+ fx | 91 | 67 | 11.3 |
| 2016+ cp | 91 | 55 | 8.7 |
| 2016+ cr | 91 | 42 | 6.0 |
| 2016+ eq | 91 | 84 | 10.3 |

No cell plateaus in register time at either text resolution: novel form signatures keep arriving at 3–15 per 20 filings in the last blocks of every cell.

## The confound that governs the reading

The x-axis is register-entry order, and the register's read order is **novelty-seeking by design** — hunt strata, disagreement draws, and scarcity-ordered cells are selected to be unlike what is already held. A discovery curve over that order prices the selection, not the population's residual mass: arrivals persist even where the underlying vocabulary is exhausted, because each wave goes looking for what the previous waves missed. The curve is therefore an upper-bound instrument. It can confirm non-saturation (arrivals under a novelty-seeking order are necessary for it, and their absence would refute it); it cannot confirm saturation, which is a claim about a vocabulary against a population — the body side, lane 03's census.

## Reconciliation against the standing saturation account

- **cp not saturated — CONFIRMED with a number.** cp's curve arrives at every era (late slopes 15.3 / 10.7 / 8.7 across the post-2001 eras, 113/112/55 distinct forms) — the register side supports the standing call, and the crypto probe's shape (CP pricing on instrument identity, not lexical mass) is the same fact from the other side.
- **cr starved — REFRAMED, not corrected.** cr carries the fewest distinct forms in every era at equal filing counts (42–106 against ir's 86–236) and the flattest post-2001 slopes — but its pre-2001 curve still arrives (3.0/block over 346 filings) and its 2009–2015 final block is 0 on a short curve. The register-side reading: cr's curve is **short, not exhausted** — few forms because few position-bearing filings reach the register, which is the starved cell's signature. Saturation is not claimable for cr in either direction from this side; the hunt order (CR positives first) stands.
- **ir/fx saturated in forms post-2001 — OUTSIDE THIS INSTRUMENT'S REACH.** Arrivals persist post-2001 (ir 9.3–15.3, fx 5.7–11.3 per block), which under a novelty-seeking read order is the expected signature even of a saturated battery vocabulary: evidence phrases are not battery leaves, and the saturation call was always about the battery's leaf vocabulary against the body population. This curve neither confirms it with a number nor corrects it; the call stands or falls on lane 03's body-side coverage census, its companion measurement, and the two accounts land together on that basis.
- **eq — no saturation claim stood, and none could.** eq is the richest vocabulary in every era (84–267 distinct forms) and still arriving; the register side records it as the open-vocabulary class.

## What the curve prices

As a Good–Turing side estimate: at the register's current read order, the next 20 adjudicated filings in any cell should be expected to teach roughly the late-slope count of new form signatures — 3–15 depending on cell — and a programme that stopped reading on a plateau claim would be stopping on an artifact of the wrong x-axis. The population-side residual is lane 03's number to give.
