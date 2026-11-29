# Lane 03-fixture-mining — Fixture mining / extraction

Goal: N-gram, co-occurrence and section-vocabulary evidence from held fixtures; probe vocabulary and NEAR widths. Charter of the extraction programme: ML / n-gram feature extraction over the gold, gated per cell, emitting candidate leaves for the class lanes to price — never adopted from the extraction alone.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, operative rules, binding inputs, records of record, owed items in checkable form. No state lines — pass states, run states, candidate dispositions and prices live in the records of record, never restated here.

## Operative rules (this lane's working form of the standing rules)

- **Venue execution is absolute**: no EFTS/SEC fetch or compute script on the agent VM; venue fleet only (MSI first, hp-envy spillover, Colab overflow). A venue-rule stop is terminal for that form, never a retry trigger.
- **Harvest is hits only** — a hit is not usage; counts stay raw; usage is decided only by reads. Everything enters loose; promotion is per (term × class × era) from stored counts + adjudicated specimens.
- **Shared pricing harness** (the bake-off's one price): candidates derive on a stratified derivation half of each basis and price on the held-out half — precision toward the basis target with firing support; survival cut precision ≥ .80 with ≥ 3 pricing-half firings; raw numbers always reported for re-cutting at the §4 bar. Run-population rows are accession-keyed; (cik, year) is a join product, never a row key; no hashing in joins; document resolution is index comparison only.
- **Census activation**: a basis activates for supervised pricing when its held target side clears the §4 floor (30), for discovery at 20 held target units (flagged sub-floor-for-pricing below 30); the pipeline reads the register census at run start and states its activations and skips.
- **Derivation is by combination** (owner principle, 2026-11-29): single features spot and propose; no single feature carries a verdict. The combination legs are the centre of gravity; single-feature yields are inputs to combination pricing, reported as such.
- **Generic instruments require context** (owner rule, 2026-11-29): a generic instrument term with no class prefix prices only in combination with class context, never as a standalone class signal; a generic-form candidate's record carries the combination it was priced in, and a generic candidate emitted without its context legs is incomplete (the pipeline annotates every single-phrase candidate with its generic form, its context requirement, and its priced combinations). Provenance: the candidate form is inherited from acct-cik's composition form (generic bases composed with context; loose forms admitted only with context).
- **Form provenance** (owner correction, 2026-11-29): before a mechanism is built lane-side, acct-cik's form for it is the first reference; where the pipeline's form is acct-cik's, the record carries it as inheritance; divergence is deliberate and named, never accidental re-derivation.
- **Detectors spot; nothing chains** (SPEC §7): mining prices are cited per class × era; pooled figures are descriptive corpus context and discharge no class claim.
- **Thin cells** (SPEC §7): a price from a sub-floor cell is a specimen reading, named as such when a class lane cites it; no calibration rests on a sub-floor cell. **Conflicts**: a mining result contradicting a register reading is a specimen order to lane 13's conflict queue (accession, class, both readings, source), never resolved inside a mining report.
- **Distance is a measured output**: NEAR widths come from the pipeline's window sweep priced per class on gold, replacing hand-fitted widths as the data supports each class.
- **Convergence look is periodic and structural**: the pipeline's seed vocabulary reconciles against each refresh of lane 02's acct-cik module-list inventory; every pipeline run carries its reconciliation line (inventory date checked, gaps found or none), and each pass report carries the lane's line as the judgment layer over the hourly scripted intake.

## Binding inputs (owner / coordinator directions, in force)

- **Iterate inputs, not models** (owner principle, SPEC §7, 2026-11-29): decision models are fixed scorers and cannot update the inputs they are given; the pipeline's iteration surface is its inputs — span construction, assembly, context, extracted features — and the optimized extraction machinery is what makes that iteration cheap enough to run until the metrics carry it (enough samples; decision-model scoring accurate enough on the measured metrics, per-class spotting at bar, per era). The lane's optimization work is the enabling side of this principle; pipeline design choices answer to it.

- **Pipeline phase sequencing** (2026-11-29): build and smoke-test the full pipeline now, ready when samples arrive; per-cell activation is a census re-read, not a design task. Readiness is the deliverable of the phase.
- **Subject-form dimension** (2026-11-29): a span's filer self-reference form is a feature dimension, extracted alongside its terms; seed forms are the register's tracked list (`register/SELF-REFERENCE.md`), held as data so the list's growth extends the dimension without redesign.
- **Non-use basis** (lane 11 pass 4): the INACTIVE side's basis is the NU forms as categorical features + per-class battery counts and the 20 frame n-grams as numeric features + class absence as a first-class feature; support floor — nothing below 3 INACTIVE filings enters the basis; mined grams are candidate vocabulary, reads dispose; window scope is not class scope unless the gram's subject is the class.
- **Tagging corpus** (2026-11-29): acct-cik's prose capture (`web_data.db`) is extraction material alongside the gold spans, tagged with the module lists; gold prices everything it emits. Schema and intake form per lane 02's inventory.
- **Longitudinal features** (2026-11-29): firm-year features (t−1/t+1 firings, within-firm baseline deltas, era-peer rates) are candidate features for the combination legs, priced under the shared harness as features in combination, never as panel-derived verdicts; the bar is lane 11's priced EXITED boundary (separation only in class-scoped conjunction reads).
- **Convergence scoping** (first pass, named 2026-11-29 against lane 02's inventory, first edition 2026-11-29): the module set this lane's seed vocabulary and tagging draw on — seed vocabulary: `ir_regex`, `fx_regex`, `cp_regex`, `cr_regex`, `eq_regex`, `crypto_regex`, `gen_regex`, `derivatives_core`, `derivative_lib`, `regex_lib`; subject dimension: `shared_context`; non-use basis: `verb_core`, `verb_regex`, `prefilter_tagging`, `prefilter_evidence`; tagging labels: `prefiltered_lib`; context and stoppers: `exclusion_regex`, `hypo`, `regul`, `trading_regex`, `misc_regex`, `acct_std`, `contract`, `refer`; watch-only: `table_definitions`.

## Records of record

- **Mining passes** — `mining/full-1000.md` (+ `mining/full-1000.json`, `mining/verbs-1000.json`, `mining/glue-1000.json`), `mining/query-shapes.md` (deliverable for lane 02), `mining/pre2001-pass1.md` (+ `mining/pre2001-pass1.json`, `mining/verbs-pre2001.json`, `mining/glue-pre2001.json`); scripts `mining/mine_full.py`, `mining/mine_pre2001.py`.
- **Extraction bake-off** — plan of record `mining/extraction-bakeoff-plan.md`; pass 1 `mining/kmeans-pass1.md` (+ `mining/kmeans-pass1.json`, script `mining/kmeans_extract.py`); pass 2 `mining/bakeoff-pass2.md` (+ `mining/bakeoff-pass2.json`, script `mining/bakeoff_pass2.py`); **the bake-off table lives in `mining/bakeoff-pass2.md`**.
- **The pipeline** — `mining/extraction_pipeline.py` (one entry: census activation, ingestion, all instruments behind the common candidate form, window sweep, firing-matrix legs, tagging-corpus stage, reconciliation line).
- **Non-use basis** — `pricing/nonuse-pass4.md`; its data `pricing/nonuse-mlbasis-data.json` (refreshed by lane 11's scripts `pricing/nonuse_mlbasis.py`, `pricing/nonuse_ngram_probe.py`).
- **Self-reference tracked list** — `register/SELF-REFERENCE.md`. **acct-cik inventory** — `harvest/acct-cik-inventory-2026-11-29.md` (refreshed editions supersede). **Register census** — `register/knowns.csv`, `register/counts.csv`. **Reconciled programme state** — `RECONCILIATION.md`.

## Owed items (checkable form — each names its discharging record)

- **Smoke-test addendum**: discharged by an addendum section in `mining/bakeoff-pass2.md` recording the readiness re-fire's run identifier and results, with the run's JSON deposited under `mining/`.
- **B-basis completion re-fire** (post-2001 INACTIVE bodies): discharged by a pipeline or KMeans run record over post-2001 bodies and a coverage statement in the corresponding pass report superseding the pre-2001-only coverage note.
- **Pre-2001 chain-head re-run**: discharged by a re-run record over the corrected pre-2001 store (store sha differing from `306e5868…`) and updated figures in `mining/pre2001-pass1.md`.
- **Tagging-corpus first slice**: discharged by a pipeline run output whose tagging-corpus section reports a present capture (row counts per table) in place of the named-gap statement.
- **EX-13 at scale / sentence-scale shapes**: discharged by a mining pass report over lane 02's captured EX-13 document set, filed under `mining/`.
