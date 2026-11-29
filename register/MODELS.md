# Decision-model register — typed-decision stage (lane 13)

Findings first:

- **No cheap model or cheap combination is adopted.** No single cheap model reaches the adoption bar (~zero missed present-use on the full gold panel). The only cheap form at 0 missed is the union-present rule below, and its price rests on 12 present-use spans — too thin to carry a CORE.md amendment. The stage stays unadopted; readers keep `read.coverage=whole` as the only INACTIVE-licensing form.
- **DeepSeek and Jev are not two models on this panel.** Their decisions are identical on all 105 spans both answered (0 disagreements, identical missed sets). Any agreement-of-two or two-stage form built on that pair prices as one decision counted twice, not as independent agreement — the pair's 100% mutual agreement is a routing fact about `typesafe/jev-router`, not corroboration.
- **Owner ruling (2026-11-28), binding on every future run:** the decision stage uses only cheap models — the key budget has to last. No further spend on Claude-class models for this stage or for future benchmark runs. The working set is the cheap tier as tried (DeepSeek, Jev, Terra) and any model in that per-decision cost class (fractions of a cent). Combinations are priced inside the cheap set only. A cheap-only panel that cannot reach the adoption bar is reported as a finding with its numbers, never cured by reaching for an expensive model. The Claude row below stands as the reference price of the expensive tier only.

## Panel of record

Bakeoff panel, 2026-11-28: 106 candidate spans from 16 gold filings (scratch/stream/bakeoff/), gold labels by decision type: false_friend 92, present_use 12, historical_only 1, potential_only 1. Schema-constrained typed decision per span (present_use / historical_only / potential_only / non_use / false_friend), temperature 0. Panel limits: present_use n=12 and the historical/potential types n=1 each — every missed-rate below is priced on that thin base and no adoption claim may rest on it until the panel grows.

## Model rows

| Model | Model id | Tier | Agreement | By type (present / false-friend / hist / potential) | Missed present-use | False present-use | Cost / decision | Cost / filing (6.6 spans) | Avg latency | Errors |
|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek | deepseek/deepseek-v4.1-flash-1017 | cheap, working set | 98/106 (.925) | 9/12 · 89/92 · 0/1 · 0/1 | 3 | 1 | $0.00030 | $0.0020 | 4.94s | 0 |
| Jev | typesafe/jev-router | cheap, working set | 98/105 (.933) | 9/11 · 89/92 · 0/1 · 0/1 | 2 (+1 errored span, gold present_use) | 1 | $0.00056 | $0.0037 | 5.59s | 1 (1581760_2024_eq_eqA2, unparseable reply, 249s) |
| Terra | openai/gpt-6.1-terra | cheap, working set | 101/106 (.953) | 11/12 · 90/92 · 0/1 · 0/1 | 1 | 0 | $0.00213 | $0.0141 | 4.36s | 0 |
| Claude | anthropic/claude-fable-5.2 | expensive — reference price only, no future spend | 101/106 (.953) | 12/12 · 88/92 · 1/1 · 0/1 | 0 | 2 | $0.02702 | $0.179 | 5.07s | 0 |

Missed present-use spans, cheap singles: DeepSeek and Jev miss the same three (737468_2009_ir_irA3, 916540_2012_cp_cpA2, and 1581760_2024_eq_eqA2 — Jev by error, DeepSeek by decision); Terra misses a different one (1757898_2019_cp_cpA4). The cheap models' present-use errors are complementary across the DeepSeek/Jev bloc vs Terra, which is what the union form below prices.

## Combinations priced inside the cheap set (from the panel results, $0 additional spend)

| Form | Routing yield | Agreement on decided | Missed present-use (decided / full panel) | False present-use | Cost / span |
|---|---|---|---|---|---|
| Agreement-of-two: DeepSeek + Jev | 105/106 | 98/105 | 2 / 3 | 1 | $0.00086 — void as corroboration: the pair never disagrees (see findings) |
| Agreement-of-two: DeepSeek + Terra | 101/106 (.95) | 97/101 | 0 / 4 | 0 | $0.00243 |
| Agreement-of-two: Jev + Terra | 101/106 (.95) | 97/101 | 0 / 4 | 0 | $0.00269 |
| Majority-of-three (all cheap) | 105/106 | 98/105 | 2 / 3 | 1 | $0.00299 |
| Two-stage: DeepSeek + Jev, disagreements → Terra | 106/106 (1 escalation, the Jev error) | 99/106 | 2 / 2 | 1 | $0.00088 avg — inherits the pair's shared misses; escalation never fires on substance |
| Two-stage: Jev, present_use calls → Terra confirms | 105/106 (10 escalations) | 98/105 | 3 / 4 | 0 | $0.00076 avg — confirming positives cannot recover missed positives |
| Intersection-present (present only if all cheap agree) | 106/106 | 98/106 | 4 / 4 | 0 | $0.00299 |
| **Union-present (present if any cheap model says present; other types by majority)** | **106/106** | **101/106** | **0 / 0** | **1** | **$0.00299 ($0.0198 / filing)** |

Reading: agreement forms price 0 missed only inside their decided subset — the routed residue carries all 4 remaining present-use spans' risk, so their full-panel missed count is 4, not 0. Two-stage forms that escalate on disagreement or on positive calls structurally cannot recover a positive that every first-stage model missed. Union-present is the only cheap form whose full-panel missed count is 0, because the DeepSeek/Jev bloc and Terra miss disjoint present-use spans.

## Adoption state

Not adopted. Union-present is the named candidate form, held at candidate status for two priced reasons: (1) its 0 missed rests on 12 present-use spans — a 0/12 count bounds the true missed rate only at roughly ≤25%, which is not ~zero priced; (2) the panel is span-level, and the guard prices missed present-use at the filing level (a filing's class is missed only when every candidate span for it is missed), which this panel does not yet measure. Next price owed: an enlarged panel (more present_use, historical_only, potential_only spans; filing-level roll-up) run cheap-only, after which adoption is proposed, if earned, as a CORE.md amendment with the price on record. Until then no model or triage form lightens `read.coverage`.

## Spend accounting

Bakeoff spend by model: DeepSeek $0.0317, Jev $0.0587, Terra $0.2260, Claude $2.8637 (sunk, reference only). Key state at register writing (or.py key): $3.4075 spent of the $10 total limit, $6.5925 remaining; $20/day guardrail resets 2026-11-30T00:00Z. All combination pricing above is arithmetic over the stored panel results — $0 additional spend by this lane.
