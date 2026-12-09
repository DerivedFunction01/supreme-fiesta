# Two-Stage Compiler — Step 2 Census, Lane A: the Battery Population

## Findings

1. **The battery in the current tree is 478 leaves, not 433 — and the quoted-operand population is unchanged at exactly 118.** `harvest/build_leaves.py` as it stands emits 478 leaves (226 NEAR, 223 phrase, 29 term). The plan's 433 / 181 figures are the battery of `harvest/NEAR-COUNTS-REPORT.md` (2026-11-30). All growth since (+45 leaves, +45 NEAR) is bare-operand forms: the current NEAR split is **108 bare / 118 quoted / 0 other**, and the mechanism separation re-verifies exactly on the current battery — all 108 bare NEAR leaves counted nonzero in the master; all 118 quoted leaves recorded zero (70 in the master) or unrecorded (48, the unmerged ndv shard). No exceptions in either direction.
2. **The register verification is exact: 109 covered, 9 successor-less, no tenth.** The two standing registers carry 109 successor mappings (57 in `pricing/cr-near-reexpression.json` by `supersedes_leaf`; 52 in `pricing/tuning-step0-nd-flat.json` by its `from` text). Every one of the 109 originals is a quoted-operand battery leaf; no register covers a leaf outside the quoted set; no other `pricing/tuning-*.json` sibling carries a supersession mapping in either form. The successor-less quoted leaves are **exactly the plan's named 9** — the list in the Objective is confirmed leaf-for-leaf, and there is no 10th uncovered leaf.
3. **Successors are not battery leaves.** 0 of the 109 successor ids appear in `build_leaves.py`; they enter the compiled set from the registers alone. The 57 CR `ndx` successors are counted in the master (summed recorded totals 77,531); the 52 step0 `ndf` successors are counted nowhere in the master — their counts stand priced in `pricing/near-tuning-pass-price.md` (UNREAD, below).
4. **44 leaves refuse under the anchoring rule** (owner ruling, compile-time): evidence-role leaves whose form is negation/stance/context-only with no derivative-core or class leg. The class is dominated by the nonuse/negation NEAR family (24 `nu_*` leaves: zero/nil/none/not NEAR outstanding/notional/respectively/material — negation tokens against anchor terms only) and the stated-zero probes (all 6 `zero_*`, bare and quoted alike). These leaves' priced use survives as fence-set and leg material in Stage B compositions; as emitted queries they refuse, distinctly from every syntax refusal. 4 of the plan's 9 successor-less leaves refuse on this ground and never reach re-expression: `gen.zero_fv_none`, `gen.zero_fv_nil`, `gen.zero_fv_0`, `gen.near_reclass_aoci`.
5. **The compiled emitted set is 399 leaves: 583 leg instances over 344 distinct legs.** Dedupe is real but shallow below the phrase core: 64 legs are shared by ≥2 leaves, 280 are single-use. The shared core is the CDS phrase pair (`"credit default swap"` ×30 leaves, `"credit default swaps"` ×27), the `"fair value"` phrase leg (×23), the callable/CMS instrument phrases (×9 each), and the subject-proximity NEAR legs of the ndxv forms (`company NEAR(4) entered/purchased/sold` ×8 each). The firing plan fires those legs once; everything downstream is local set algebra over their stored sets.
6. **The counts master is a 2001–2025 record; it carries no pre-2001 cells.** Per-class era pricing from the master is therefore one-sided (2001+ totals below). Pre-133 era behavior (e.g. IR `designated` pricing post-2001 only, `notional` as the pre-133 anchor) rests on the class lanes' fixture-pricing records, not the master, and is carried into dispositions as family notes, not counts.
7. **Cap pressure sits in the shared core, as the firing-order ruling expects.** 33 leaves carry a capped cell (a single form×year cell at the 10,000 cap, relation `gte`): 15 are emitted leaves (the derivative-core and class-context forms: `gen.derivative`, `gen.forward`, `gen.futures`, `gen.option`, `ir.interest_rate`, `fx.currency`, …), 12 are legs, 6 are anchor-refused. Any fire of those 15 prices its year/form cap-splits in; no class-specific evidence NEAR leaf is capped.

