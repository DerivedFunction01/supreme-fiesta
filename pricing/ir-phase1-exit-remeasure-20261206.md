# IR 0.9/0.9 Phase 1 exit re-measure — lane 14, 2026-12-06

## Findings

**Phase 1 EXIT condition is met on the measured ceiling.** Reachable-now is 1,929 of the 1,932-cell IR ACTIVE_YE frame (.9984), against the exit bar of ≥.93 (≥1,797). The standing battery's union covers 1,893 cells (.9798 of frame; .9813 of reachable). The executor's relayed tally face of 1,905 is corrected to a measured 1,929 reachable: the tally counted recovered keys, and the re-measure counts bodies — 161 of the 164 no-body keys carry a landed body (not 154 + 17 + 10 = 181 over the whole worked population; over the 208 frame the recovered set is 180 keys, of which 161 sit in the no-body population and 19 in the sole-missed population).

## Basis

- Frame: the IR leaf FP/FN census of record (`ir-leaf-fpfn-census-20261206`): 1,932 IR ACTIVE_YE cells; census-reachable 1,768; standing-battery union-covered 1,724; deficit population 208 keys (164 no-body + 44 sole-missed), filed at `scratch/battery-gap-pricing/phase1-remeasure-frame.json`.
- Bodies: lane 02's landing manifest (`~/workspace/scratch-ir99-phase1/landing-manifest.json`), 208 entries set-equal to the frame, zero problems: 154 packet-primary, 16 override-ruled packet, 10 exhibit-completion, 28 form none (25 terminal paper-class keys + the 3 named failures 1143921_2014 / 1357231_2014 / 1470795_2014, UNRESOLVED terminal under R-A1).
- Instrument: the census instrument entire — the a199e73a8 battery of record (96 IR leaves) over bodies tokenized by the census tokenizer, positive = any hit whose leaf id lacks the `.nu_` nonuse marker.
- Run of record: venue job derivative-remeasure-ir99-phase1b, run derivative-remeasure-ir99-phase1b-20261207T031529Z (local-main; exit 0; results sealed and hash-verified, sha256 6179398ee7…). Results at `~/workspace/scratch-ir99-phase1/remeasure-results.json`; every landed body sha256-verified against the manifest before the fire (178 checked, zero mismatches). The Reg AB pair's exhibit bodies were materialized venue-side as the concatenation of their store exhibit documents (sequence ≥2, each sha256-verified), the sequence-1 primary excluded.

## Measured decomposition

| Population | Keys | Body present | Union-covered |
|---|---|---|---|
| Census base (reachable) | 1,768 | — | 1,724 |
| No-body 164 | 164 | 161 | 160 |
| Sole-missed 44 | 44 | 19 | 9 newly covered |
| **Frame total** | **1,932** | **1,929 reachable** | **1,893 covered** |

- The 3 unreachable cells are exactly the 3 named failures — acquisition-year registrants whose FY2014 annual was never filed, dispositioned UNRESOLVED terminal under R-A1. No other frame cell lacks a body.
- The sole-missed cure is partial and body-real: the 19 landed sole-missed bodies are full filings (median 14,889 tokens, against the census stubs' median 33), and 9 of the 19 now fire the positive union. The residual union-missed reachable set is 36 cells (35 sole-missed + 1 no-body key present but not covered) — on full bodies these are genuine leaf-coverage misses, the Phase 3/4 population, no longer a body-basis artifact.
- Recall faces on the frozen frame, both denominators as the plan directs: union recall .9798 of the full frame, .9813 of reachable. The classifier's live line (P .8992 / R .5562) is untouched by this measure — Phase 1 prices reachability and battery coverage, not the decision layer.

## Tally reconciliation

The executor's 1,905 face (1,724 + 154 issued + 17 override-ruled + 10 completions) diverges from the measured faces on two named grounds: (1) it builds on the covered base 1,724 rather than the reachable base 1,768, so the 44 sole-missed keys — already reachable in the census base — are implicitly re-added as recoveries while contributing only 9 new covered cells; (2) the override set counted over the execution's whole 217-key worked population includes 726728_2015, which stands outside the 208 frame (16 in-frame, as lane 02's manifest named). The measured decomposition above supersedes the tally arithmetic; no key is double-counted (the no-body 164 are disjoint from the census base entire, and the sole-missed 44 sit inside the census-reachable 1,768, contributing coverage only).
