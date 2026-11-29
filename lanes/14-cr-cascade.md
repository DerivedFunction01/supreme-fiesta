# Lane 14 — CR cascade

Goal: Credit class classification across eras; independent pricing of the phrase-triggered value-split forms for credit on the programme's prose population, to a build-ready phrase set with priced errors (parallel independent work with the Edgar classifier programme, diversification rule applies).

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's. CR's class core comes from acct-cik (battery/cr.json); the oracle panel carries no CR flag, so ground truth is the register alone. **Claim form of record (lane 13 mechanism, 2026-11-29; canonical-path form per commit fff2b3f):** claims run through the register store CLI in its canonical-path form only — `REG_DB=/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb python3 /home/hatch/workspace/derivative-user-lifecycle/register/reg.py check CIK FY` before any read (a filing the store names registered or claimed is not read), and the same form with `claim CIK FY --lane 14` takes the claim atomically in the store. A clone-local reg.py or store is not the register; the canonical store, not any checkout's tree, is the record. Deposits still land as per-filing files for lane 13's entry.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, cited rules, operative rules, records of record, owed items in checkable form. No state lines — pass results, prices, and gap enumerations live in the records named below, never restated here.

## Venue placement (owner directive via coordinator, 2026-11-29)

This lane's venue runs place on the light or idle peers — hp-envy and opal-delta-64 in the current fleet state — and never stack a new hits/counts wave on local-main while a peer sits idle; a new Colab session joins the rotation for the continuous waves when it appears. The rule binds placements this lane makes (the pass-3 venue run included); the CR-leaf fanout collection the FAS 133 draw waits on is lane 02's wave, placed under the same directive at that seat.

## Pass-3 binding inputs (operative form)

1. **Pre-133 CR is a specimen-priced cell, not a tree-priced one** (lane 03 mining, `mining/pre2001-pass1.md`). The CDS conjunction family is unvoiced in the era and the CDS phrase family near-absent; pass 3 reports pre-133 CR per specimen and quotes no tree recall for the era.
2. **The `cds` acronym is era-split; pre-133 it is a stripper, never a carrier** (lane 03 mining, adjudicated subset). Any tree carrying a cds leaf carries it era-split.
3. **Designated-anchor gates are era-bound** (lane 03 mining). Designated NEAR gates, cash-flow-hedge phrase evidence, dedesignation and AOCI-reclassification leaves are FAS 133+ forms only; any CR form priced post-2001 that leans on a designated gate states the bound where the form appears.
4. **The FAS 133-era CR cell is a hunt, not an absence** (SPEC §7 thin-cell rule). The cell stands in lane 13's draw specification as the CR leg's first target; drawn specimens enter unseen-unverified and convert through blind reads. Until the cell populates, pass 3 quotes no FAS 133 CR recall and carries any era price there as a specimen reading.
5. **Leaf-only false fires are conflict-queue specimens** (SPEC §7 conflict rule). The type specimens stand in `pricing/cr-pass2.md` (Cummins FY2016 plan-asset CDS, Sanmina FY2011 bare CDS, Annaly FY2018 stated practice). Where a future pass meets that shape against a register row, it is named to lane 13's conflict queue with both readings; the resolution deposits into the register and prices back into this lane's next pass report. No local fix-ups.
6. **Detectors spot; nothing chains** (SPEC §7). This lane's account is its CR spotting alone: CR-targeted forms, gold from the CR register rows, each stratum priced as its own detector. No pooled pre-filter, no cross-class elimination step; a tier-2 residue is reported as this detector's priced limit, not handed to a downstream chain.
7. **Feature extraction is ML's job once gold carries it — CR waits on the hunt** (SPEC §7). A below-floor cell contributes specimens, not features. No CR extraction runs until a CR cell reaches the §4 floor through the hunt; when one does, its extracted candidates enter this lane's tree priced per class, as any candidate does. The decision stage's rules are untouched.
8. **Derivation is by combination** (SPEC §7). Single features spot and propose; no single feature carries a state verdict. Pass 3 quotes no leaf price as a verdict — leaf numbers stand as inputs, and verdicts ride on priced combinations (unions, class-scoped conjunctions, NEAR gates).
9. **Named pass-3 forms.** Reversed-order protection-role phrases (the sold/selling/purchasing-protection order the priced forms miss), and the EFTS leaf runs for the participation forms against lane 02's store.
10. **The generator-space test extends to the credit/basket family** (owner generalization via coordinator, 2026-11-29). Basket default forms, credit-linked and basket index forms, and options-on-credit forms are each shaped phrase-or-NEAR by looseness and priced per era on this lane's side, seeded from the cr1 leaf list and the pass-2/3 prices. The `basket_default_swap` true zero stands as the reminder that generated ≠ firing: a generated form with no priced fire is reported as such, never carried as coverage. The family list is coordinated with lane 03 as its derivation list forms; this lane prices the family against the register and the collected store, per era, in combination form (input 8).

