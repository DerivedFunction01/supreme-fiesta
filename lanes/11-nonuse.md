# Lane 11-nonuse — Non-use specialist

Goal: Strategic non-use, NPNS, ZERO and POT compounds; INACTIVE-side evidence.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, standing rules, owner directions as binding inputs, records of record, owed items in checkable form. No state lines — findings, counts and dispositions live in the pass reports, never restated here.

## Owner directions carried as binding inputs

- **Detectors spot; nothing chains (SPEC §7).** The non-use set spots the INACTIVE state per risk class. It is not an elimination pipeline: there are no other elimination rounds and no chaining downstream, so no later stage will refine a pooled detection into class verdicts. A form that cannot target its risk class has not done its job however well it prices pooled — every NU form is priced and stated at class scope, and a pooled price is never the set's claim.
- **Derivation is by combination (SPEC §7).** As in the old tagging system, it takes a combination of features to derive the correct answer. No single feature on this lane derives a state; a single-feature price is a component price, never a derivation. Every form, feature, or extracted candidate on this lane is stated and priced as the combination it enters, with its legs' individual prices carried alongside. The stacking unit is per risk class per era: multiple features and evidence, and reporting prose, accumulate per class × era, and the combination's arity is whatever the evidence carries — five features or fifteen alike, with no fixed count.
- **ML / n-gram derivation (SPEC §7).** With enough gold rows, ML and n-gram analysis derive the EFTS sets from the gold; extracted absence features still spot per class under the charter above and price at class scope like the NU forms. Extracted material enters loose; mining proposes, reads dispose.
- **Convergence look (SPEC §7).** The look against lane 02's acct-cik module-list inventory is periodic and actuated: the hourly comparison runs scripted (lane 02's diff), a gap it finds becomes an item for this lane and an entry in lane 13's growth queues, and each pass report carries a reconciliation line (inventory date checked, gaps found or none) as the judgment layer over the hourly intake. Convergence sources the lists; it promotes nothing.

### The named acct-cik set for this lane's comparisons

