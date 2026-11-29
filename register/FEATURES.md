# Feature registry

| key | lane | type | definition | since |
|---|---|---|---|---|
| `ir.evidence` / `fx.evidence` / `cp.evidence` | 13-gold-register (seed) | string, carried in the row's `features` JSON under its class key | The evidence shape found in the source for that class, in the resolver's words: the position, absence, or exit shape and its year-end anchor (no long quotations). An INACTIVE row's evidence states the basis of the absence (explicit non-use statement, potential-only language, or looked-and-absent in a filing that would have disclosed a position). | 2026-11-28 seed |
| `ir.note` / `fx.note` / `cp.note` | 13-gold-register (seed) | string, carried in the row's `features` JSON under its class key, optional | Resolver's surfaced judgement calls and disagreement characterisations for that class row: panel roll-up vs class-flag divergences, cross-class convention calls (e.g. cross-currency swaps carried under FX), and prior-period events recorded for context (e.g. an earlier de-designation). Absent when there is nothing to surface. | 2026-11-28 seed |
