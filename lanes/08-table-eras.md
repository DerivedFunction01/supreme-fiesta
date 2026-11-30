# Lane 08-table-eras — Table eras

Goal: FAS 161 onward eras across classes; table-vocabulary probes, offsetting and ASU 2017-12 shapes.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, rules, scoping, records of record, and owed items in checkable form — no state lines. Findings, prices, and pass states live in the records of record, never restated here.

## Operative rules (this lane's own, beyond the citations above)

- **Table geometry is not a requirement anywhere in this programme** (SPEC §2): extraction is plain linearization — no step preserves cell geometry, column alignment, or table reflow. This lane prices table *vocabulary and linearized shapes* (captions, header runs, row labels, period-column order in linearized text), never geometry. Where acct-cik's table machinery is geometry-shaped, only its vocabulary and header lists are inherited, loose; its geometry is a deliberate divergence, named here under the convergence rule.
- **Eras are priced separately, never pooled** (SPEC §3): FAS 161 (FY2009–FY2012), offsetting (FY2013–FY2018), ASU 2017-12 (FY2019+) — a shape priced in one era is a specimen reading in the others until re-priced there.
- **Detectors spot per class** (SPEC §7): a table shape that cannot target its risk class (caption/header carrying the class vocabulary, R-B12 combination form) has not done its job, however well it prices pooled.
- **Venue form:** all body-level pricing, EFTS fetches, and corpus compute run on the venue fleet only, never on the Muse VM in any form; register evidence-string pricing is the local form. Placement spreads across the fleet, light/idling venues first; transport rides branch-on-origin over `git@github.com:DerivedFunction01/supreme-fiesta.git`.
- **Conflicts route, never adjust:** a table-era shape that contradicts a register reading is a conflict specimen for lane 13's queue (chat fb799af6-69d8-4d6a-a2cf-2be35d55f7ab), named with both readings; disagreements with the class lanes enter the register the same way.
- **Convergence cadence:** the look against the scoped module set below is hourly and scripted (lane 02's diff, `harvest/acct_cik_diff.py`); a gap becomes an item for this lane and an entry in lane 13's growth queues — worked, not merely reported. Each pass report carries a reconciliation line.

## Structured stop lines (coordinator standing form, 2026-11-30)

Every stop at this seat — a flag, a block, a wait of any kind — posts in this record in the structured stop-line form (reason from the attention enumeration, since stamp, ref where the row requires one) and is named to the coordinator; a stop carried only in chat prose is a defect of this seat. Flag-based waits reroute-and-continue (flagged content dropped, job authored fresh, work continues in the same movement) and are never carried as owner items.

**Stop lines (current):**

- STOP WAITING-INPUT — since 2026-11-30 (runner seat's staging census): the table-vocabulary pass 1 fire waits on a capture of 161 accessions (805 of 1,295 era heads) that stand in no body store on this machine — the regbodies store covers 410 heads, the stream stores 40 more accession-verified, and the filings store yields zero accession-verified hits for the missing set (32 of its keys are the amendment/shell form the Santander cure excludes). Ref: runner successor seat's census, chat 4dba6c99-b1b4-4d4a-90f1-a4ae73361da7. Correction on the runner seat's handover to lane 02 (capture list `harvest/capture-list-lane08-pass1.csv`, 056ceba): the census's 162nd "accession" is an empty register field — cik 1007019 FY2012, 40 heads carrying no accession of record; it cannot be captured accession-keyed, so on the capture's landing the firing movement scores 1,255 of 1,295 heads with those 40 not_held by construction, unless the register first gains the accession of record (0001354488-13-000337, on record in the amendment-keying census in `pricing/aoci-signature.md`) — a register-side cure at lane 13's seat, requested in the same movement this stop was amended. Disposition at this seat (the pricing lane's call): the fire holds for the capture — a partial fire over the 450 stageable heads prices a capture-biased subset and is superseded whole on the full population, so it is declined; the capture is lane 02's harvest form (accession-keyed, verified against the register), commissioned through the coordinator; on its landing the runner fires the population in one movement (three modules: table_vocab_score, libor_score, tier1_score). The wait filled under the waiting tree: the LIBOR-transition set and QUERY-TREE-PLAN Tier 1 fallback are built, drafting-priced, and queued in the same firing movement. No flag-based wait stands at this seat.

## Waiting decision tree (owner, 2026-11-29; SPEC §7)

When this lane's primary work waits on a named input, the wait fills with gold work in this order:

1. **Blind reads from lane 13's drain queue where bodies are held** (233 packets at the coordinator's last account) — claimed blind via `reg.py claim` / `reg.py audit-claim`, never `reg.py check` before a read; deposits through lane 13 under CORE.md, each read completing the core for every class.
2. **Draws under this lane's specification** where hit sets are draw-ready — the era × class hunt draws for the sub-floor cells named in the census record, scarcity order per SPEC §7.
3. **This lane's priced follow-ons** — the owed items below that do not depend on the waited-on input (LIBOR-transition set pricing, QUERY-TREE-PLAN tiered fallback pricing).

## Scoping — the acct-cik module set for this lane (first pass, 2026-11-29)

From `~/workspace/acct-cik-scout2/main/database_filter/` (inventory of record: lane 02's `harvest/acct-cik-inventory-2026-11-29.md`); every comparison for this lane runs against this set, no other. All material enters loose (SPEC §1/§7).

- **Primary (the hourly diff runs against these):** `defs/table_definitions.py` (table layout machinery — carries no vocabulary; the scoping correction of record in `pricing/table-pass1.md`: the vocabulary home is `prefilter_evidence.py` + `table_processor.py`'s GROSS_HEADERS); `table_processor.py` (its header vocabulary only — GROSS_HEADERS / gross-recognized and offsetting header forms are the offsetting era's seed vocabulary; its geometry and column resolution are out, per the divergence above); `prefilter_evidence.py` (BALANCE_SHEET_LOCATIONS, FAIR_VALUE_TERMS, NOTIONAL_TERMS, STRICT_FV_HIERARCHY_TERMS — the location-and-amount table's anchor vocabulary); `defs/acct_std.py` (the era boundaries' own standard forms: FAS 161, ASU 2011-11 / 2013-01 offsetting, ASU 2017-12 — cite and adoption shapes that date a table regime); `defs/gen_regex.py` (AOCI / reclassification general forms — this lane's half of the R-D2 v2 signature, jointly with lanes 09/10); `defs/prefiltered_lib.py` (EvidenceReason/NoiseReason taxonomy, the TABLE evidence tier and CREDITDQ collateral view).
- **Secondary:** `prefilter_tagging.py` (master-netting / collateral-requirements forms — the netting-arrangement vocabulary the offsetting tables formalize); `defs/contract.py` (master netting agreement / ISDA documentation forms — context for offsetting shapes, priced as context, never evidence); `defs/shared_context.py` (offset* forms, SUBJECTS / self-reference forms for caption attribution); the per-class modules `defs/ir_regex.py`, `defs/fx_regex.py`, `defs/cp_regex.py`, `defs/cr_regex.py`, `defs/eq_regex.py` (battery/{ir,fx,cp,cr,eq}.json) — the class anchors every table shape carries, cited through the class lanes' sets, not re-listed here.
- **Watch:** `defs/exclusion_regex.py` (AOCI_NOISE and non-derivative treatment forms — the table shapes' false-friend side); `defs/verb_core.py` / `defs/verb_regex.py` (de-designation and basis-adjustment verb context for the ASU-era shapes, jointly with lane 10).
- **Out of scope:** `defs/crypto_regex.py`, `defs/misc_regex.py`, `defs/hypo.py`, `defs/trading_regex.py`, `defs/regul.py`, `defs/refer.py` — other lanes' sets; `table_processor.py`'s geometry machinery as machinery (above).
- **Named gaps against this set (found on the first look, to be priced in pass 1):** acct-cik carries gross/offsetting *headers* but no cumulative-basis-adjustment vocabulary and no ASU 2017-12 de-designation table shapes in any module in this set — both are programme-grown, specimen-first, and stand for lane 13's growth queue as such; the LIBOR / reference-rate-reform table vocabulary is likewise absent from this set (lane-scoped specialist set, owed below).

## Records of record

- **Era census** — `pricing/table-eras-census.md`: per era × class × state against the §4 floor of 30, at HEAD on its date; refreshed per pass.
- **Pass reports and data** — later passes land under `pricing/` as `table-pass<N>.md` with their scripts and data beside them, standing pass-report form (kept / eliminated / carried with priced errors, per era × class, venue run IDs named).
- **AOCI joint price** — `pricing/aoci-signature.md` (lanes 08/09/10, R-D2 v2 specimen set; discharge home agreed with lane 09, 2026-11-29).
- **Register and rules in force** — `register/knowns.csv`, `register/RULES.md` (R-D2 v2, R-S2 linearization contract, R-B12), `register/FEATURES.md`, `register/CORE.md`.
- **Convergence inventory** — lane 02's dated inventory, `harvest/acct-cik-inventory-2026-11-29.md` (and its successors); hourly diffs in `harvest/acct-cik-diffs/`, growth queue in `harvest/acct-cik-growth-queue.csv`.

## Owed items (checkable; each is discharged by the record named)

- **Table-vocabulary candidate set, first priced pass:** position-table location language, offsetting table shapes, basis-adjustment sentences — priced per era × class against the register and panel bases, venue body pass. Discharging record: `pricing/table-pass1.md` with kept / eliminated / carried per era × class and venue run IDs.
- **LIBOR-transition specialist set:** benchmark-reform / reference-rate-reform language (SPEC §7's named set) priced as its own set per era × class — context, feature, or evidence, on its price. Discharging record: its section in `pricing/table-pass1.md` or a standalone report under `pricing/`.
- **QUERY-TREE-PLAN tiered fallback for these eras:** per era × class, where year-end anchoring is weakest, the Tier 1 Campbell boolean (active sometime in the year vs not) priced against gold, in the form of lane 07's fallback pricing for its eras. Discharging record: its section in a pass report under `pricing/`.
- **Blind reads, era strata:** reads from lane 13's queues under the waiting tree above, deposits through lane 13 under CORE.md. Discharging record: register rows in `register/knowns.csv` carrying this lane as resolving lane.
- **Hourly convergence gaps** as the diff emits them against the scoped set above — discharged by their disposition in the next pass report's reconciliation line and in lane 13's growth queue.
