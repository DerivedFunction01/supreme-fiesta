# Lane 14 leaf set — for lane 13's Item 2 cross-class co-occurrence pass

Findings first. The set carries **1,448 leaf rows (1,448 distinct leaf ids)** —
every leaf lane 14 has priced or holds in its fragments, each with its exact
cascade expression as carried in the pricing files, verbatim (no rewriting, no
case folding; EFTS is case-insensitive as a query property only). **1,427 rows
carry a recovered expression; 21 rows are UNRECOVERED** (named below — the
expression exists in no named source at this seat, and none was invented).
**Divergences: zero** — no leaf id carries two distinct expressions anywhere in
the fragments; 49 rows are the same (id, expression) priced in several
fragments and appear once with all carrying fragments listed. Machine form:
`pricing/lane14-leaf-set-20261204.json` (per row: leaf_id, family, class as
carried, tier, era_scope where the records state one, form_kind, expression,
sources with file + commit).

## Census by family

| family | rows | what it is |
|---|---|---|
| menu | 493 | instrument-menu registers (chain anchors 5, clique 112, clique-ext 87, C1 74, C2 37, C4 148) + 30 chain/clique combination rows |
| gentemplate-rev2 | 253 | family-gentemplate-rev2-register.json |
| gentemplate-rev1 | 234 | family-gentemplate-register.json |
| beacon-chain | 96 | firing register 62 + 33 priced chain combination rows + 1 unrecovered |
| v27 | 71 | v27-candidate-firing.json (68 leaves + 1 held-out + 2 supplement) |
| cr-near-gen | 62 | cr-near-gen-tranche1.json |
| cr-near-reexpression | 57 | cr-near-reexpression.json (the 57 CR NEAR re-expression leaves) |
| cr-pass1 | 52 | cr_census.py PATTERNS (document-level regex battery) |
| cr-pass3 | 37 | cr_pass3.py P3 leaves/NEARs + 3 combination rows + 6 unrecovered EFTS ids |
| cr-pass2 | 31 | cr_pass2.py leaves/NEARs + 6 tree rows (several pass-1 ids merge into these rows on identical regex) |
| entryverb | 16 | family-entryverb-queue.json forms, merged with both scoring fragments |
| v29-grammar-chains | 30 | v29-grammar-chain-firing.json (query texts machine-verified at fc721061) |
| v29-guard-fixes | 8 | 2 legs recovered from the v2.9 delta query register + 6 unrecovered |
| checklist-locks | 8 | demoted hard locks named in lane 14's checklist-extraction fragments, all unrecovered |

## Census by family × class (class as carried)

| family | ir | fx | cp | eq | cr | gen | sh | shared |
|---|---|---|---|---|---|---|---|---|
| beacon-chain | 20 | 17 | 19 | 15 | 17 | 8 | – | – |
| checklist-locks | 2 | 2 | – | 2 | 2 | – | – | – |
| cr-near-gen | – | – | – | – | 62 | – | – | – |
| cr-near-reexpression | – | – | – | – | 57 | – | – | – |
| cr-pass1 | – | – | – | – | 42 | 10 | – | – |
| cr-pass2 | – | – | – | – | 31 | – | – | – |
| cr-pass3 | – | – | – | – | 37 | – | – | – |
| entryverb | 3 | 1 | 1 | 1 | 1 | – | – | 9 |
| gentemplate-rev1 | 48 | 48 | 48 | 48 | 32 | – | – | 10 |
| gentemplate-rev2 | 53 | 52 | 50 | 44 | 31 | – | – | 23 |
| menu | 142 | 91 | 107 | 91 | 62 | – | – | – |
| v27 | 12 | 5 | 3 | 6 | 6 | – | 39 | – |
| v29-grammar-chains | 3 | 8 | 4 | 6 | – | – | – | 9 |
| v29-guard-fixes | 2 | – | 4 | – | – | – | – | 2 |
| **total** | **285** | **224** | **236** | **213** | **380** | **18** | **39** | **53** |

Class notes: `sh` is the v27 register's own shared-scope label and `shared`
the label the v29/entryverb/gentemplate registers carry — both stand as
carried, not folded into `gen`. The grammar-chain leaves carry class `shared`
in the delta register with a per-leaf `compiler_class`; the row's class is the
compiler_class and the register's own label is preserved on the row as
`class_as_carried`. cr-pass1's `gen` rows are the pass-1 battery's
other-class specimen patterns (`oth_*`, family `other_class` in cr_census.py).

## The UNRECOVERED set (21, leaf-exact)

No exact expression for these stands in any named source at this seat; each
row names its carrying fragment in the JSON.

