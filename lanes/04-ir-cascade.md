# Lane 04-ir-cascade — IR cascade

Goal: Interest-rate class classification across eras.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, standing rules by citation plus this lane's operative rules, records of record, and owed items in checkable form. No state lines — findings and metrics live in the pass reports, the register, and the reconciliation record, never restated here.

## Records of record

- **IR pass reports** — `pricing/ir-pass1.md`, `pricing/ir-pass2.md`, `pricing/ir-pass3.md`, with their data files (`pricing/ir-pass1-data.json`, `ir-pass2-data.json`, `ir-pass3-data.json`, `ir-pass3b-data.json`); per-doc fired sets are deposited in the pass-3 data file.
- **Instrument-form satisfaction supply** (lane 13's account) — `pricing/ir-form-satisfaction.csv` / `pricing/ir-form-satisfaction.md`, built by `pricing/build_ir_form_satisfaction.py`; existence counts at `pricing/ir-form-existence-counts.json`.
- **Register state** — `register/knowns.csv`, `register/counts.csv`; rules in force — `register/RULES.md` (R-B1 v2, R-D2 v2, R-B8 bind this lane), `register/CORE.md`.
- **Reconciled programme state** — `RECONCILIATION.md`.
- **Convergence inventory of record** — `harvest/acct-cik-inventory-2026-11-29.md` (lane 02); hourly diffs in `harvest/acct-cik-diffs/`, gaps in `harvest/acct-cik-growth-queue.csv`.

## Operative rules (this lane)

- **Detectors spot; nothing chains** (SPEC §7): the IR tree's account is its IR spotting alone, per era. Derivation is by combination — combinations are priced as units on their own spotting; single-feature prices are inputs, not verdicts. No elimination rounds; nothing downstream refines a pooled detection into class verdicts.
- **Conflicts are specimen orders**: a tree reading against the register, the panel, or the stage is named (accession, class, both readings, source) and read whole or routed to lane 13's conflict queue — never resolved inside the pass that found it.
- **Thin cells**: every IR ACTIVE cell is sub-floor, so a threshold or frontier claim on a cell is a specimen reading. This lane's one targeted family is the AOCI residue (R-D2 v2: AOCI corroborates present use only for a live hedge outstanding at year-end; a bare reclassification row never grounds present use).
- **Caps and floors exist for IR** (owner correction, 2026-11-28): the instruments stay in the tree as leaves on their terms alone — no verbs or other phrases as leaf conditions; separating them from their false friends is combination/exclusion pricing.
- **Era-bound forms**: designated gates are era-bound and do not carry into pre-133; pre-133 pricing runs on lane 03's per-FY splits (mining/pre2001-pass1), anchored on swap × notional NEAR 20. The era's CCIRS surface is "interest rate and currency swaps" — a named combined form under R-B1 v2's naming clause.
- **Generic instruments require context** (owner rule): bare swaps/forwards/futures price only in combination with class context; the carrier set's class-scoped anchors are the context form. Pass reports show any generic form in that form only.
- **Candidate intake**: lane 03's extraction emits candidate IR leaves when a cell reaches its counted floor; they enter the tree only priced on this lane's own sample, as any candidate does. Standing candidate: "rate swaps" (lane 03 KMeans pass 1) — prices in pass 4 as a combination input; the shared held-out pricing over all emitted candidates runs in lane 03's pass-2 harness.
- **ML diversity** (owner, 2026-11-29): extraction and draws are stratified by instrument-form family so the pipeline does not collapse to the plain-swap family. The strata are the form families of `pricing/ir-form-satisfaction.csv`; per-family quotas in draws, novelty tracked per family in lane 13's satisfaction account, and a candidate pool whose form distribution collapses to one family is corrected by stratified drawing, not post-hoc filtering.
- **Form existence** (owner, 2026-11-29): EFTS settles whether a named form exists — a form with EFTS presence and zero gold is a draw target; a form with neither is a vocabulary ghost, struck from generator lists rather than drawn against. Existence counts ride lane 02's harvest form.
- **Waiting decision tree** (owner, 2026-11-29): when this lane's primary work waits on a named input, the wait is filled in this order — the tree is the actuation; a wait that idles while readable stock exists is a defect under it. **If** a wave, a venue slot, a capture, or any named input is awaited, **then**: (1) blind reads from lane 13's queues where bodies are held — residue packets first, scarcity order CR/CP, deposits through lane 13; (2) draws under lane 13's draw specification where hit sets are draw-ready — this lane's named targets are the pre-2001 ir ACTIVE cell and the ir EXITED cells, sized 30 floor and pushed to 100 where the lane is idle and the pool carries it, paired strata scaling under selection symmetry, shortfalls stated in the draw's accounting; (3) this lane's priced pass-4 follow-ons. Lane 13 is entering the standing form in SPEC; this lane cites it when it lands.

## Venue placement (owner directive via the coordinator, 2026-11-29)

This lane's venue placements spread across the fleet — no wave serializes on a single venue. Light or idling venues take placements first (opal-delta-64 and hp-envy at the current measure); a new Colab session joins the rotation when it appears. File locality is not a stated constraint anywhere in this lane's plans: payloads move by the transport of record — `git@github.com:DerivedFunction01/supreme-fiesta.git` plus branch-on-origin — with the adapter's upload seam where it is the shorter path. The venue-resident sets this lane's finished runs consumed where they sat (the staged fixture parts on local-main) are historical facts about those runs, not standing dependencies — any re-fire carries its payload by transport or upload and places per this rule. The venue-only rule stands unchanged: no EFTS/SEC fetch or compute on the agent VM.

## Relevant acct-cik set — first look / scoping pass (2026-11-29)

Named against lane 02's inventory (`harvest/acct-cik-inventory-2026-11-29.md`, edition of record for this lane's hourly convergence look; the scripted diff runs against this set). The look is actuated: a gap becomes an item for this lane and an entry in lane 13's growth queues. Each pass report carries the reconciliation line (inventory date checked, gaps found or none) as the judgment layer over the hourly intake.

