# Lane 10-termination — Termination specialist

Goal: Termination, settlement, de-designation sets; EXITED_YE ratio pricing; term.* features.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, standing rules, owner directions as binding inputs, records of record, owed items in checkable form. No state lines — findings, counts and dispositions live in the pass reports, never restated here.

## Owner directions carried as binding inputs

- **Detectors spot; nothing chains (SPEC §7).** The termination set spots the EXITED_YE state per risk class, directly. It is not the second half of an elimination pipeline: the non-use set's none-at-anchor leg and this set's exit-event leg are independent class-scoped spots, and the EXITED verdict's conjunction is priced as a combination (FEATURES.md principle, R-B12), never assumed by chaining one set's output into the other's.
- **Derivation is by combination (SPEC §7).** No single term.* form derives a state; every form is stated and priced as the combination it enters, with its legs' individual prices carried alongside.
- **Venue execution is absolute** for EFTS/SEC fetches and body-level compute (MSI first, hp-envy spillover, Colab overflow); evidence-string pricing over the register is the local form.
- **Era-bound forms (lane 13's standing doctrines).** De-designation leaves, AOCI-reclassification leaves and designated NEAR gates are FAS 133+ forms only; pre-133 EXITED reads rest on the era's own vocabulary (closure verbs, comparative columns), never on post-133 forms imported into the era.
- **Waiting decision tree** (owner ruling, 2026-11-29; standing form entering SPEC via lane 13 — cite it when it lands): when primary work waits on a named input — this lane's standing waits are the term v1 body price (venue window / held-body set) and the EXITED blind-read return (the hunt draw's conversion through lane 13) — the first fill is gold work, in this order: (1) blind reads from lane 13's queues where bodies are held, the EXITED stratum's specimens first at this seat (the draw ledger, the unseen ledger, the seen-pass reader residue, in that order); (2) draws under lane 13's specification where hit sets are draw-ready — this lane's six term.* leaf families enter lane 02's harvest on lane 13's spec amendment, and their draws compose under the draw specification when the leaves land; (3) this lane's priced follow-ons (the AOCI specimen-set assembly for the joint 08/09 price; the rights-settled candidate's specimen hunt at n=1; the dedesignation-event specimen set behind the flag's account). A wait that idles while readable stock exists is a defect under the tree.

## Scoping — the acct-cik module set for this lane (first pass, 2026-11-29)