- **v29 guard-fix legs (6)** — cascade rule/branch ids referenced by the coded
  triggers in `v29-guard-fixes-20261204.json`; their expressions are
  cascade-internal and stand in neither delta query register on hand:
  `cp_k9_band_lock`, `cp_4to8_csa_nopo_lock`, `cp_4to8_mod09_era_po_unmet`,
  `cp_t2_beacon_lock`, `sh_comb_rc`, and the **leg A local census form**
  (`v29_ir_s1_demote.legA_local_form` — assembly-assigned id; the fragment
  names no leaf id: the deciding census was filed as prose only, no pattern
  recorded — the standing A2-pass defect). By contrast the trigger's other two
  leaf legs ARE recovered from the v2.9 delta query register and enter with
  expressions: `ir_clos_swap_exp_v26` (`swap NEAR(15) expired`) and
  `cp_fp_utility_power_mktg_v28`.
- **Demoted hard locks (8)** — named in lane 14's checklist-extraction
  fragments' demotion lines with ACTIVE shares and era bindings, but no
  expression: `cr_t1_beacon_lock`, `cr_t2_beacon_lock`, `eq_corp_notional_lock`,
  `eq_v22_liab_or_trs_lock`, `fx_3plus_k4_lock`, `fx_t2_beacon_lock`,
  `ir_t1_beacon_lock`, `ir_t2_beacon_lock`. (`cp_t2_beacon_lock` above is the
  ninth lock id and is counted once, under v29-guard-fixes.)
- **Beacon L1 incumbent companion (1)** — `ir.near_swap_outstanding`, held in
  the beacon fragments as the ir chain's L1 link companion; not banked in any
  delivered store and in neither delta register on hand.
- **EFTS participation/context leaves (6)** — priced on counts in the cr-pass3
  addendum against lane 02's merged counts master (443 leaves), whose leaf
  definitions do not stand in this repo: `cr.near_participation_swap`,
  `cr.risk_participation`, `cr.risk_participations`, `cr.swap_participation`,
  `cr.swap_participations`, `cr.near_credit_swap`. Note `cr.swap_participation`
  is a distinct leaf from the cr_pass2.py regex leaf `swap_participation`,
  which enters with its regex.

## Form notes (what the expressions are, per family)

- **EFTS leaves** (menu, beacon firing register, entryverb, v27, v29 grammar
  chains, gentemplate rev1/rev2, cr-near families): the `query`/`form` string
  exactly as the register carries it.
- **CR pass leaves** (cr-pass1/2/3): these passes priced at document level, so
  the expression as carried is the **regex** from cr_census.py / cr_pass2.py /
  cr_pass3.py (form_kind `regex` / `regex_ignorecase`), and the passes' NEAR
  forms are carried as their (leaf_a, leaf_b, width) tuples
  (`NEAR(a, b, w)`, form_kind `near_tuple`). Their EFTS counterparts are the
  cr-near-reexpression / cr-near-gen leaves. The passes' tree and family-union
  nodes (T_strict, T_tier1, P_general, P_named, T_full, T_anchor, P_rev,
  BASKET_any, T_p3) enter as combination rows with the composition as the
  fragment states it.
- **Combination rows** (menu chain/clique ≥2/≥3/≥4 per class, 30; beacon
  chains, 33): the expression is the construction as the family spec states
  it — menu chain = anchor strict phrase ∧ successive intersection over the
  class path links; menu clique = ≥1 instrument–position pair ∧
  instrument–instrument pairs connecting ≥k instruments; beacon chain =
  L0 anchor → ∧ L1 companions → ∧ branch leaf union, successive intersections
  over hit sets. The constituent leaves all stand in the set individually.
- **A2 first pass**: its stands/rejects are group references over leaves and
  combinations already in this set (menu chains, beacon forms, v27 strata,
  entryverb, gentemplate) and add no leaf of their own; its 155 v29 s1 combos
  are branch seats (S3_RESID|branch|…), not leaves, and carry no leaf
  expressions — they do not enter. The JX conjunctions likewise are
  feature-pair composites over cascade internals, not leaves in these files.

## Sources

cr-pass1/2/3 fragments + cr_census.py / cr_pass2.py / cr_pass3.py;
instrument-menu-family.md + tuning-menu-chain.json + tuning-menu-clique.json +
tuning-menu-clique-ext.json + tuning-menu-c1/c2/c4.json + the menu-chain
scoring fragments (304b71f4, f829ebe1, fc78669e, 0d7a3e23f);
beacon-chain-firing.json (9f160200) + the beacon scoring series incl. the
re-issuance (6f436840); entryverb queue + scoring fragments (db7aa459,
e40082a7); v27-candidate-firing.json + the v27 scoring series; v29 grammar
chain firing (fc721061) + scoring (2486e272) + guard fixes (c4b06ca4), with
two legs recovered from the v2.9 delta query register
(~/workspace/fiesta_delta_v29/production/query_register.json);
family-gentemplate-register.json + family-gentemplate-rev2-register.json with
their scoring fragments (0811ebd6, b7119162, d6c61ea8);
a2-reaudit-first-pass-20261204 (9ed88cba); cr-near-reexpression.md/.json +
cr-near-gen-tranche1.json; lane 14's checklist-extraction fragments
(30cdd49d, 77cbceff, 8425b58f).
