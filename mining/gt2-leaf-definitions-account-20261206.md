# gt2 leaf definitions — unblocked by provenance recovery (lane 03, 2026-12-06)

Deliverable: mining/gt2-leaf-definitions-20261206.json
— the exact EFTS query texts for all 191 gt2_* leaves
of the finalized bundle's 224-leaf battery, each
carrying its provenance. The finalized seat's blocker
was that the texts exist only inside sealed
collection payloads; they do not. The gt2 generation's
source of record stands readable in the tree, and the
readable firing payloads cross-check it.

## Recovery, per leaf

The bundle's 224 leaf ids were read off the A7 slim
hit store (224 distinct; 191 gt2_* — the commission's
arithmetic exactly). Definitions were recovered from
two readable sources, hits-payload query winning
where both speak:

- 87 leaves — verified against BOTH the rev2 register
  (pricing/family-gentemplate-rev2-register.json,
  which carries all 253 generation leaves with their
  query fields) and a readable hits payload (the
  colab shard-2 jobs derivative-efts-hits-gtrev2a2 /
  gtrev2b2 and their re-drives): queries identical in
  every case, zero divergences.
- 96 leaves — resting on the rev2 register alone.
  These are the local shard-1 leaf sets
  (gtrev2a1/gtrev2b1), whose firing payloads are the
  sealed ones; the register is the generation's source
  of record (register ids == queue ids, 253 = 253,
  forms matching wherever a payload can check them),
  and each such leaf is flagged register_only on the
  deliverable's face.
- 8 leaves — gt2_alias_* forms defined only in the
  hits payloads (never registered); taken from
  gtrev2b2's leaves.json.

The arithmetic closes: 87 + 96 + 8 = 191; the
readable hits payloads carry 95 leaves = 87 + 8.

## The one apparent divergence, resolved

gt2_alias_cp_the_contracts appears in the counts
job's leaves.json with two different queries — that
payload lists both alias-expansion stems under one
id. Every hits payload (gtrev2b2 and all four
re-drives) carries exactly one: "commodity futures
contracts" AND "the contracts" — the form that fired
the bundle's hits, and the definition delivered.

## What this does and does not close

The sealed payloads were not opened and did not need
to be: no bundle leaf's definition rests on them
alone. The 96 register-resting definitions carry
generation-source certainty, not payload certainty —
if the finalized seat wants payload-grade certainty
for those 96, the commission's second form (a re-fire
in the standing harvest form over the bundle
assembly's fixture accession set) is the path, and
this definitions file is exactly the input that
re-fire consumes. On the definitions as delivered,
the finalized seat's scoring half (ingest, bundle
score with no refit, per-leaf hit-set comparison
first) has its full 191-leaf input.
