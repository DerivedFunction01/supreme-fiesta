# Battery partition — by-class index

Finding: the battery waves carry no class partition key. Verified
2026-12-18 over every record in fireable/d1.json (44), d2.json (14
records), d3.json (25 records), d4.json (20) — 103 records total:
no record carries a `risk_class` field. Records carry `branch`,
`kind`, `era_branches`, `form_id` — none of these is risk class, and
`branch` must not be read as one.

Consequence: the battery partition in tranche 1 is an index, not a
split. `manifest.json` in this directory maps each wave to its file,
count, and record keys. No class labels are fabricated for battery
items.

The per-class battery files themselves are tranche 2 work in the
partition plan: they require a priced derivation of each form's class
from its anchor/instrument semantics (the same derivation the catalog
already carries for its candidates), landed per class with the
set-equality gate. Until then the pooled wave files remain the
battery of record and every consumer path is unchanged.
