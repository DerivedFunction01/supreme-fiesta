# Lane 05-fx-cascade — FX cascade

Goal: Foreign-exchange class classification across eras, currency-name forms.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Relevant acct-cik set — first look / scoping pass (2026-11-29)

Named against lane 02's inventory (`harvest/acct-cik-inventory-2026-11-29.md`, edition of record for this lane's hourly convergence look; the scripted diff runs against this set):

- **Class library (primary):** `defs/fx_regex.py` — FX strict/soft/loose/context/risk variants; source of `battery/fx.json`. Function-level composition (372 lines, no top-level lists), so the hourly look tracks it by module, not by list extraction.
- **Core composition:** `defs/derivatives_core.py` (BASE instrument compounds — swap/forward/collar/futures/option × class), `defs/derivative_lib.py` (per-class family assembly), `defs/regex_lib.py` (compound builders, verb lookbehind/lookahead discipline).
- **Shared context the FX forms price against:** `defs/shared_context.py` (SUBJECTS / self-reference forms, determiners), `defs/verb_core.py` + `defs/verb_regex.py` (verb and negation classes — stance and non-use forms), `defs/prefiltered_lib.py` (EvidenceReason/NoiseReason candidate taxonomy), `defs/exclusion_regex.py` (false-friend/exclusion forms), `defs/hypo.py` (hypothetical/sensitivity forms — Item 7A era prose), `defs/gen_regex.py` (`gen.*` leaves: outstanding/designated/notional anchors the combinations price with), `defs/ir_regex.py` (CCIRS cross-grounding, R-B1 v2 — the fx/ir shared form), `defs/table_definitions.py` (position-table forms, FAS 161 era).
- **Currency specifics:** the 12 `fx.cur_*` leaves in `harvest/build_leaves.py` are this lane's row sources; inventory reconciliation of record: acct-cik's fx_regex names euro/yen only, the programme carries all 12 — no reverse gap.
- Out of set (other lanes'): cp/cr/eq/crypto/trading/misc/regul/acct_std/contract/refer modules, except where a specimen's cross-class prose names them (R-D8: judged per class).

## Owed items (checkable form)

- **FX pass 1** — DISCHARGED 2026-11-29: `pricing/fx-pass1.md` + `pricing/fx-pass1-data.json` (run `deriv-fx-pass1-20261129T154906Z`). Headline: carrier recall-complete on both bases; ≥2-anchor w35 tier at panel P .960 / INACTIVE 0/116 post-2001, not adopted pre-2001 (era split priced); exchange family carried as context post-2001.
- **Named specimens** — DISCHARGED 2026-11-29 in the pass-1 specimen section: 7084 FY2002 fx carried by the R-B12 generic∧currency∧use combination over the EX-13 (recall-side spotter, separation = decision stage's R-D4 boundary); 1193125 FY2010 fx fires carrier + filing-level JOIN and no anchor gate — the join priced, the tier's cost named.
- **FX pass 2 (open)** — Tier-2 adoption pick on the w20/w35 anchor frontier (coordinator's decision on pass 1's points); decision-stage separation of the carrier's 22 post-2001 / 6 pre-2001 INACTIVE fires (per-doc sets deposited in pass 1's data file as the baseline). Discharging record: `pricing/fx-pass2.md`.
- **FX hunt draws** — composed and sized in `pricing/fx-pass1.md` (currency-specific NEAR conjunction, symmetry pairing, 30/cell with idle-upsize toward 100); execution carried on lane 02's local hit-set bulk return (`store/efts/` unpopulated — lane 02's standing owed item). Discharging record: lane 13's unseen ledger rows for the fx strata + this lane's draw report, on the bulk return landing.
- **Idle-time standing work** — residue blind reads from lane 13's queue (the unseen ledger's 166 UNSEEN rows are all CP, scarcity order's first class; their bodies are EFTS-drawn and not yet held — reads actuate on lane 02's captures landing), deposits as commits under `queue/seen-pass1/`. Discharging record: the seen-pass1 commits and lane 13's ledger.

## Specifics source (owner, 2026-11-29)

FX has specifics: the currency lists. Currency-specific term lists (per-currency names and pairs) are row sources in their own right for this lane's hunt draws and leaf vocabulary — the FX cells are thin in every era (30/13/10/9/9 ACTIVE by era), so this lane's first work when staffed is building its draws from the currency-specific lists over lane 02's EFTS hit store, sized on the classifier's 30/100 form (§4 floor of 30 per cell, composed toward 100 where the hit population carries it), manual and EFTS until the decision pipeline arrives (SPEC §7, thin-cell rule).
