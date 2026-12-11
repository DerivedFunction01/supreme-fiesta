# Modal window pass 1 — potential-use family (lane 03, 2026-12-02)

## Reconciliation (owner-discoveries checklist, before any novelty claim)

- **Item 1 (permissive/potential-use language is not present
  use)** — this pass is that item's named completion. Already
  priced there: the RULES.md permissive principle, the NU-4
  compound ("may enter into / may use"), lane 07's near forms
  ("time NEAR/2 time", "may NEAR(5) swaps"). Nothing in this
  account re-claims them. What the mine adds, and the only
  novelty claimed: the family's window inventory itself — seed +
  mined anchors with era × state counts, the ACTIVE/INACTIVE
  collocate tables, and the attested-collocate basis under the
  guarded forms below.
- **Item 6 (every NEAR/search term bounded in the leaf)** — the
  four generated forms each carry their bound, named per form in
  the forms section below; no anchor stands alone in any form.
- **Item 4 (era/persona splits price separately)** — all counts
  below are stated per era × state cell in the output JSON; no
  cross-era price is claimed. Persona splits are not priced by
  this pass.
- **Generator2 reading** (firm-prose reference,
  acct-cik-scout2/main/old/old2/generator2.py +
  defs/template_definitions.py): the may+verb compound
  collocates are generator2-covered — "{company} may enter into
  {swap_type} contracts …" (template_definitions:289) is the
  NU-4 compound's generator twin, with "may terminate or
  de-designate … at any time" (:696) beside it; no novelty is
  claimed for the compound family. The adverbial/temporal
  anchors (from time to time, occasionally, periodically,
  in the future, in future periods, the deemed forms) do not
  appear among generator2's constructions in the survey — that
  divergence is named here and priced by this pass's counts,
  not carried as silent novelty.

## Findings

- Run `derivative-mining-modal-window-20261202T050958Z`,
  local-main, exit 0, wall 49.0 s. Output:
  `mining/modal-window.json` (anchor inventory, positional
  profiles, collocate tables, 16,869 n-gram candidates, 219
  mined-anchor rows, 4 candidate EFTS forms). Instrument:
  `mining/modal_window.py`.
- **Basis.** 236 bodies: the fixture stores hold 914 distinct
  accessions, of which 245 appear in the current register
  snapshot and 236 carry an ACTIVE_YE or INACTIVE key (137
  ACTIVE-keyed, 99 INACTIVE-keyed under the any-class rule:
  ACTIVE_YE if any class row is ACTIVE_YE, else INACTIVE if an
  INACTIVE row exists). The remaining 669 store bodies carry no
  current-snapshot state key and cannot enter a state-split
  pass; the join is the same one the slidex passes used.
  Populations (ACTIVE/INACTIVE bodies): pre2001 53/23,
  fas133 26/22, fas161 18/20, offsetting 18/18, asu 22/16.
- **Defect history, collected.** The first full run (T043926Z)
  mislabeled 9 bodies whose register rows carry UNRESOLVED
  adjudication text as INACTIVE; the cure (state keyed only
  from ACTIVE_YE/INACTIVE rows) then exposed a KeyError at the
  unit lookup (run T045445Z, exit 3) — the candidate set still
  iterated unkeyed accessions. Both are cured in the landed
  instrument (candidate set = keyed accessions); the settled
  run above is the corrected basis. Two earlier Counter-type
  crashes (inventory and mined-anchor increments on keyed
  defaultdicts) were cured as a class and smoke-gated (smoke
  run T042542Z, 12 units, all output paths exercised) before
  the full fire.