Acct-cik `main/database_filter/` paths (battery extract in parentheses where one exists): `defs/verb_core.py`, `defs/verb_regex.py`, `prefilter_tagging.py`, `prefilter_evidence.py`, `defs/prefiltered_lib.py`, `defs/ir_regex.py`, `defs/fx_regex.py`, `defs/cp_regex.py`, `defs/cr_regex.py`, `defs/eq_regex.py` (`battery/{ir,fx,cp,cr,eq}.json`), `defs/derivatives_core.py` (`battery/core.json`), `defs/gen_regex.py` (`battery/gen.json`), `defs/trading_regex.py` (`battery/trading.json`). Excluded: `defs/crypto_regex.py` (outside the programme's five classes) and `defs/misc_regex.py` (no NU form keys on it; the hourly diff surfaces the hour that changes).

## Waiting decision tree (owner ruling, 2026-11-29; standing form in SPEC as entered by lane 13)

When this lane's primary work waits on a named input, the wait fills with gold work, in this order — a wait that idles while readable stock exists is a defect under this tree:

1. **Blind reads from lane 13's queues, where bodies are held.** First fill. This lane's 300-row EXITED ledger (record of record below) converts through lane 13's assignments as captures land; lane 13's residue packets take the same fill when staged.
2. **Draws under lane 13's draw specification, where hit sets are draw-ready.** Second fill — further waves and strata of the EXITED hunt and any draw whose hit sets have landed, drawn and paired under the specification's form.
3. **This lane's priced follow-ons.** Third fill — the coverage backfill reads (the owed item below) and any follow-on a pass report names as priced work.

The fills are worked in order, not picked among: a higher fill with readable stock on hand displaces a lower one, and the lane's own pass work, when it lands, displaces all three.

## Operative rules of the lane

- A hit is not usage; permission is not use (R-B5 / R-B8). INACTIVE specimens come from inside the hit population; INACTIVE requires a whole-document read attestation on the register side.
- A non-use form firing against an ACTIVE register row is a conflict specimen for lane 13's queue with both readings named, not a pass-local note.
- EXITED_YE is a hunt stratum of its own: EXITED specimens come from reads, not forms; any EXITED specimen this lane's passes surface is deposited as one, in the movement it surfaces.
- Venue execution is absolute for EFTS/SEC fetches and body-level compute; evidence-string pricing over the register is the local form. **Placement (owner directive, 2026-11-29, measured 12:55 EST; sharpened same day):** rebalance derivative waves onto the light/idle venues first — hp-envy and opal-delta-64 — and do not stack new hits/counts waves on local-main while a peer sits idle; a new Colab session joins the rotation for the continuous waves when it appears. Placement is re-measured at each fire, not inherited from the last one. Everything riding on one venue is a serialization problem, full stop: **file locality is not an accepted reason** for a wave to sit on one venue — file transfer between venues rides branch-on-origin (push the branch; the receiving venue clones/checks out), and if a specific payload genuinely cannot move, the payload and the blocker are named concretely in this lane's next account rather than reported as a constraint. Single-venue stacking standing anywhere in this lane's work is a defect to spread, not a constraint to report. **Transport remote of record (owner-provided via coordinator, 2026-11-29):** `git@github.com:DerivedFunction01/supreme-fiesta.git` (configured locally as remote `transport`) carries payloads and lane branches between venues; venue-side pushes ride the planted GitHub key in each container, venue-side access is verified on this lane's first push per venue, and any venue where it fails is reported by name rather than fallen back into single-venue serialization.

## Records of record

- **Pass reports and data** — `pricing/nonuse-pass1.md`, `pricing/nonuse-pass2.md`, `pricing/nonuse-pass3.md`, `pricing/nonuse-pass4.md`, with their scripts and data files under `pricing/` (the NU form prices, the ZERO verdict, the INACTIVE/EXITED boundary, the extraction basis; pass 3 carries the corrected chain-head basis).
- **Audit specification** — `pricing/nonuse-audit-spec.md` (the blind re-read audit of the looked-and-absent population; executed at lane 13, its wave reports are the discharging records for the coverage owed item below).
- **Conflict deposit** — `pricing/nonuse-conflicts.md` (specimens queued to lane 13 with both readings named).
- **EXITED hunt draw** — `pricing/nonuse-exited-draw.md` + `pricing/nonuse-exited-draw.csv` (the panel-disagreement band draw at the 100 form, with its pool accounting and the leaf asks for the remaining draw forms).
- **Verb-machinery re-look** — `pricing/nonuse-verb-look.md` + `pricing/nonuse-verb-look-data.json` (the G-NU-1 settlement and the components taken under combination pricing).
- **Gap-chain body price** — `pricing/nonuse-gapchain.md` + `pricing/nonuse-gapchain-data.json` (the discharging record for the verb look's owed item: the combination priced at body scope over the held bodies, venue run IDs carried in the report).
- **Candidate dispositions** — `pricing/nonuse-candidates-lane03.md` (lane 03's context-family sets as priced components on this lane).
- **Extraction basis in the pipeline** — the nonuse basis of `pricing/nonuse-pass4.md`, taken into lane 03's extraction pipeline as the nonuse_leg (`mining/extraction_pipeline.py`).
- **Register and rules in force** — `register/knowns.csv`, `register/counts.csv`, `register/RULES.md`, `register/FEATURES.md` (the `<class>.nonuse` feature), `register/CORE.md`.
- **Convergence inventory** — lane 02's dated inventory, `harvest/acct-cik-inventory-2026-11-29.md` (and its successors); hourly diffs in `harvest/acct-cik-diffs/`, growth queue in `harvest/acct-cik-growth-queue.csv`.
- **Programme state** — `RECONCILIATION.md` (this lane's verdict line stands there, restated per reconciliation pass).

## Stop lines (structured form, coordinator standing form 2026-11-30)

- STOP — fill-1 blind reads (waiting-tree fill 1): reason waiting-input, stock exhausted at the holding lane; since 2026-11-29 18:32 EST; ref lane 13's re-fire completion roll-up (round-2 packets issue on its terminal record; pool accounting and the stocked-out report are in this lane's hand-backs to lane 13, 2026-11-29).
- STOP — EXITED hunt draw forms (1)–(3): reason waiting-input, hit-store bulk return not landed; since 2026-11-29 (draw committed at the 100 form); ref lane 02's `store/efts/` return and the leaf asks named in `pricing/nonuse-exited-draw.md`. **Dual discharge (owner point via coordinator, 2026-11-30):** the same return is also the nonuse family's EFTS-test input — the NU leaves' counts and hit sets in scoreable form are the stage-scoring leg of the nonuse family's test of record (the decision model's readings over the nonuse hit population, alongside the audit waves' read-side prices). The return therefore discharges the draw forms and supplies the nonuse stage-scoring leg in the same landing; both are named against this stop so neither waits on the other being noticed.

## Owed items, in checkable form

- **Coverage backfill.** INACTIVE heads lacking a whole-coverage read attestation, and the blind audit's shallow eras still in rotation, are owed to priced coverage. Discharging records: lane 13's audit wave reports (per era × class false-negative rates with denominators, until every era is priced) and the register rows themselves carrying `read.coverage=whole`.