From `~/workspace/acct-cik-scout2/main/database_filter/` (inventory of record: lane 02's `harvest/acct-cik-inventory-2026-11-29.md`); every comparison for this lane runs against this set, no other. All material enters loose (SPEC §1/§7).

- **Primary (the hourly diff runs against these):** `defs/shared_context.py` (TERMINATION_VERBS / TERMINATION_NOUNS / ALL_TERM_TERMS, SETTLEMENT_MODIFIERS and its safeguarded settl* restrictions — the closure vocabulary's home); `defs/verb_regex.py` (build_strict_termination_regex — verb⇄instrument anchoring in both orders; build_early_termination_regex; TERMINATION_ALL_REGEX); `defs/prefiltered_lib.py` (NoiseReason.TERM and DEAD_HIST_TERM, EvidenceReason survival tiers — the taxonomy this set's forms cite); `prefilter_tagging.py` (get_termination_noise_reason / get_loose_termination_reason — strict vs loose termination, future-date survival); `prefilter_evidence.py` (termination's interaction with the evidence tiers: has_premature, the entered-dies/held-survives rule).
- **Secondary:** `classify_users.py` (process_termination_activity — termination at firm level, tracker resolution and inheritance); `defs/verb_core.py` (ACTIVE_INDICATORS and the transaction-verb side of the in-year leg); the per-class instrument-term modules `defs/ir_regex.py`, `defs/fx_regex.py`, `defs/cp_regex.py`, `defs/cr_regex.py`, `defs/eq_regex.py` (battery/{ir,fx,cp,cr,eq}.json) — the class anchors every closure form NEARs to, cited through the class lanes' sets, not re-listed here.
- **Watch:** `defs/acct_std.py` (ASC 815 / SFAS 133 standard forms — the de-designation event's accounting context); `defs/gen_regex.py` (AOCI / reclassification general forms, jointly with lane 09).
- **Out of scope:** `defs/crypto_regex.py`, `defs/misc_regex.py`, `defs/hypo.py`, `defs/trading_regex.py`, `defs/exclusion_regex.py`, `defs/regul.py`, `table_definitions.py` / `table_processor.py` (the table side is lane 08's; this lane consumes its linearized output for the AOCI form).
- **Named gaps against this set (found on the first look, priced in pass 1):** acct-cik carries no dedesignation vocabulary and no completion-as-closure vocabulary in any module in this set — both families are programme-grown, specimen-first, and stand in lane 13's growth queue as such.

## Operative rules of the lane

- A closure verb is an event spot, not a state: EXITED_YE additionally requires none of the class held at the anchor, attested by a read — a form leg cannot supply it (priced, pass 1).
- "Not designated" is never "dedesignated" (R-B6); the dedesignated flag records an event on a named position, recorded on the class's row in the same deposit that finds it.
- A termination form firing against an ACTIVE or INACTIVE register row is a conflict specimen for lane 13's queue with both readings named, not a pass-local note.
- **Claim at claim time** (lane 13's cure, entered in `queue/seen-pass1/assignments.md` at `1db49d0` after this lane's 1004434 FY2003 duplicate read): a packet taken from lane 13's queues is named to lane 13 when it is taken, before reading — a register check at claim time does not hold a claim, because a deposit can land inside the read window. A duplicate read converts to a verification read in the round accounting, credited as such, never as a second primary deposit.
- Sub-floor cells are specimen readings, never calibrations; the EXITED floor question settles on the hunt draw's blind-read return or this set's body price, not on evidence-string prices.

## Records of record

- **Pass reports and data** — `pricing/term-pass1.md` (script `pricing/term_pass1.py`; data `pricing/term-pass1-data.json`): the term.* v1 set, the re-priced S1∧S2 boundary on the current basis, the v1 combination, the eliminated legs, the dedesignated-flag account, the residue shapes, the AOCI mechanical signature (this lane's half), and the leaf asks for hunt forms (1)–(3).
- **Boundary of record (priced boundary this lane's work answers to)** — `pricing/nonuse-pass3.md` + `pricing/nonuse-pass3-data.json` (lane 11: S1∧S2, S3); the EXITED hunt draw `pricing/nonuse-exited-draw.md` + `pricing/nonuse-exited-draw.csv` (lane 11, 300 rows, unseen-unverified).
- **Register and rules in force** — `register/knowns.csv`, `register/RULES.md` (R-A1, R-D2, R-B5, R-B6), `register/FEATURES.md` (the `term.*` entries), `register/CORE.md`.
- **Convergence inventory** — lane 02's dated inventory, `harvest/acct-cik-inventory-2026-11-29.md` (and its successors); hourly diffs in `harvest/acct-cik-diffs/`, growth queue in `harvest/acct-cik-growth-queue.csv`.
- **Programme state** — `RECONCILIATION.md` §2/§5 (the EXITED account of record; trigger (b)).

## Owed items, in checkable form

- **Body price of term v1.** Venue pass over held bodies priced per era × class (kept/eliminated/carried with priced errors), extending lane 11's pass-3 probe form to the v1 legs. Discharging record: a term-pass-2 report under `pricing/` carrying the combination's per-era × class prices over the held bodies, with its venue run IDs.
- **AOCI mechanical signature price.** The A1∧A2∧A3(∧A4) signature of `pricing/term-pass1.md`, priced jointly with lanes 08/09 over the R-D2 specimen set (916540/2012/ir positive; Darling FY2012 live-AOCI negative; the enlarged panel's AOCI rows). Discharging record: the joint pricing record named in lane 09's owed items (its pass-2 report or a joint report under `pricing/`).
- **Leaf asks landed.** The six leaf families specified in `pricing/term-pass1.md` (none-outstanding per class; closure-verb NEAR instrument per class; EQ completion; dedesignation per class; IR causation; rights-settled) built by lane 02 into the leaf set and counted on a venue. Discharging record: lane 02's leaf-count record naming the `term.*` leaves, after which the hunt forms (1)–(3) draws are composed in lane 13's draw specification.
- **Blind reads, EXITED stratum.** Reads from lane 13's queues (the EXITED draw ledger; the unseen ledger; the seen-pass reader residue), deposits through lane 13 under CORE.md, each read completing the core for every class. Discharging record: register rows in `register/knowns.csv` carrying this lane as resolving lane, with the draw's per-stratum yield accounted in the next pass report.
- **Hourly convergence gaps** as the diff emits them against the scoped set above — discharged by their disposition in the next pass report's reconciliation line and in lane 13's growth queue.
