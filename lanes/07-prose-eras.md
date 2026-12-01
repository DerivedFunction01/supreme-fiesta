# Lane 07-prose-eras — Prose eras

Goal: Pre-FAS 133 and FAS 133 eras across classes; prose-shape adjudication.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, standing rules by citation plus this lane's operative rules, records of record, and owed items in checkable form. No state lines — findings and metrics live in the pass reports, the register, and the reconciliation record, never restated here.

## Records of record

- **Era census (this lane, 2026-11-29)** — `pricing/lane07-era-census.md`; basis `register/knowns.csv` at HEAD `9959432`, current-key view.
- **Register and rules in force** — `register/knowns.csv`, `register/counts.csv`, `register/CORE.md`, `register/RULES.md` at v17 (priced stage form remains register v6).
- **Pre-133 mining of record** — `mining/pre2001-pass1.md` / `mining/pre2001-pass2.md` with their JSON data (lane 03; venue runs of record named there).
- **Programme plans** — `SPEC.md` (§3 eras, §4 sampling, §6 sequence, §7 discipline, §8 roster), `QUERY-TREE-PLAN.md` (tiered fallback), `DISAMBIGUATION-PLAN.md`.
- **Convergence inventory of record** — `harvest/acct-cik-inventory-2026-11-29.md` (lane 02); hourly diffs in `harvest/acct-cik-diffs/`, gaps in `harvest/acct-cik-growth-queue.csv`.

## Operative rules (this lane)

- **Era-stratified only** (SPEC §3): a prose shape is priced inside its era, never across eras; a FAS 133-era form (designation, cash-flow-hedge, dedesignation, AOCI-reclassification vocabulary) does not carry into pre-133 as evidence or as a gate, and pre-133 forms do not carry forward unpriced.
- **Detectors spot; nothing chains** (SPEC §7): each prose-shape set spots its state per class directly; no elimination pipeline refines a pooled detection into class verdicts. Derivation is by combination — combinations are the priced unit.
- **Conflicts are specimen orders**: a disagreement with a class lane (04/05/06/14/15) on the same filing is named (accession, class, both readings, source) and routed to lane 13's conflict queue — never settled locally.
- **Thin cells are hunted, not calibrated against** (SPEC §7): the census's sub-floor cells (every EXITED cell in both eras; cr ACTIVE in both eras; FAS 133 cp/eq ACTIVE) contribute specimens, not shape calibrations.
- **Venue rule absolute**: no EFTS fetch or compute script runs on the Muse VM in any form; body-level pricing runs on the venue fleet via lane 02's harvest/store and leaf builds. Register-side counting over `register/knowns.csv` is the local form.
- **Blind reads claim blind**: gold entry by blind whole read only, deposits through lane 13's claim form (`reg.py claim`); never run `reg.py check` on a filing before reading it.
- **Deposit shape is load-bearing at `fiscal_year`**: every deposit carries accession, cik, fiscal_year, coverage, reader, source, and (on supersessions) supersede beside the classes dict — the importer keys on fiscal_year, and a deposit omitting it enters nothing (354707_2006, catch-up 165: completed at intake from the packet of record). The reader brief's deposit checklist names fiscal_year first; this seat validates it from disk before committing.

## Relevant acct-cik set — scoping pass (2026-11-29)

Named against lane 02's inventory (`harvest/acct-cik-inventory-2026-11-29.md`, edition of record for this lane's hourly convergence look; the scripted diff runs against this set). The look is actuated: a gap becomes an item for this lane and an entry in lane 13's growth queues. Each pass report carries the reconciliation line (inventory date checked, gaps found or none).

Primary — the prose-shape apparatus this lane prices:

- `defs/prefiltered_lib.py` — EvidenceReason/NoiseReason taxonomy and its example prose; the candidate taxonomy of record for dated-position, future-maturity, and non-evidence shapes (SPEC §1).
- `prefilter_evidence.py` — NOTIONAL_TERMS, FAIR_VALUE_TERMS, ACTIVE_PREPOSITIONS, ACTIVE_ADJECTIVES, BALANCE_SHEET_LOCATIONS, REM_TERM_PHRASES: the dated-position (FVY/NVY/AS_YEAR) and future-maturity (MAT_FUT) template ends.
- `prefilter_tagging.py` — _HEDGING_CORE, _AUTH / _NOT_AUTH, COUNTERPARTY_POLICY_TERMS: the strategic-non-use compound's legs.
- `defs/verb_core.py` + `defs/verb_regex.py` — verb classes, the negation apparatus (NEGATIVE_CONTRACTIONS / NEGATIVE_AUXILIARY / _DENIAL_MODIFIERS, `build_negation_prefix_pattern()`), speculative/potential and routine suffix adverbs, ACTIVE_INDICATORS; verbs are context and compound legs, not leaves.
- `defs/shared_context.py` — SUBJECTS and the self-reference forms, determiners, comparison phrases: subject attribution for dated sentences and the comparative-column disappearance form.
- `defs/acct_std.py` — accounting-standard context, including the adoption-impact apparatus (FAS 133 adoption clauses are the FAS 133 era's transition prose and the pre-133 era's anticipation prose).
- `defs/exclusion_regex.py` + `defs/hypo.py` + `defs/regul.py` — false-friend / hypothetical / regulatory context the prose shapes price against (policy mechanics, potential-only, Item 7A sensitivity prose in the FAS 133 era).
- `defs/table_definitions.py` — position-table and comparative-column forms, read as linearized state evidence only (SPEC §2: no table geometry anywhere in this programme); the disappearance form's other leg.

