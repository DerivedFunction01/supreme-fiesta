# Phase-2 run plan — the decision pipeline across the oracle panel CSV

**Findings first.** Phase 2 converts the reader bottleneck into a pipeline: the stream produces span maps, the decision stage decides them, and readers touch only residue — below-bar spans, conflicting duplicates, residue-heavy filings — plus the verification sample. The reader count stops being the sizing variable; throughput is pipeline-bound by construction. The population is 264,257 firm-years in three bands measured on the CSV itself: disagreement 28,114 (the panel's roll-up and its class flags conflict), near-threshold 41,106 (consistent, exactly one class flag), remainder 195,037. At the measured span rate (~6.4 spans per firm-year, ~1.7M decisions), the full run prices at **$78–$186 of model spend depending on instrument** — money is not the binding constraint at any tier below; the binding constraints are the OpenRouter key's expiry (2026-12-29) and per-model API throughput ceilings, both priced below. The adopted instrument is Jev 1.14 (form C, $0.000110/decision, agreement .981 on the fixed panel, verification-pass-backed); the census priced three co-leaders at the same .981 — Liquid d1.2 ($0.000046), Liquid d1.2-ultra ($0.000096), Microsoft Decision-1.1 ($0.000104) — and the instrument for the run is re-taken on the enlarged panel's out-of-sample price, with the tier table below priced at the two ends of the credible range (Jev and d1.2). Every rate in this plan is a measured one, with its measurement named; estimates follow the Estimates discipline of the spec's supervision rules (cited here, not restated).

## 1. The pipeline (the headline)

| Stage | Work | Measured rate | Measurement |
|---|---|---|---|
| **Stream** | Filing → linearized text → candidate span map (venue-side only, never the Muse VM) | ~3 firm-years/min per session (coarse end-to-end bound) | Seg runs: 60-filing segments processed on standard Colab sessions; the seg3 resume's full venue round-trip was ~19.6 min for 60 filings including launch and collect |
| **Decision stage** | Span map → typed decision + per-type probabilities, per span, independent calls | ~79 decisions/min per 8-worker client process (Jev and d1.2 alike); ~12 firm-years/min per process at 6.4 spans/firm-year | Derived from the fixed-panel census runs: per-call latency medians 5.7–6.0 s at 8-way parallelism, all models in MODELS.md's census table |
| **Readers** | Residue + verification sample only | Sized by the residue fraction, not the population: on-panel, 15/106 spans (14%) sit below the bar and route; the verification sample adds the §6 fraction of the accepted band | Fixed-panel calibration (form C) and the CORE.md manual-verification form |

**The slowest stage at the planned concurrency is the stream.** One decision process consumes span maps at ~12 firm-years/min; one stream session produces ~3/min — the pipeline needs roughly four streaming sessions per decision process to keep the stage fed. Streaming sessions are the cheap, parallel resource (standard Colab sessions, shard packages already built: 873 cases, cik mod 8), so the run streams ahead into a span-map buffer and the decision stage never starves; the fine stream rate is measured in the run's first hour and the session count is set from that measurement. The decision stage's own ceiling is per-model and real — the census measured Gemini Decision 1 refusing 63 of 106 calls (HTTP 429) at 8-way concurrency — so the run opens with a concurrency probe per instrument (8 → 16 → 32 workers, then multi-process) — **the probe is not a gate on the run's start**: it measures three things (the single-process rate, per-venue multi-process scaling, and the provider's aggregate ceiling where 429s begin), and its output sets the shard and client count, not whether the run proceeds. The run starts sharded; the probe's numbers tune the split. The only serial links in the pipeline are the true dependencies: dedupe before spend (R-S4), a filing's roll-up after its own spans, a tranche's verification after its decisions. Span decisions themselves are fully parallel; the band order in §4 is a priority order against the key expiry, not a gate between bands.

## 2. Trigger

The system builds; the run waits. The scaffold and dry-mode work proceed, but the corpus run does **not** fire on the adoption plus a budget alone — budget availability never fires the run. Execution starts when every reading below is on record, and not before:

