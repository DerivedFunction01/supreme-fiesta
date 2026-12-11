# Typed-decision stage bake-off — model register

Findings first. Panel: 106 Tier A candidate spans from the 16 wave-2 round-1 adjudicated filings, gold-labelled per span against the deposited verdicts (labelling by two independent labellers over the readers' whole-read verdicts). Gold composition: present_use 12, false_friend 92, historical_only 1, potential_only 1, non_use 0, other 0. Costs and latencies are measured per call from the OpenRouter usage records (temperature 0, strict json_schema). Total spend: **$3.41 of the $10 key limit** (smoke $0.22, full pass $3.18, scoring re-checks $0.01).

## Findings

1. **No cheap single meets the guard bar.** Only claude-fable-5.2 scores 0 missed present_use (0/12), at $0.0270/decision — 13× terra, 90× deepseek — and it still emits 2 false present_use. deepseek misses 3/12 present_use, jev-router 2/11, terra 1/12.
2. **The two-stage cascade does not cure the guard error.** Escalating state-bearing (present_use / non_use) and group-conflicting spans to claude escalated only 10/106 spans and left every stage-1 miss in place: the missed present_use spans are decided false_friend at stage 1 — confidently, non-state-bearing — so the escalation rule never sees them. Cascade rows cost 6–10× their stage-1 single and change no guard metric. **Cascade form rejected on measurement.**
3. **Agreement-of-two buys the guard property per dollar.** deepseek+terra and jev+terra each concur on 101/106 spans; on concurred spans both score **0 missed present_use (0/8) and 0 false present_use (0/8)** at ~$0.0025/decision combined. The remaining gold present_use spans are non-concurred and route to readers — routed, not missed. terra+claude reaches 0/11 on both at 12× the cost.
4. **Routing yield (sampled candidates):** singles decide 15–16 of 16 filings outright; agreement-of-two decides 12/16 outright and routes 4 — the routed share is the reader load the end-state carries. Class-verdict agreement on decided groups: singles 57–58 of 60 sampled class groups; pairs 47/49 on their decided subset.
5. **The owner's starter candidate resolved exactly:** `typesafe/jev-router` is a listed model (list prices −1, router-priced; measured $0.00056/decision). No substitution was made. It performs at par with deepseek as a single (agreement .933 vs .925) and identically in the terra pair. One jev call errored — on a gold present_use span (1581760 eqA2, the held-warrant span); in the pair form an error is a non-concurrence and routes to readers, which the 15/16 single-model yield already reflects.

## Model register — every model and combination tried

Singles (106 spans each; latency = wall seconds per call including helper startup, sequential form):

| model | agree | agree PU | agree FF | missed PU | false PU | $/decision | $/filing | latency | filings/hr (seq) | routing yield |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash-1017 | .925 | .750 | .967 | 3/12 | 1/10 | 0.00030 | 0.0020 | 4.94 | 110 | 16/16 |
| typesafe/jev-router | .933 | .818 | .967 | 2/11 | 1/10 | 0.00056 | 0.0037 | 5.59 | 97 | 15/16 |
| openai/gpt-6.1-terra | .953 | .917 | .978 | 1/12 | 0/11 | 0.00213 | 0.0141 | 4.36 | 125 | 16/16 |
| anthropic/claude-fable-5.2 | .953 | 1.000 | .957 | 0/12 | 2/14 | 0.02702 | 0.1790 | 5.07 | 107 | 16/16 |

Combinations (cascade: stage-1 decides, state-bearing/conflicting spans escalate to claude, 10/106 escalated; agreement-of-two: decision stands only on exact concurrence, disagreement routes):

| combination | agree | missed PU | false PU | $/decision | $/filing | latency | filings/hr | routing yield |
|---|---|---|---|---|---|---|---|---|
| cascade jev→claude | .933 | 2/11 | 1/10 | 0.00315 | 0.0208 | 8.37 | 65 | 15/16 |
| cascade deepseek→claude | .925 | 3/12 | 1/10 | 0.00289 | 0.0192 | 5.42 | 100 | 16/16 |
| agree deepseek+terra | .960* | 0/8 | 0/8 | 0.00243 | 0.0161 | 5.47 | 99 | 12/16 |
| agree jev+terra | .960* | 0/8 | 0/8 | 0.00269 | 0.0178 | 8.25 | 66 | 12/16 |
| agree deepseek+claude | .960* | 0/9 | 1/10 | 0.02731 | 0.1810 | 5.99 | 91 | 13/16 |
| agree jev+claude | .960* | 0/9 | 1/10 | 0.02757 | 0.1826 | 8.47 | 64 | 13/16 |
| agree terra+claude | .971* | 0/11 | 0/11 | 0.02915 | 0.1931 | 5.66 | 96 | 14/16 |

\* agreement-of-two rows are scored on the concurred subset (101–102 of 106 spans); non-concurred spans are routed, not scored as errors.

## Adopted set (proposed — takes effect only with the CORE.md amendment)

- **Decision stage: agreement-of-two, typesafe/jev-router + openai/gpt-6.1-terra.** 0 missed / 0 false present_use on concurred spans at $0.0178 per filing (sampled density); 12/16 filings decided outright, 4/16 routed to readers with their non-concurred spans. deepseek+terra is the priced alternate (identical guard metrics, $0.0161/filing); jev is retained as the owner's named starter at par performance.
- **anthropic/claude-fable-5.2: escalation/audit only** — best single (0/12 missed PU) for spot-checking routed filings, not in the standing path at 10× pair cost.
- **Cascade form: not adopted** (finding 2).
- Packaging on adoption: a stream-side job form on the Colab standard session deciding filings as span maps land, its routing output feeding the reader queue. This report does not build it.

## Guard and limits of this pricing

- **Nothing here is adopted by this report.** Model decisions do not license INACTIVE and do not lighten read.coverage until the CORE.md amendment lands with this price on record.
- Gold present_use n=12 is small; the pair's 0/8 is a point estimate on concurred spans — the system's guard property comes from routing non-concurrence to readers, not from the point estimate.
- Per-type pricing beyond present_use/false_friend is nearly empty: the sampled Tier A spans contain almost no explicit non_use statements (1 historical_only, 1 potential_only, 0 non_use) — explicit non-use lives in Item 7A passages outside the candidate spans. A second panel drawn from Item 7A spans is required before the non_use type is priced at all.
- Routing yield is measured on sampled candidates (≤4 Tier A spans per active class, ≤2 per inactive class; 60 of 80 class groups had any Tier A candidate — cr frequently has none). Full span maps carry more candidates per class, so outright yield at stream scale will be lower and per-filing decision counts higher; both re-measure on the stream-side form.
- Filings/hour is the sequential single-caller rate at sampled density (6.6 decisions/filing) and includes per-call helper startup; a persistent stream-side caller removes the startup term and parallelises.