- **Class library (primary):** `defs/ir_regex.py` — the IR class library, this lane's direct counterpart.
- **Core composition:** `defs/derivatives_core.py`, `defs/derivative_lib.py`, `defs/regex_lib.py` (builders).
- **Shared context the IR forms price against:** `defs/shared_context.py` (subjects, determiners, comparison phrases), `defs/verb_core.py` + `defs/verb_regex.py` (verbs are context, not leaves), `defs/exclusion_regex.py` (false-friend forms — the cap/floor NOT work), `defs/prefiltered_lib.py` (EvidenceReason/NoiseReason taxonomy), `defs/acct_std.py` (accounting-standard context), `defs/regul.py` (regulatory context), `defs/table_definitions.py` (position-table forms), `defs/refer.py` (exhibit/reference nouns).
- Out of set (other lanes'): the fx/cp/cr/eq/crypto class libraries and gen/trading/misc/contract modules, except where a specimen's cross-class prose names them (R-B1 v2's CCIRS form is shared with lane 05's set).

## Owed items (checkable form)

- **IR pass 1** — DISCHARGED: `pricing/ir-pass1.md` + `pricing/ir-pass1-data.json`.
- **IR pass 2** — DISCHARGED: `pricing/ir-pass2.md` + `pricing/ir-pass2-data.json`.
- **IR pass 3 (+3b)** — DISCHARGED: `pricing/ir-pass3.md` + `pricing/ir-pass3-data.json` + `pricing/ir-pass3b-data.json`.
- **Instrument-form satisfaction supply** — DISCHARGED: `pricing/ir-form-satisfaction.csv` / `pricing/ir-form-satisfaction.md` + `pricing/ir-form-existence-counts.json`, delivered to lane 13 for the instrument-grain extension of `pricing/gold-satisfaction.md`.
- **IR pass 4 — DISCHARGED by record** (`pricing/ir-pass4.md` + `pricing/ir-pass4-data.json`): the tiered cascade priced on the coordinator's Tier-2 pick (≥2-anchor w35 precision gate, any-anchor w20 recall tier, carrier floor); decision-stage separation priced against the tiers (16 carrier-fired INACTIVE tier-tagged, the 8 precision-tier names as the decision stage's first order); "rate swaps" priced as a combination input (zero marginal, not adopted); pre-2001 tree priced with designated excluded (era forms named in the pass record; their adoption pick is the coordinator's).
- Stops at this seat: none stand. (Structured stop lines are posted here when a stop exists, per the coordinator's standing form of 2026-11-30.)
- **Idle-time standing work (waiting-tree fills)** — blind reads from lane 13's queues and EFTS-side draws per the waiting decision tree, taken when primary work waits on a named input. Discharging records: lane 13's register entries from the deposits, and this lane's per-round accounting in its pass reports.

- **Owner direction 2026-12-04 (stacking), binding input** — derivation works by stacking: multiple different features and evidence, and reporting prose, stack up per risk class per era; the combination is the derivation, its arity evidence-determined with no fixed count. No cell is priced singly where the stack is the derivation. Programme record: SPEC.md §7 as amended (5f085cd21); worked instance: lane 11's entryverb ruling (pricing/entryverb-family-ruling-lane11-2026-12-04.md). Seated here by the coordinator under the owner's programme-wide broadcast, this lane having no live seat at the broadcast date; the lane's first application — which of its live families are currently priced singly and now get a per-class × era combination price, named per family — is owed in its first hand-back on seating.