## Disposition tally (all 478 leaves)

| Disposition | Count | Form |
|---|---|---|
| lowers-clean | 284 | phrase 199, term 21, bare NEAR 64 — EFTS-native as authored, validator-clean under `families/eftsleaf.py` (0 violations over the 252 non-NEAR leaves) |
| lowers-with-loss — standing successor | 109 | the quoted original refuses as authored (`near-operand-not-bare-token`); the register successor is its compiled form |
| lowers-with-loss — new re-expression | 5 | successor-less and anchored; forms proposed in the table of the 9 |
| lowers-with-loss — width basis | 1 | `ir.nu_nil_swaps_last` (`nil NEAR(14) swaps`): width 14 outside the priced set (6/8/10/15/20/35), no register successor; admitted only with a mining basis named |
| refuses — unanchored | 44 | negation/stance/context-only, no derivative-core or class leg (families below) |
| shared legs — not emitted standalone | 35 | anchor set 6, context sets 6, contamination legs 2, statement-location/AOCI signature sets 19, generator pool terms 2 |

Compiled emitted set: **399 leaves** (284 + 109 + 5 + 1). By class: gen 82, ir 91, fx 47, cp 35, cr 78, eq 54, crypto 12.

## The NEAR population by family

| Family | Leaves | As authored | Compiled disposition | Loss / obligation |
|---|---|---|---|---|
| CR ndv subject-verb CDS (the NEAR report's nd3l) | 48 | quoted both operands; uncounted (shard unmerged) | lowers-with-loss via `cr-near-reexpression.json` (ndx/ndxv forms) | phrase position unbound at document level — ChainSpec binds subject+verb spans to the CDS phrase span at sentence scope; 48 successors carry width-4/2 subject-proximity legs and 24 carry width-30 legs, both register-priced |
| CR nd_cds grain (cds NEAR notional / fv @20, sg+pl) | 4 | quoted; recorded zeros | lowers-with-loss via ndx successors; counted in master (Σ 77,531 over all 57 ndx) | fv forms split to a `"fair value"` phrase leg + `swap NEAR(20) value` leg; phrase position unbound |
| CR protection / reference | 5 | quoted (`near_cds_notional`, `prot_bought`, `prot_sold`, `near_ref_entity`, `near_ref_obligation`) | lowers-with-loss via ndx successors | same obligation |
| IR callable / CMS compositions | 32 | quoted first operand; recorded zeros | lowers-with-loss via step0 ndf successors | phrase AND-leg + head-token NEAR over the anchor set (designated / fv / notional / outstanding × 20 / 35); fv legs split as the CR grain; counts not in the master (UNREAD price record) |
| GEN nd activities (derivative / futures / swap activities) | 12 | quoted both operands | lowers-with-loss via step0 ndf successors | same form; counts not in the master |
| FX participating forward(s) | 8 | quoted first operand | lowers-with-loss via step0 ndf successors | same form; the phrase-form tail leaves stand counted separately |
| Bare NEAR, priced widths, anchored | 64 | valid as authored | lowers-clean | — |
| Bare NEAR, statement-location signatures (`gen.sig_*`) | 15 | valid as authored | shared legs, not emitted | statement-location sets; priced use is as intersected legs in statement/AOCI compositions |
| Bare NEAR, nonuse/negation forms | 27 | valid as authored, counted nonzero | refuses — unanchored | zero/nil/none/not against anchor terms only (`zero_not_*` 3, `nu_*` 24 incl. `fx.nu_date_*` 2) |
| Bare NEAR, width basis owed | 1 | `ir.nu_nil_swaps_last` | lowers-with-loss — width basis | width 14; basis owed from the mining record |

## The 9 successor-less leaves — verification and disposition

Confirmed exactly the plan's list; every one is a quoted-operand battery leaf with no mapping in either register (checked against both registers and all `tuning-*` siblings).

| Leaf | Query | Disposition |
|---|---|---|
| `gen.zero_fv_none` | `none NEAR(10) "fair value"` | refuses — unanchored (negation token + anchor term only) |
| `gen.zero_fv_nil` | `nil NEAR(10) "fair value"` | refuses — unanchored |
| `gen.zero_fv_0` | `0 NEAR(10) "fair value"` | refuses — unanchored |
| `gen.near_reclass_aoci` | `reclassification NEAR(20) "accumulated other comprehensive income"` | refuses — unanchored (AOCI vocabulary only; its R-D2 use is as a leg against a derivative leg) |
| `ir.near_ir_swap` | `"interest rate" NEAR(6) swap` | lowers-with-loss — new re-expression: `"interest rate" AND rate NEAR(6) swap` |
| `ir.near_swap_fv` | `swap NEAR(20) "fair value"` | lowers-with-loss — new: `"fair value" AND swap NEAR(20) value` |
| `ir.nd_swap_near35_fv` | `swap NEAR(35) "fair value"` | lowers-with-loss — new: `"fair value" AND swap NEAR(35) value` |
| `fx.near_fx_notional` | `"foreign exchange" NEAR(20) notional` | lowers-with-loss — new: `"foreign exchange" AND exchange NEAR(20) notional` |
| `cp.near_comm_fv` | `commodity NEAR(20) "fair value"` | lowers-with-loss — new: `"fair value" AND commodity NEAR(20) value` |

The five new forms follow the registers' own pattern (phrase as AND leg; NEAR over bare tokens — the phrase's head token, or the `fair NEAR value` pair reduced to `… NEAR(w) value` with the phrase leg carried; width retained). Their loss is the family loss: phrase position unbound at document level, a ChainSpec obligation. All five are uncounted in any valid form — they are step 5's new-measurement core, with the 109 successors' step0 half (52, uncounted in the master).