- **The family is ambient, and the discrimination is in the
  tails, not the head.** "may" occurs 23,945 times over all 137
  ACTIVE bodies and 12,914 over all 99 INACTIVE bodies — every
  body on both sides carries it, and its top collocates are
  general prose (which, result, have, business, time) on both
  sides. "could" reads the same way (8,829 / 5,648). The
  priced point forms stand because they are compounds; the
  bare modals discriminate nothing at window level, which is
  the mine's confirmation of item 1 from the corpus side.
  Month contamination in "may" is present but not dominant:
  yr0000 concentrates at offset +2 with concentration 0.20 in
  the pre-2001 ACTIVE profile.
- **Anchor readings.** "from time to time" skews ACTIVE
  (1,725 occ / 125 docs vs 607 / 88) but its collocates are
  credit-agreement amendment prose (amended, board, lender,
  shall) as much as derivative policy — a population marker,
  not a usage marker. "in the future" rides modal clusters
  (may 492, will 188, could 124 on the ACTIVE side). The most
  ACTIVE-skewed small anchor is "when deemed" (32 occ / 21
  docs ACTIVE vs 4 / 4 INACTIVE); "as deemed" reads 23/18 vs
  6/6. Thin cells, named: opportunistically (10 ACTIVE docs /
  4 INACTIVE), when deemed INACTIVE (4 docs), as deemed
  (18/6 docs) — thin reads as thin, not absence.
- **Mined tier.** The obligation/future modals dominate the
  seed windows (shall 20,329; will 19,520; would 7,954; can
  5,525) — ambient, entered in the inventory with counts, not
  promoted as potential-use discriminators. The mined forms
  that extend the family: at any time (1,419), deemed as a
  bare token (1,990), sole discretion (244 summed), as
  appropriate (318). Frequency adverbs generally/typically/
  primarily carry large ambient counts (6,993 / 1,220 /
  9,333) and no state discrimination at the head.

## Candidate EFTS forms (guarded shape; bound named per form)

Generated only where an instrument/class term stands within
±5 of the anchor at ≥5 occurrences in the corpus. Four forms
pass; the anchor-alone form is never generated.

| form | bound (checklist item 6) | corpus basis |
|---|---|---|
| may NEAR(10) future | named instrument term "future" — formally bounded, semantically weak: beside modals in this corpus "future" is predominantly the temporal noun, the futures-contract reading the minority; priced as a weak bound for lane 13 | 799 occ / 116 ACTIVE docs |
| could NEAR(10) future | same bound, same weakness | 390 occ / 81 ACTIVE docs |
| periodically NEAR(10) contract | derivative-context bound via the generic contract term | 19 occ / 15 ACTIVE docs |
| periodically NEAR(10) option | named instrument term "option" | 6 occ / 4 INACTIVE docs |

The thinness of this table is itself the finding for the
form-authoring lanes: at ±5, instrument terms almost never
stand next to the potential-use anchors in gold prose — the
family's usable EFTS surface is the priced compounds (NU-4
form), not new anchor×instrument pairs. Routed to lane 13 for
staging, lane 14 for the CR cautions, and lane 11 (non-use)
for the NU forms.

## Disposition (lane 11 reconciliation, bb4c3f65)

Lane 11 (non-use) received the pass at population scope (its
charter prices per class; the pooled counts carry no
class-scope price) and adopted the anchor inventory and the
negative result. **All four forms are returned, none staged
as a priced form:** the two "future" forms' bound fails
checklist item 6 in substance (the temporal-noun sense
dominates beside modals; a cp re-entry needs the contract
sense fixed in the leaf, priced per era at class scope);
"periodically NEAR(10) contract" may stand only as a generic
population leaf (its bound spots nothing under R-B12);
"periodically NEAR(10) option" is sub-floor on a generic
cross-class term (re-entry needs a class-qualified term,
era-stated count, class-scope price). The small
ACTIVE-skewed anchors and the mined tier are adopted at
lane 11 as context anchors for combination pricing, as NU
evidence: none. Lane 11's generator2 extension is also
recorded: the deemed forms and "opportunistically" appear in
none of its scoped acct-cik modules either — the divergence
runs from the tagging as well as from generator2.