## Convergence standing form (SPEC §7)

The look is periodic and actuated. Lane 02 keeps the acct-cik module-list inventory current as a dated artefact; this lane re-looks against its comparison set of record **every hour**, run scripted (lane 02 builds the diff). A gap the hourly diff finds becomes an item for this lane and an entry in lane 13's growth queues — worked under the pricing discipline, not merely reported. Each pass report carries a reconciliation line (inventory version checked, gaps found or none) as the judgment layer over the hourly intake. Convergence sources the lists; it promotes nothing — acct-cik-derived material enters loose, and promotion stays per (term × class × era) on counts and adjudicated specimens.

**Comparison set of record** — every comparison for this lane runs against:
- **Primary:** `defs/cr_regex.py` (battery `cr.json`) — the CR module's context terms and generated instrument patterns.
- **Generation substrate:** `defs/derivatives_core.py` + `defs/shared_context.py` (battery `core.json`) — the pools cr_regex's instruments are generated from; a substrate change rewrites CR vocabulary without touching cr_regex.
- **Context layer:** `defs/gen_regex.py` (battery `gen.json`) — the class-independent generic/table/hedging-context patterns CR evidence is read against.
- **Vocabulary-triggered inclusion:** any other acct-cik module whose lists gain a term from this lane's priced vocabulary (the credit-default family, CDX/iTraxx/CMBX, the participation family, credit-linked/reference-entity forms) enters the set for that cycle, named in that cycle's line. The other class modules are not standing members.
- **Named exclusion, flagged:** `defs/exclusion_regex.py`, where acct-cik's strippers live, sits outside the battery extraction, so the scripted diff cannot see it; the stripper side is live for this lane (input 2). A scope gap for lane 02's inventory build to close or confirm out of scope.

## Waiting decision tree (owner ruling, 2026-11-29; standing form entering SPEC via lane 13 — cited there when it lands)

When this lane's primary work waits on a named input (the standing case: the FAS 133 CR draw waits on the CR leaves' fanout collection — cr1's landing), the wait fills with gold work in this order: **(1)** blind reads from lane 13's queues where bodies are held, CR/CP scarcity first — this lane's assigned stock under reader round 1 is the cr-residue filing, then further packets first-come in the queue's listed order; **(2)** draws under lane 13's draw specification where hit sets are draw-ready; **(3)** this lane's pass-3 priced inputs (binding inputs 1–9). A wait that idles while readable stock exists is a defect under the tree.

## Records of record

- **Pass reports (prices live here)** — `pricing/cr-pass1.md`, `pricing/cr-pass2.md` with `pricing/cr-pass2-results.json` and `pricing/cr_pass2.py`.
- **Convergence look record** — `pricing/cr-convergence-20261129.md` (first look; later looks land as dated records alongside it).
- **Lane verdict of record** — `RECONCILIATION.md` §1.
- **Gold** — `register/knowns.csv`; register rules in force — `register/RULES.md`, `register/CORE.md`, `register/MODELS.md`.
- **Reference inventory** — `battery/cr.json`, `battery/core.json`, `battery/gen.json` (extracts of the comparison set above; lane 02's dated inventory artefact supersedes as the checked version when it lands).

## Owed items (checkable; each names its discharging record)

- **Pass 3 report** — reversed-order protection-role pricing, EFTS participation leaf runs, the credit/basket generator-space family priced per era (input 10), per-era account in the form inputs 1–4 bind, reconciliation line. Discharged by: `pricing/cr-pass3.md` committed.
- **Convergence candidates priced** — the first look's inventory → lane gaps (reference obligations, the full credit-linked noun set, recovery rates, credit slope/curve/tranche) priced as pass-3 candidates, entering loose. Discharged by: their prices or named deferrals in `pricing/cr-pass3.md`.
- **Hourly look intake worked** — each gap from lane 02's scripted diff taken up as a lane item and a lane 13 growth-queue entry. Discharged by: the disposition lines in the next pass report's reconciliation line.
- **Conflict routing** — any future leaf-only false-fire shape against a register row named to lane 13's conflict queue with both readings. Discharged by: the queue entry in lane 13's records and its resolution priced into the next pass report.
- **FAS 133 hunt participation** — this lane's specimens and readings routed into lane 13's CR-leg draw as it executes. Discharged by: lane 13's draw record and the register rows it converts, read back in the next pass report.
- **Residue reads (idle-time standing form, coordinator 2026-11-29)** — when this lane idles on venue results, take blind packets from lane 13's residue queue (worklist `scratch/stream/seen/residue.jsonl`, packets under `scratch/stream/seen/packets/`) in scarcity order, CR/CP cells first, read under the register's blind protocol, deposits routed back through lane 13 per filing. Own pass work keeps priority. Discharged per packet by: lane 13's deposit record for that filing.