## Anchor-refusal families (44, all evidence-role)

| Family | Count | Leaves |
|---|---|---|
| nonuse/negation NEAR (`nu_*`) | 24 | `gen.nu_*` 22 + `fx.nu_date_used`, `fx.nu_date_entered` |
| stated-zero probes (`zero_*`) | 6 | `gen.zero_fv_*` 3 (quoted), `gen.zero_not_*` 3 (bare) |
| AOCI / reclassification phrases | 7 | `gen.accum_oci`, `gen.reclass_out_of_aoci`, `gen.reclassed_out_of_aoci`, `gen.amounts_reclassed_aoci`, `gen.reclass_adjustment`, `gen.reclass_adjustments`, `gen.near_reclass_aoci` |
| dedesignation state-word forms | 3 | `gen.dedesignated`, `gen.dedesignation`, `gen.no_longer_designated` — the DEDESIGNATED detector composes these sets with a derivative leg; standalone they anchor nothing |
| crypto mention forms | 3 | `crypto.digital_asset`, `crypto.digital_assets`, `crypto.stablecoin` — mention mass (R-B14 compositions carry the derivative leg separately) |
| verb-only | 1 | `gen.entered_into` — a tense-gate leg in the build's own terms, not an evidence query |

Anchor test, as applied: a leaf is anchored iff its query carries a derivative-core token (derivative/hedge/swap/forward/future/option/cap/floor/collar/swaption/warrant, the CfD phrases, the fixed-leg phrases `pay fixed` / `receive fixed`) or a targeted class leg (IR `interest`, FX `foreign` + currency names, CR `cds` / `credit` / `protection` / `participation`, CP `commodity` + the specific names, EQ instrument/structure tokens, class-name tokens `credit` / `commodity` / `crypto`). Anchor terms (`notional`, `designated`, `outstanding`, `fair value`) do not anchor — per the register rule, "fair value" is not an anchor. Judgment calls, named: currency names are FX class legs (the SPEC S7 currency leaves exist as class rows); the statement-location family (`gen.sig_*`, AOCI statement forms) is dispositioned as legs by family, including its 5 equity-operand NEAR variants the token test alone would have passed — the equity there is a statement line, not the EQ class leg.

## The compiled set priced as a set

