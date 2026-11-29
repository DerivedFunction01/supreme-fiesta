# Phase-2 run plan — the decision stage across the oracle panel CSV

**Findings first.** The stage that runs is the pinned classifier (Jev 1.14, `/api/alpha/decisions`, form C — rules in state), priced on the decoded fixed panel at agreement .981, zero missed present-use, one false present-use, 91/106 accepted at the bar with zero accepted errors, $0.000109 per decision (MODELS.md, commit 4b58415). The population is 264,257 firm-years in three bands, measured on the CSV itself: a disagreement band of 28,114 (the panel's roll-up and its class flags conflict), a near-threshold band of 41,106 (consistent, exactly one class flag), and a remainder of 195,037. At the measured span rate (~6.4 spans per firm-year, ~1.7M decisions) and the form-C price, the whole run prices at ≈ $186 of model spend — inside the key's remaining $5.97 many times over; the binding constraints are the key's expiry (2026-12-29) and endpoint throughput, not money. Prices in this plan are measured-basis estimates; the Estimates discipline of the spec's supervision rules governs any restatement.

## 1. Trigger

Execution starts when both readings are on record, and not before:

- **(a) Stage price on record** — met 2026-11-29: form C priced on the fixed panel (above).
- **(b) Out-of-sample price landed** — the enlarged panel (rules frozen at the register version then current, filing-level roll-up) has run and its accepted-error rate at the bar is recorded in MODELS.md without revoking the adoption.

The lane-13 seat reads (a) and (b) off MODELS.md / RULES.md and declares the trigger met in `lanes/13-gold-register.md`; the coordinator countersigns at the programme seat. No new owner go is required past the trigger — this plan is the commission.

## 2. Session move

On the trigger, the run consolidates onto **one High-RAM Colab session**: stream (extraction) and the decision stage co-located and pipelined — spans flow from extraction to decisions session-side, with no VM round-trip and no VM-side extraction at any point. The standard session (teal-delta-62) is taken down as a named step owned by the venue seat, authorised by the trigger. Readers flip role: from adjudicators to **verifiers**, sampling accepted decisions at the rate §5 derives.

## 3. Throughput shape

Measured basis, stated not assumed: the stream processed 60-filing segments in minutes on standard sessions; the decision stage measured 6.1 s per call at 8-way concurrency on the panel run (≈ 47 decisions/min), with single unloaded calls at 1–2 s — the endpoint's concurrency ceiling, not the classifier, is the unknown. Per filing the two stages are roughly balanced (~6.4 spans × the decision rate vs the stream's per-filing extraction). The pipeline is sized to the slower stage as measured at execution: step 1 of the run is a concurrency probe (8 → 16 → 32) on one shard to find the endpoint's real ceiling, and the run's parallelism is set from that reading. At the panel rate with no probe gain, 1.7M decisions is ~25 days of wall-clock — which is why the band order (§4) puts the decision-relevant mass first and why the probe is a gating step, not an optimisation.

## 4. Work order and tranche accounting

Tranches in band order; each tranche closes with a spend + coverage account to the coordinator chat before the next opens:

| Tranche | Band | Firm-years | Est. decisions | Est. spend | Ceiling |
|---|---|---|---|---|---|
| 1 | Disagreement (user ≠ any class flag) | 28,114 | ~180K | ~$20 | $40 |
| 2 | Near-threshold (consistent, single-flag) | 41,106 | ~263K | ~$29 | $60 |
| 3 | Remainder | 195,037 | ~1.25M | ~$136 | $300 |

Every label the stage produces carries decision-stage provenance (model id, form, register version, probability) and is **never merged into gold** — Phase-2 output is a separate labelled population.

## 5. Verification at production scale

- **Sampled verification:** readers verify a random sample of each tranche's accepted decisions. The first tranche's sample is the larger of 20 spans or 25% of its accepted band (p in [0.80, 1.00)) — the manual-verification form already adopted. After each tranche, the sampling fraction is re-derived from the accumulated verified accepted-error rate: any verified **missed present-use** doubles the next tranche's fraction and pauses the run for a rules pass; the fraction may halve only after three consecutive tranches with zero verified accepted errors, and never below the 20-span floor.
- **Disagreement band at 100%:** every filing in tranche 1 whose stage roll-up changes its panel reading is reader-verified whole.
- **Priced misses:** verified-wrong accepted decisions are priced misses, recorded against the rule they sit on (RULES.md resolution rule).
- **Pause rule:** a tranche whose verified accepted-error rate exceeds 2% pauses the run; the affected tranche's residue returns to readers and the run resumes only on a recorded rules amendment or a coordinator ruling.

## 6. Residue routing

To readers, in this priority: (i) **below-bar** spans (max outcome probability < 0.80); (ii) **conflicting** spans — duplicate text copies deciding differently across a filing's document set (R-S4: an extraction signal, recorded, never averaged); (iii) **residue-heavy** filings (more than half a filing's spans below bar). Residue is adjudication work in the ordinary lane form, not a model escalation — there is no model escalation in this portion.

## 7. Budget and stop conditions

- **Ceilings:** per-tranche as tabled; overall model-spend ceiling **$400**. A ceiling breach stops the run at the tranche boundary and reports — it does not borrow from the next tranche.
- **Key expiry 2026-12-29:** key state (spend, remaining, expiry) is read at every tranche boundary. The band order is the mitigation: the disagreement and near-threshold bands — the mass that changes decisions — complete first, so an expiry mid-run degrades only remainder coverage. A replacement key is an owner action; the plan names it rather than assuming it.
- **"Done" is a coverage statement, not completeness:** the run closes with, per band — firm-years processed of total, decisions accepted / routed to readers / verified, verified error rate, spend against ceiling. Coverage short of a band's full population is reported as coverage, never as the band being done.