- **(a) Adoption** — met 2026-11-29: the typed-decision stage is adopted in CORE.md, instrument typesafe/jev-1.14 pinned, form the assembled prompt at the register version then current.
- **(b) Gold completion**, as the lane record defines it — the gold register's adjudicated state against the SPEC §4 era × state floors, read off `lanes/13-gold-register.md` and `register/knowns.csv`.
- **(c) Enlarged panel landed, with the falses dispositioned.** Every false class the pricing has named leaves the enlarged panel with a disposition on record — a rule amendment adopted on that panel's price, or a named priced miss with its measured rate that the run carries as a known cost. An undispositioned false class blocks the trigger. The named classes: the AOCI residue span (contained by R-D2 v2, not flipped — its enlarged-panel read decides whether containment is the final form); the era-prose frontier (ADM fx — the R-D4 era-clause candidate, adopted or rejected on that price); the boilerplate/potential boundary (R-D3, the verified-error carrier); the swap-participation CR form (the participation-protection amendment candidate, incl. its risk-participation-agreement specimen); and the trigger-gated form variants (adopted on result preservation, or rejected on their price).
- **(d) Samples sized to carry the run.** The enlarged panel states its per era × class sample counts for the cells the run's verification leans on; the instrument re-take among the four .981 rows is taken on those samples; and the verification sampling rates are re-derived from the enlarged panel's verified error — not from the 106-span fit. Running the whole corpus to discover an error the samples would have shown is the failure this condition exists to prevent.
- **(e) A budget tier** (§5) funds the run.

The lane-13 seat reads (a)–(e) off MODELS.md / RULES.md and declares the trigger met in `lanes/13-gold-register.md`; the coordinator countersigns at the programme seat. No new owner go is required past the trigger — this plan is the commission.

## 3. Fleet shape

Concurrency is maximised across the available venues, not sized to one session:

- **Stream shards** run across the fleet's sessions — Colab standard sessions (shard packages, cik mod 8) plus the consolidated session below — each producing span maps into the shared buffer.
- **The consolidated run** (stream tail + decision stage + roll-up) sits on **one High-RAM Colab session**, pipelined session-side with no VM round-trip and no VM-side extraction at any point.
- **Decision clients** run as parallel processes across **MSI, hp-envy, and the High-RAM session**, each sustaining the per-process rate the concurrency probe measures; per-venue throughput is measured in the run's first hour and the client split is re-stated from that measurement in the first tranche account.
- **The instrument is a sharding dimension**: the run's shards are (instrument × venue) pairs, because each provider's rate ceiling is independent — the run parallelises *across* the bar-meeting decision models, not within one model's limit. Default mix from the census prices: **Liquid d1.2 carries the majority shard** (cheapest bar-clean row: .981, 0 false present-use, 92 accepted / 0 errors, $0.000046); **Jev 1.14 runs a parallel shard** on its own provider ceiling (the incumbent: the AOCI-clause price .991, the cleanest calibration strata, $0.000110); **Liquid d1.2-ultra is the overflow shard**, activated if the first-hour probe shows Liquid's ceiling is per-model rather than per-org (best clean yield, 98/0, $0.000096). **Microsoft Decision-1.1 is held out of accepted flow** — its near-flat calibration put 1 error inside its accepted set on-panel — as a qualified row: it joins only if the enlarged panel cleans its strata, or at a raised accept threshold with doubled verification sampling. Gemini Decision 1 stays excluded on its rate evidence. Blended price at a 60/40 d1.2/Jev split ≈ $0.000072/decision ≈ **$122 for the whole run**, against $78 single-instrument (rate-capped) and $186 Jev-only; the probe re-derives the shares from measured per-provider ceilings, and the enlarged panel's instrument re-take can re-weight them.
- **Provenance is per instrument, never pooled**: every decision row the run emits names its instrument (model id, form version, provider route) alongside the stage provenance the adoption requires. Verification sampling stratifies **by instrument**, so each model's verified error rate accumulates on its own line; the adoption's pause rule applies per instrument — a verified present-use miss pauses that instrument's flow for the affected class × era, not the run's. The closing coverage statement reports per-instrument coverage and verified error alongside the per-band statement.
- The standard session teal-delta-62 is taken down at the trigger as a named step owned by the venue seat, authorised by the trigger.
- Readers work the residue queue from wherever they run; their throughput sizes only the residue drain, never the run.

## 4. Work order

Bands in priority order (a priority against the key expiry, not a serial gate — tranches overlap as the pipeline allows; each tranche still closes with its own spend + coverage account to the coordinator chat):

| Band | Firm-years | Decisions (at ~6.4/fy) | Spend at Jev $0.000110 | Spend at d1.2 $0.000046 |
|---|---|---|---|---|
| Disagreement (user ≠ any class flag) | 28,114 | ~180K | ~$20 | ~$8 |
| Near-threshold (consistent, single-flag) | 41,106 | ~263K | ~$29 | ~$12 |
| Remainder | 195,037 | ~1.25M | ~$137 | ~$57 |
| **Full run** | **264,257** | **~1.7M** | **~$186** | **~$78** |

Every label the stage produces carries decision-stage provenance (model id, form, register version, probability) and is **never merged into gold** — Phase-2 output is a separate labelled population.

## 5. Budget tiers

