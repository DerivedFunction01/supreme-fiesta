# Supply spec — the combined goal, stated once

**The goal: the supply of processed filings into gold is continuous until the conditions below are met, and nothing idles while any of them is unmet.** Two filling forms feed the one register: the CSV strategy (the stage processing the panel population toward its cap) and pool filling (the drain pool the reader threads empty). This spec is their combined statement; CSV-RUN-PLAN.md carries the run's mechanics and the decision stage's doctrine, STRATEGY-SPEC §7 the strata's rules, and the acct-cik checklist the coverage account they jointly serve.

## Leg A — the CSV strategy (cap form)

Population: the panel CSV, 264,257 firm-years. The stage does not run all of it; the strategy derived from the CSV's own bands (owner discussion):

- **Disagreement band — 28,114 firm-years, run whole.** Panel roll-up vs class flags conflict; no alignment carries it. This is the hard floor.
- **Near-threshold band — 41,106 firm-years, run selectively.** Exactly one class flag; the stage decides where calibrated EFTS disagrees or hit mass is thin — expected ~20K of the band, the fraction measured by the §0 join.
- **Consistent remainder — 195,037 firm-years, not run.** Carried on panel × EFTS × gold alignment with its error priced on gold, plus a stratified verification sample (thousands of firm-years, stratified on hit mass) keeping that error measured.

**Volume: the OpenRouter key is the budget (owner ruling, superseding the funded form of the same morning).** The band strategy above stands as the draw's stratification (the disagreement band weighted first, the near-threshold band next), and the feed spends **freely but efficiently until the key is exhausted** — the key's balance is read from the provider at use, never stated in this spec. No numeric volume target and no spend bound binds a fire: the earlier forms (50K-cap / 28K-floor; then ~4,000 firm-years or $8.00 of Leg A spend with ≈$0.73 reserved for Leg B) stand superseded in the record, not in force. The one guardrail is the instrument set: **decision models only — the picked keeper set (Jev 1.14, Liquid d1.2, Liquid d1.2-ultra); no generative LLMs under any budget posture.** Efficiency is the standing discipline inside the freedom: mechanism tests price at the smallest population that can falsify them (the batch-2 cap-enforcement proof fired at a $0.05 cap before the production fire), and the batch's money is spent on decisions, not plumbing validation. Draw form: picked up from the CSV **at random, stratified** (era × class × band × instrument), continuously — the feed never waits for a wave, a batch boundary, or a reader. Vehicle: the batch feed, each batch's driver cap set at that batch's measured price as the accounting form, spend reported per batch account against the key's balance.

## Leg B — pool filling (the drain pool)

Packets issue **unmarked** into the drain queue; reader threads drain the pool; the pool is stocked from five sources, in the waiting order:

1. **Counts-gated hunt draws** — the scarcity order (CP and CR positives first, then the tail forms, EXITED_YE as its own stratum), sized on the 30/100 form per cell.
2. **Stage residue** — every batch's below-bar and residue spans issue as reader packets in the movement the batch completes; a batch's residue never gates the next batch.
3. **Verification-stratum samples** — per census cycle: Tier O at the greater of 24 filings or 5% of stored cells (~76 at the last tier census), Tier S at the greater of 12 or 10% (~44), Tier D read entire; drawn at random, seed at the register seat only, indistinguishable at claim.
4. **Disagreement orders** — gold × finalized-EFTS contradictions: gold ACTIVE against a silent finalized family in full; gold INACTIVE against position-bearing hit evidence sampled at the cycle rate; gold EXITED and dedesignated flags in full.
5. **Capture completions and audit re-reads** — completed document sets re-issued as packets on landing.

Pool discipline: hunt draws fill above drain fill; an idle reader thread while the pool can be stocked is a supply gap at the register seat, cured the same hour it is named; a stratum that cannot run for want of stock is a queue-stocking defect at the register seat under the same rule.

