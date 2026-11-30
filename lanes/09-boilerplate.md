# Lane 09-boilerplate — Boilerplate specialist

Goal: FASB/FAS/EITF/ASU boilerplate and policy/definition set; scored-noise thresholds; boil.* features.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, rules, scoping, records of record, and owed items in checkable form — no state lines. Findings, prices, and pass states live in the records of record, never restated here.

## Operative rules (this lane's own, beyond the citations above)

- **Derivation is by combination** (owner, 2026-11-29): the strip rule is a combination (scored-noise share × zero position-anchored windows); no single form strips anything, and single-form prices stand as inputs to combinations, never as strippers.
- **Detectors spot; nothing chains** (SPEC §7): the set's account is its spotting per class; it refines no other set's detection, and its deposits are features, never states.
- **Candidate admission:** any candidate — extracted by ML/n-gram derivation, mined by another lane, or routed as a NOT-context — prices on this set's own surfaces before adoption (population docs/occurrences, register split, window pure/mixed profile, span false_friend/present_use). NOT-context adoption additionally requires the stripper profile: non-active skew, pure-dominant windows, no standing ACTIVE specimen surfacing through the form. Another lane's or a harness's price is an input, never a substitute; support below the cell floor is a specimen, not a feature.
- **Conflicts route, never adjust:** a boilerplate form that contradicts a register reading is a conflict specimen for lane 13's queue, named with both readings — not a local adjustment. Sub-floor cells are specimen readings, never calibrations; era-scoped work proceeds by hunt-and-verify under the register's protocol.
- **Dispositions that stand as directions:** the SFAS 133 transition form is a kept context form (era/adoption marker) — never a NOT-context, never a stripper; ISDA is prose-side documentation context only, with no table-side context class; the PSLRA safe-harbor family is unpriced context only until its pass-2 own-surface pricing meets the harness price of record.
- **Adoption order:** nothing adopts into a cascade before combination pricing lands; the class lanes price the combination in their trees when it does.
- **Staged FP form** (owner, 2026-11-29; SPEC §7): this set is one FP stage among several — boilerplate/share mass — not the FP problem. The remaining FP classes (false-friend prose, documentation context, residue shapes) are separate stages priced separately, in whichever cascade direction tests better. Pass pricing therefore states this stage's contribution as a stage: false mass removed at zero ACTIVE cost, against the cascade position it would occupy in each order (recall-first and precision-first).
- **Venue form:** pricing runs on venues only, never on the agent VM. Payloads move by transport (below) and are sha-verified after assembly on the receiving venue; an assembled copy already sitting on the venue a wave lands on may be linked as an optimization, never as the route of record.
- **Placement (owner, 2026-11-29):** waves spread across the fleet — no single-venue serialization. Light or idling venues take the next placement first (opal-delta-64 and hp-envy at the current measure; a new Colab session joins the rotation when it appears); no wave stacks on a loaded venue while a peer sits light.
- **Transport (owner, 2026-11-29):** payloads and lane branches ride `git@github.com:DerivedFunction01/supreme-fiesta.git` plus branch-on-origin — push there; the receiving venue clones/pulls. File locality is not a stated constraint anywhere in this file. This lane's body stores ride branch `lane-09-payload` (8 MiB parts + sha manifest; verified end-to-end on hp-envy, reachable on local-main — record: the lane's 2026-11-29 hand-backs). A payload that genuinely cannot move is named concretely in the lane's next account rather than accepted as a serialization reason.
- **Convergence cadence:** the look against the scoped module set below is hourly and scripted (lane 02's diff); a gap becomes an item for this lane and an entry in lane 13's growth queues — worked, not merely reported. Reconciliation runs against lane 02's dated inventory artefact (`harvest/`), not the scout clone directly; an entry-level deepening request names the module (acct_std.py first in line). Each pass report carries a reconciliation line as the judgment layer over the hourly intake.

## Waiting decision tree (owner, 2026-11-29; standing form in SPEC §7, entered by lane 13)

When this lane's primary work waits on a named input, the wait fills with gold work in this order — a wait that idles while readable stock exists is a defect under the tree:

1. **Blind reads from lane 13's queues where bodies are held** — this lane's own drawn specimens (the 166-row boil draw, `pricing/boil-draw1.md`) convert through lane 13's reads as their captures land; other lanes' queued reads with held bodies likewise.
2. **Draws under lane 13's draw specification** where hit sets are draw-ready (the capability territory's draw, when lane 02's derived-set intake lands its hit set, is this lane's standing instance).
3. **Pass-2 priced follow-ons** — the owed items below that do not depend on the waited-on input.

## Scoping — the acct-cik module set for this lane