Class vocabulary the shapes join to (context, priced by the class lanes; this lane reads their prices, does not re-derive them):

- `defs/ir_regex.py`, `defs/fx_regex.py`, `defs/cp_regex.py`, `defs/cr_regex.py`, `defs/eq_regex.py` (battery extracts `battery/{ir,fx,cp,cr,eq}.json`), `defs/gen_regex.py`, `defs/derivatives_core.py` (the generator / seeding source of record), `defs/derivative_lib.py`, `defs/regex_lib.py` (builders, `add_restrictions` guards).

Document-set routing:

- `defs/refer.py` + `defs/contract.py` — exhibit/reference nouns and incorporation forms (delegating primaries route to EX-13 per register/CORE.md document-set rule; contract/documentation mentions are context, never evidence).

Out of set (other lanes' primaries): `defs/trading_regex.py` (lane 09/06 boundary watch), `defs/misc_regex.py`, `defs/crypto_regex.py` (the programme's own standing category, not a prose-era class here), `table_definitions.py` as a geometry apparatus (in set above only in its linearized-evidence form, lane 08's primary).

## Waiting decision tree (owner, 2026-11-29; SPEC §7)

When this lane's primary work waits on a named input, the wait fills in this order:

1. **Blind reads from lane 13's drain queue where bodies are held** — residue packets first; deposits through lane 13's claim form, blind.
2. **Draws under this lane's specification where hit sets are draw-ready** — the census's hunt cells first (EXITED both eras, all classes; FAS 133 cp/cr/eq ACTIVE; pre-133 cr ACTIVE), sized 30 floor toward 100, paired feature-negative and unselected specimens under selection symmetry, readers blind to stratum.
3. **This lane's priced follow-ons** — the owed passes below, in order.

A queue that stocks no readable packet and no drawable stratum for this lane is a queue-stocking defect at lane 13, named the hour it is found.

## Stop lines (structured form — coordinator standing form, 2026-11-30)

- STOP CLEARED 2026-11-30 ~04:39 EST · the supply wait (posted 2026-11-29 23:51 EST; updated 04:37 EST on the drain's zero draw) ended on lane 13's same-hour supplement (7143e4b): 6 prose-era packets issued clean and claimed entire for this lane (849145 FY2002, 1416876 FY2008, 751364 FY2007, 277509 FY2004, 950149 FY2002, 96223 FY2003). No stop stands at this seat. Held at lane 13 for later issuance: 3 guard-clean bodies lacking a map accession (19704 FY1998, 46640 FY1996, 940944 FY1999) and 12 guard-blocked shells/amendments routed to lane 02 capture.

## Owed items (checkable form)

- **Scoping pass** — DISCHARGED: the relevant acct-cik set above.
- **Era census** — DISCHARGED: `pricing/lane07-era-census.md`.
- **Prose pass 1 — DISCHARGED 2026-11-30** — the prose-shape candidate set priced per era × class in kept / eliminated / carried form with priced errors: shape 4 eliminated as a standalone shape both eras; NU forms priced (NU-1/NU-4 kept, NU-2 carried only in combination, NU-5 carried with priced error, NU-3/NU-6 kept thin); shapes 1–2 closed on run 1's price as the price of record after the templates3v targeted variant reproduced run 1's instrument exactly (480/480) and emitted the 688 tier-1 records on its basis. Discharging record: `pricing/lane07-prose-pass1.md` with its data file.
- **QUERY-TREE-PLAN tiered fallback pass — DISCHARGED 2026-11-30** on the tier-1 era run's price: tier 1 ships for pre2001 fx and fas133 ir (both at bar); no other era × class ships tier 1 on this price. Record: `pricing/lane07-tier1-fallback.md` with `pricing/lane07-tier1-fallback-data.json`.
- **Idle-time standing work** — blind reads and draws per the waiting decision tree above, taken when primary work waits on a named input. Discharging records: lane 13's register entries from the deposits, and this lane's per-round accounting in its pass reports.