- **Legs:** 583 leg instances decompose to **344 distinct legs** — 201 phrase legs, 122 NEAR legs, 14 OR series, 7 token legs. 64 legs are shared by ≥2 leaves; the shared core (fired once, stored, intersected by every dependent family) is: `"credit default swap"` (30 leaves), `"credit default swaps"` (27), `"fair value"` (23), `"callable swap"` / `"callable swaps"` / `"constant maturity swap"` / `"constant maturity swaps"` (9 each), `company NEAR(4) entered` / `purchased` / `sold` (8 each), `swap NEAR(20) notional` and `swap NEAR(20) value` (5 each), the three `"… activities"` phrases (5 each) — plus the battery's own shared sets: the derivative-core leaves (`gen.derivative`, `gen.hedge`, `gen.hedging`, instrument phrases), the anchor set (`gen.notional`, `gen.designated`, `gen.outstanding`, `gen.fair_value`, `gen.counterparty`, `gen.oci`), and the fence vocabularies whose priced source is the refused `nu_*`/`zero_*` families themselves.
- **Counts cost:** 430 of 478 battery ids stand in the master; the 48 absent are exactly the CR ndv family (the unmerged shard). Counted leaves' recorded cell totals sum to 38,945,580 over 2001–2025 (gen 27,417,225; fx 3,201,970; ir 3,254,668; eq 2,934,050; cp 1,344,151; cr 756,638; crypto 36,878 — sums over recorded cells, split records included, so a leaf counted under several forms contributes per form). Uncounted in the master, named: the 52 step0 successors, the 5 new re-expressions, and the ndv originals' 48 (whose successors carry the counts instead for CR: the 57 ndx forms sum to 77,531).
- **Cap:** 33 leaves carry a capped cell (above); the 15 emitted ones are all shared-core/context forms, so cap-splitting prices into the shared legs' fires, once — no class evidence leaf needs its own split.
- **Era:** the master prices 2001+ only (Finding 6). Era-sensitive dispositions carried as family notes: IR anchor families price `designated` post-2001 only (the step0 callable/CMS successors inherit the originals' era semantics unchanged — the substitution slot rides the anchor set, era included); the pre-133 anchor of record is `notional`. No leaf's disposition changes across the era split; what changes is which anchor legs a class × era cell composes, which is step 3's firing plan, priced from the lanes' records, not this census.

## Basis note

Sources stand in the main checkout (branch `lane-03/a5-docform-cure`) — the finalized lineage does not carry `harvest/` or `pricing/`; they were read there, read-only. Every count above was re-derived by a command in this pass: `build_leaves.py` executed via importlib (478 leaves; kind/class/role tallies); NEAR operands parsed per leaf (108 bare / 118 quoted / 0 other; widths 20×73, 10×45, 8×29, 30×24, 15×21, 35×20, 6×5, 4×4, 5×2, 12×2, 14×1 over all 226); counts walked recursively over `harvest/efts-counts.json` (plain year cells and split records; 669 master keys, 430 battery ids present, year range 2001–2025); register coverage extracted from `supersedes_leaf` (57) and the step0 `from` texts (52), with all 13 `pricing/tuning-*.json` siblings and the tranche registers scanned for further mappings (none); validator run from the landed `families/eftsleaf.py` over all 252 non-NEAR leaves (0 violations) and over successor decompositions (all successor NEAR operands bare; successor legs: 131 phrase + 157 NEAR over the 109 forms).

UNREAD, with reasons: `pricing/near-tuning-pass-price.md` — the step0 successors' count record; not re-derived, so the 52 stand as priced-in-register, uncounted-in-master. `scratch/efts-counts/counts-nd3l.json` — the unmerged ndv shard; the NEAR report's account (3,600 mechanism-zero cells) stands in its place. `mining/query-shapes.md` per-pair distributions — the width-basis home; read only as cited by the registers, so the width-14 basis for `ir.nu_nil_swaps_last` stands owed, not verified. The master's 239 non-battery keys — other campaigns' leaves, outside this lane's population. Pre-2001 count cells — absent from the master by construction (Finding 6).