From `~/workspace/acct-cik-scout2/main/database_filter/defs/`; every comparison for this set runs against this set, no other.

- **Primary (the hourly diff runs against these):** `gen_regex.py` (standards cites, valuation models, hedging context — std/fv seed inventory); `acct_std.py` (issuer terms, standard-id forms — std family); `exclusion_regex.py` (issuance/adoption, entity-exclusion, non-derivative forms — transition/def seed inventory); `prefiltered_lib.py` (the EvidenceReason/NoiseReason taxonomy the family structure follows); `regul.py` (regulatory lists — reg family).
- **Watch (compared when the primary diff touches them):** `contract.py` (definitions/headers — def/doc adjacent); `shared_context.py` (shared fragments the primary modules import); `refer.py` (exhibit/reference nouns — incorporation-by-reference family, exhibit-index windows); `trading_regex.py` (trading-purpose forms — purpose family).
- **Out of scope:** the per-class modules (`ir_regex.py`, `fx_regex.py`, `cp_regex.py`, `cr_regex.py`, `eq_regex.py`, `crypto_regex.py`, `misc_regex.py`) — the class lanes' sets; `derivatives_core.py`, `derivative_lib.py` — core / lane 03; `table_definitions.py`, `table_processor.py` — the table side; `verb_core.py`, `verb_regex.py` — capability vocabulary is register-sourced, and gen's verb lists are in scope via `gen_regex.py`.

## Records of record

- **Pass reports** — `pricing/boil-pass1.md` (script `pricing/boil_pass1.py`; data `pricing/boil-pass1-data.json`). Later passes land beside it under `pricing/`.
- **Feature registry** — the `boil.forms` / `boil.share` / `boil.residue` entries in `register/FEATURES.md`; deposits in `register/knowns.csv`.
- **Reconciled programme state** — `RECONCILIATION.md`.
- **Inventory of record** — `harvest/acct-cik-inventory-2026-11-29.md` (dated editions supersede); hourly diffs in `harvest/acct-cik-diffs/`; growth queue `harvest/acct-cik-growth-queue.csv`.
- **Candidate sources of record** — `mining/kmeans-pass1.md`, `mining/bakeoff-pass2.md` (lane 03); `pricing/cp-enlarged-pass1.md` (lane 06); `pricing/nonuse-pass4.md` (lane 11).

## Owed items (checkable; each is discharged by the record named)

- **Class-frame widening at combination adoption:** the pass-2 class frames priced sub-floor (1–4 windows per spotting; record: `pricing/boil-pass2.md`), so the boil share is priced inside the class lanes' own leaf frames when combination pricing lands in their trees — the combination candidate of record is A1 anchors × t = 0.90 on the pooled frame, carried on that basis.
- **AOCI table-shape form**, priced with lanes 08/10 against R-D2's specimen set — discharged by the joint pricing record `pricing/aoci-signature.md` (agreed with lanes 08/10, 2026-11-29; assembly of record: the Darling pair as named in `pricing/table-eras-census.md` plus enlarged-panel AOCI rows named at assembly). First fire landed: sibling run `derivative-aoci-signature-20261129-20261130T010348Z` (lane 10) with lane 09's phrase-side run `deriv-aoci-phrase-20261130T023754Z` in its window; the signature is **carried, neither kept nor eliminated** — extraction iteration 1 failed its positive specimen on named defects routed to lane 08, and lane 09's statement (phrase forms are context on this assembly, not a separator) is entered in the joint record. The item discharges at extraction iteration 2, whose assembly is named in the joint report (27e3ac2): the module's full ten targets (SPECIMENS 2 + PANEL 8 — Arbor, Santander and Intuit rows included, their bodies staging with lane 10's run), same fire form, lane 09's phrase side re-firing in that window and matching the ten. **Discharged for the scored set on the joint record**: second fire `derivative-aoci-signature-20261129-20261130T024414Z` keeps the signature (fires only on Darling ir; 6 as-expected / 0 contrary / 1 unreadable), and lane 09's phrase statement for iteration 2 (run `deriv-aoci-phrase-20261130T024907Z`, readings identical to iteration 1) is entered beside it — the separator is the mechanical signature, invisible at phrase grain. Named residue carried forward: the three not-held rows (1253986 FY2011 ir panel_mixed, 811830 FY2010 ir panel_mixed, Intuit 896878 FY2009 ir panel_boundary — bodies not in the staged set) at lane 13's assembly seat, their phrase readings owed at lane 13's next assembly fire; the Home Depot block-location weakness at lane 08's extraction seat.
- **Hourly convergence gaps** as the diff emits them — discharged by their disposition in the next pass report's reconciliation line and in lane 13's growth queue.