The owner can raise the OpenRouter budget; the run is priced at tiers so the choice is a coverage choice, not a guess. Wall-clock assumes the planned fleet aggregate of ~630 decisions/min (eight client processes at the measured per-process rate), subject to the opening probe. **The single-stream basis is labelled as such**: one client process at ~79 decisions/min multiplies every figure below by eight (the full run on a single stream is a weeks-scale number, ~15 days of continuous deciding) — that figure prices one stream, never the run. The plan's expected duration is re-derived from the aggregate probe and stated per band in the first tranche account.

| Tier | Budget | At Jev: decisions / coverage | At d1.2: decisions / coverage | Wall-clock (fleet) |
|---|---|---|---|---|
| **0 — key remainder** | ≈ $5.77 | ~52K decisions ≈ 8.2K firm-years (29% of the disagreement band) | ~125K decisions ≈ 19.6K firm-years (70% of the disagreement band) | ~3.3 h at d1.2's purchase |
| **1** | $25 | ~227K — disagreement complete + 18% of near-threshold | ~543K — disagreement + near-threshold complete + 8% of remainder | ~14 h |
| **2** | $50 | ~455K — both priority bands complete | ~1.09M — priority bands + 51% of remainder | ~29 h |
| **3** | $100 | ~909K — priority bands + 37% of remainder | **full run** ($78) inside the tier | ~45 h |
| **Full** | $186 (Jev) / $78 (d1.2) / ≈ $122 blended at the default 60/40 instrument mix | 264,257 firm-years, all bands | same | ~45 h |

Per-tranche ceilings from the original accounting stand as stop lines inside whichever tier funds the run (disagreement $40, near-threshold $60, remainder $300, overall $400): a ceiling breach stops the run at the tranche boundary and reports — it does not borrow from the next tranche.

## 6. Verification at production scale

- **Sampled verification:** readers verify a sample of each tranche's accepted decisions. The first tranche's sample is the larger of 20 spans or 25% of its accepted band (p in [0.80, 1.00)) — the manual-verification form already adopted in CORE.md. After each tranche, the sampling fraction is re-derived from the accumulated verified accepted-error rate: any verified **missed present-use** doubles the next tranche's fraction and pauses the run for a rules pass; the fraction may halve only after three consecutive tranches with zero verified accepted errors, and never below the 20-span floor.
- **Sampling form (owner specification, 2026-11-29) — diversity-stratified, every sample manually passed.** The enlarged panel's draws, and the run's per-wave verification draws by inheritance, are stratified across **era × class × band × instrument** — not proportional-only — and deliberately include the tail: the named false classes' specimens and their neighbouring shapes (era prose, participation-protection forms, AOCI residue rows, boilerplate-boundary spans) are sampled on purpose, not left to a random draw that would drown them in the common shapes. Per-stratum counts are stated in the panel record, so a price's sample basis is auditable cell by cell. **Every sampled span and filing gets a manual pass** — reader-verified under the existing blind protocol; the manual pass is what makes the enlarged panel's prices verified prices rather than stage self-reports. In the run's draws, diversity runs across instruments as well as bands, so each instrument's verified error accumulates from a diverse draw, not from whichever spans its shard happened to surface; EFTS-disagreement cells stay verified at 100%.
- **Disagreement band at 100%:** every filing in the disagreement band whose stage roll-up changes its panel reading is reader-verified whole.
- **Priced misses:** verified-wrong accepted decisions are priced misses, recorded against the rule they sit on (RULES.md resolution rule).
- **Pause rule:** a tranche whose verified accepted-error rate exceeds 2% pauses the run; the affected tranche's residue returns to readers and the run resumes only on a recorded rules amendment or a coordinator ruling.

## 7. Residue routing

To readers, in this priority: (i) **below-bar** spans (max outcome probability < 0.80); (ii) **conflicting** spans — duplicate text copies deciding differently across a filing's document set (R-S4: an extraction signal, recorded, never averaged); (iii) **residue-heavy** filings (more than half a filing's spans below bar). Residue is adjudication work in the ordinary lane form, not a model escalation — there is no model escalation in this portion.

## 8. Stop conditions and the meaning of done

- **Key expiry 2026-12-29:** key state (spend, remaining, expiry) is read at every tranche boundary. The band priority is the mitigation: the disagreement and near-threshold bands — the mass that changes decisions — complete first, so an expiry mid-run degrades only remainder coverage. A replacement key is an owner action; the plan names it rather than assuming it.
- **"Done" is a coverage statement, not completeness:** the run closes with, per band — firm-years processed of total, decisions accepted / routed to readers / verified, verified error rate, spend against ceiling. Coverage short of a band's full population is reported as coverage, never as the band being done.