## Conditions — the goal is met only when all four hold

1. **Volume**: the stage feed has run until the OpenRouter key is exhausted (its balance reported per batch account), band coverage stated per band; no numeric target binds the condition.
2. **Floors**: every era × class cell stands at its §4 floor on the register census, or carries a staffed draw in flight against it (the checklist's Section 1 account).
3. **Verification**: the current store census's verification cycle is fully issued and its per-tier error rates reported.
4. **No idle supply**: no reader lane stands idle for want of packets while conditions 1–3 are unmet.

## The watchdog — deterministic

The watchdog is a deterministic checker, not an agent: it evaluates the whole test from records and prints one JSON verdict. A hook polls it every 15 minutes and wakes an agent only to deliver the alert the verdict calls for; no agent turn runs on a quiet poll.

The test reads the register's standing faces: gold lives in the published bucket register (register/PUBLISHED.md carries its published face in this repo), and the working knowns register rides the catalog on the bridge bucket under register/knowns-catalog.json, whose in-repo manifest is the movement face every gold entry updates. **Stall** = the knowns catalog unchanged for ≥15 minutes (manifest change time). **Conditions**, each a pure function of the records: the processed firm-year count (gold filings ∪ stage-store filings) is reported as a figure and binds nothing — the volume condition is the key's exhaustion, which the watchdog cannot read, so it stands outside the stall test; floors = era × class cells below 30 ACTIVE positives on the register's head states; verification = the current cycle marker the register seat writes when it issues a cycle, carrying the current stage-store build's identity with issued=true; idle supply = zero claims outstanding in the register while any other condition is unmet. **If stall holds while any condition is unmet, the alert fires** naming the unmet conditions with their figures. A changed catalog, a met goal, or an inconclusive poll (a locked register store) stays silent. The watchdog reports stalls; it does not itself stock the pool — stocking is the register seat's standing work under Leg B.

## GOLD PIPELINE PACING - standing form (owner order; coordinator-seat form of the same date)

1. PACKET SUPPLY IS THE REGISTER SEAT'S CONTINUOUS DUTY. Stock issues ahead of reader demand, never just-in-time behind a draw closing. Readers idle while issuable stock exists or can be issued is a packet-supply defect at this seat, named as such in the account where it occurs. Specimen of record: one stocked reader lane only (lane 14 capture-gated on the FAS 133 draw closing; the vocab draw's 120 packets unissued until 11:14); 13 filings read in two hours against lane 08's 40 filings in ~35 minutes once packets issued.
2. DECISION-MODEL RUNS ARE CONTINUOUS. Fully decided filings stage as blind packets immediately (verification-on-completed), never batch-gated. A dead driver with no fresh heartbeat is reported UNKNOWN at this seat in the interval it is found (liveness form) - specimen of record: batch 2's 10:19 EST death sat ~3 hours unreported.
3. DIVERSITY SHORTFALL IS NOT A STALL BASIS. Sub-floor cells hold nothing: readers read the stock that exists, the model decides the spans that exist. Each thin cell is a targeted selection/hunt draw at this seat, named and priced in the account.
4. MEASURES IN EVERY ACCOUNT, from the records: (a) readers active vs idle, by lane; (b) packets issued vs awaiting read, by pool; (c) decision-model decisions landed in the interval, with spend. An idle-reader interval with unissued stock is reported as the supply defect it is, in that account.

## FLEET PLACEMENT - standing form

Placement for the continuous work — batch completions, successor batches, the staging build, draw captures — is validated fresh at fire time from the live route measures: the venue up and fitting at that moment takes the placement, an idle one preferred. No venue's standing state is stated in this spec, and no placement waits on a venue named here. Venue disk headroom is a pacing constraint on the pipeline: staging sizes against the headroom measured at fire time, and accounts name footprint pressure when it binds — as a pacing fact in the measures, never as a stall basis. The decisions measure names each batch's venue from its run record.
