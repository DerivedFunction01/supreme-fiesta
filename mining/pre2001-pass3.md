# Pre-2001 mining — pass 3: the chain-head re-run against the current register (2026-12-03)

Findings first. The re-run the lane file owed — a chain-head
re-run over the corrected store with updated figures carried
into `mining/pre2001-pass1.md` — is discharged by this pass.
Store of record: sha256 `f2ce82b5…4f8f` (the corrected store
pass 2 mined; unchanged). What moved since pass 2 is not the
store but the register and the battery: prices here are
against the current register (`knowns.csv`, 35,520 lines at
staging, against 1,394 at pass 2's staging), and the leaf
battery has grown past the 182-leaf era form.

Run of record `derivative-mining-pre2001-pass3-20261203T163647Z`
on local-main (MSI), daemonized form, exit 0, ran-green,
finished 2026-12-03T16:42:47Z; outputs
`mining/pre2001-pass3.json` (816,543 B, sha256 902efb71…),
`mining/verbs-pre2001-pass3.json` (972,633 B, sha256
7430ddc6…), `mining/glue-pre2001-pass3.json` (77,617 B,
sha256 0237577b…) — pulled hashes match the run record.
The pass's first local-main fire
(`derivative-mining-pre2001-pass3-20261203T150106Z`) failed
at upload on a closed SSH connection; its successor
(`…T150240Z`) showed process presence for 93 minutes with
zero progress evidence and an unenforced 3600 s timeout, and
stands in its starting face as a stalled execution — the
daemonized re-drive above is the run of record under the
seat's named rule (first terminal record carries the
discharge).

## Corpus identity with pass 2

Docs mined 487, failures 0, tokens 26,446,727 — identical to
pass 2 on every corpus number, as an unchanged store
requires. FY split {1996: 100, 1997: 98, 1998: 98, 1999: 98,
2000: 93}; panel user split 218/269. The carrier table is
identical to pass 2's, docs and panel agreement both (the
agreement method was re-derived from the pass-2 JSON and
reproduces its published figures exactly before being
applied here): `ir.near_ir_swap` 202 / .733, `ir.irs_pl`
167 / .778, `ir.near_swap_notional` 140 / .750,
`fx.near_currency_forward` 168 / .661, `fx.currency_swaps`
70 / .829, `fx.cross_currency` 10 / 1.00, `cp.near_comm_fv`
145 / .855, `cp.commodity_derivatives` 47 / 1.00,
`cp.near_comm_notional` 59 / .915, `cp.commodity_futures`
101 / .842, `gen.hedging` (user) 368 / .535, `gen.notional`
(user) 242 / .715. Pass 1's and pass 2's era readings stand
unchanged; no specimen order goes to lane 13's conflict
queue from this pass.

## What the current register reprices

The register side is where the pass earns its keep: 211
leaves carry register pricing (`leaf_reg`) over the decided
register — 1,662 single-active register cells in the run's
own summary line — against the 1,394-line census pass 2
priced against. Corpus mention totals in the run's summary:
generic 91,920, instrument 114,140. The battery in its
current form fires 247 leaves over the era store (the
182-leaf era battery of passes 1–2 has been extended by the
programme's later families); per-leaf register states ride
in the deposited JSON for lane 13's and lane 14's
consumption.
