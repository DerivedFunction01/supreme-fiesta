# Rule-visibility table — priced 2026-11-29 (fixed panel, 106 spans, jev-1.14)

Findings first. The full assembly's eight gated rule blocks classify as **2 CORE, 3 GATING CANDIDATES, 3 DROP CANDIDATES** — but the drops rest on thin panel evidence and are provisional (below). The optimized assembly (CORE always shown, candidates trigger-gated, drops removed) preserves the full assembly's decisions within the measured noise floor and is the cheapest form priced — yet it still yields ~6 fewer accepted spans than the full assembly, and that softening tracks **total state size, not which blocks are absent**. That price curve is the finding behind every bundle number: visibility buys cost, and its yield price is a size effect, not a per-rule effect. Full deliverable: `scratch/stream/bakeoff/fixed/rule-visibility.md`; scores in `ablation-scores.json` / `optimized-score.json` alongside it.

## The table (deltas vs the full-assembly baseline: agreement .991, accepted 84 @ p≥0.80, $0.000116/decision)

| Rule | Class | Yield Δ removed | Yield Δ gated | Agreement Δ removed | Token saving (removed / gated) |
|---|---|---|---|---|---|
| R1 year-end anchor decides present_use | CORE | −2 | −3 (noise) | −2 spans (1 real flip) | −86 / 0 |
| R2 historical_only / exit + AOCI | GATING CANDIDATE | −3 | −2 (noise) | −2 spans (1 real) | −245 / −58 |
| R3 policy/mechanics = false_friend | CORE | −4 | 0 | −5 spans (4 real) | −90 / 0 |
| R4 potential_only reserved for a programme | DROP CANDIDATE (provisional) | −2 (noise) | 0 | −1 (noise) | −62 / −52 |
| R5 explicit non-use is non_use | DROP CANDIDATE (provisional) | −1 (noise) | −3 (noise) | −1 (noise) | −62 / −58 |
| R6 warrants & equity (held vs issued) | GATING CANDIDATE | +1, with 1 missed present_use + the panel's only accepted error | +1 | −2 spans (1 severe) | −73 / −63 |
| R7 amount size never decides | DROP CANDIDATE (provisional) | +1 (noise) | −2 (noise) | −1 (noise) | −23 / −4 |
| R8 judge the retrieved class only | GATING CANDIDATE | −2 | −3 (noise) | −2 spans (1 real) | −53 / −36 |

CORE by construction: R1's and R3's triggers fire on 106/106 spans — they are the retrieval vocabulary, so no gate exists for them and their removals hurt. R3 is the strongest single signal (removal flips 3 spans to false present_use, including the R-D3 boilerplate specimen 737468 irA2). R6's removal is the panel's worst single event: the held-warrant span 1581760 eqA2 flips to false_friend at p=0.93 — a missed present_use that is also accepted-wrong; behind its warrant/convertib* trigger it is decision-free, which is exactly the gating-candidate shape.

## The optimized assembly vs both baselines

- Decisions identical to the full assembly on **105/106** spans. The one difference (916540 cpA4, baseline p=0.49) flipped in every re-run including two byte-identical replicate runs — the measured noise floor is agreement −1 span, accepted ±3. Agreement .981 vs .991 is that span, not the selection.
- Missed 0, accepted errors 0; every load-bearing span reads correctly (1581760 eqA2 present_use at p=0.89).
- Accepted **78** — vs 84 full assembly, 76 gated bundle. Cost **$0.000103/decision** (cheapest of the three, −11% vs full); mean system text ≈4,952 chars (−22.6%).

## Provisional drops — the flag that binds

The fixed panel's gold is 92 false_friend / 12 present_use / 1 historical_only / 1 potential_only / **0 non_use**. R5's home class is never tested on this panel; R4's and R7's are barely tested. Their DROP classification is panel-priced and stands as data, but **no drop becomes permanent in the priced stage form until it is re-priced on the enlarged panel's strata**, where those classes actually occur. The priced stage form remains the register v6 full assembly; this table is the disposition evidence for the run gate's form question, not a form change.
