# Cutover amendment on the lane 11 surface — case audit and
maximal-migration inventory

Coordinator broadcast 2026-12-04 (plan amended on scratch
at 731dbc8f): maximal migration replaces the admission
threshold; EFTS is case insensitive.

## Case audit (owner fact applied to this seat's leaf sets)

EFTS folds case, so case variants of a leaf are one leaf.
Audited every leaf set this seat owns:

- gentemplate rev2 register (253 leaves): 0 case-variant
  duplicate pairs; operand case uniformly lowercase (the
  only uppercase in forms is the NEAR(w) operator token).
- gentemplate rev1 register (234 leaves): 0 pairs.
- entryverb queue and rev2 counts queue: 0 pairs.
- No price this seat has filed turns on a case distinction.
  One standing consequence recorded for the home: forms
  generated from attested sentence text must be lowercased
  at generation (sentence-initial capitals and the May/may
  pair are not distinctions EFTS can carry — the v2.9 May
  family's separation rests on context tokens, which is
  the only form available); canonical normalization lives
  in the generators home, below.

## Maximal-migration inventory — generator line machinery

Live machinery (migrates to the commissioned home,
behaviour-exact):
- pricing/family_gentemplate_rev2_generator.py (180 lines)
  — the current crossing generator: dimension inventories,
  bare-plural cure, delta schema emission, Gate-7 validator
  port. Home: families/generators (commissioned below).
- pricing/family_gentemplate_rev2_extract.py (51) and
  pricing/family_gentemplate_extract.py (69) — register
  evidence extraction feeding the generators' dimension
  prices. Same home.
- pricing/family_entryverb_probe.py (113) — the evidence-
  string pricing core (register rows → evidence strings →
  leaf-form evaluation → state tallies) that every lane 11
  probe re-implements; the core migrates with the
  generators, the family's queue data stays in pricing/.

Superseded (stands named, does not migrate):
- pricing/family_gentemplate_generator.py (rev1, 113) —
  superseded by the rev2 generator in the same role; its
  output register is of record and the rev1 account prices
  from it. Concrete reason: it is the provenance artifact
  of a priced register, and rev2's generator is its
  successor in the home — two generators for one family in
  the home would recreate the private-copy defect under a
  shared roof.

One-off priced probes (stand named, concrete reason):
- pricing/nonuse_pass1.py, nonuse_pass3.py (+ _probe),
  nonuse_zero_probe.py, nonuse_gapchain_probe.py,
  nonuse_n1c_boilchain_probe.py, nonuse_ngram_probe.py,
  nonuse_mlbasis.py, nonuse_exited_draw.py,
  nonuse_near_smoke.py — each is a single-use measurement
  instrument whose value is the frozen pairing of its leaf
  tables (data, filed with its account) and the evidence
  core at pricing time. The shared mechanism inside them
  is the evidence-pricing core, which migrates (above);
  the probes themselves have no second run to serve, and
  re-homing leaf tables of record would move data, not
  machinery. If any probe's question reopens, it re-runs
  on the homed core.

Already migrated: the templates family's token-window core
(Phase B landing, lane-11/cutover-templates f49a25400) and
mining/sliding_templates.py's span form, whose home is
families/templates.py as vendored.

## Home commission (to the finalized seat, via coordinator)

families/generators: the leaf-generation family home —
dimension-inventory crossing with attested/generated
provenance emission, the delta leaf schema, compile-time
validators (Gate-7 port), canonical case normalization of
generated forms, and the register-evidence extraction +
evidence-string pricing core the lane probes share. Lane 11
builds the master-side form on its cutover branch (as with
token_templates) for the finalized seat's adoption at the
merge, unless the finalized seat names a different shape.
