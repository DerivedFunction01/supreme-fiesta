# FX instrument-form satisfaction — lane 05's supply for the register seat's account

Joinable form: `pricing/fx-form-satisfaction.csv` (66 rows: 40
priced form × basis rows from pass 1, 26 generator-grid leaf rows).
Gold counts are register filings on the pass's priced bases where
the form fired — basis A post-2001 (register joined 166 docs: 39
ACTIVE / 116 INACTIVE / 2 EXITED), basis B pre-2001 (75 docs: 30
ACTIVE / 45 INACTIVE). A filing counts once per form it evidences;
family rows below dedupe within the family. This is lane 05's read
from its own passes; the head/tail split is the register seat's to
build.

## Gold mass per form family (unique register filings firing any family form)

| family | post-2001 ACTIVE / EXITED / INACTIVE-fired | pre-2001 ACTIVE / INACTIVE-fired |
|---|---|---|
| contracts (fxe/fc/fce phrases + currency-contract NEAR) | 37 / 2 / 15 | 29 / 4 |
| forwards | 36 / 2 / 10 | 28 / 3 |
| swaps | 25 / 1 / 8 | 25 / 3 |
| ccirs (cross-currency swap phrase) | 7 / 0 / 0 | 3 / 0 |
| options | 5 / 0 / 5 | 15 / 0 |
| fx-derivative generic phrases | 13 / 0 / 3 | 2 / 0 |
| futures (currency/fx futures phrases) | 1 / 0 / 0 | 3 / 0 |
| ndf (non-deliverable forward phrase) | 0 / 0 / 0 | 0 / 0 |

Per-form detail (docs, panel P/tp, gold by state) is in the CSV.
Head forms by gold mass: `n_currency_contract_w15` (A 37 / B 29
ACTIVE-fired), `n_currency_forward_w15` (35 / 28),
`n_currency_swap_w15` (25 / 25), `ph_fxe_contract` (18 / 9, panel
P .955 post-2001), `ph_currency_forward` (22 / 9),
`ph_currency_swap` (11 / 16, P .923 post-2001).

## Novelty yield per family — recent rounds (lane 03 bake-off → lane 05 pass 1 → round 1a reads → draw 1)

- **forwards** — one tail form, no new head form. The participating
  forward (register gold by read: Lakeland 798081) stands at zero
  specimens on both priced bases; its generator leaves
  (`fx.tail_participating_forward(s)`) are the family's live tail.
  Head novelty zero: `forward foreign` was the bake-off's emission,
  priced 1.0 on the full post-2001 basis in pass 1 (6 ACTIVE, 0
  INACTIVE fired) — a confirmation, not a discovery.
- **swaps** — no new form in lane 05's rounds. The CCIRS naming
  boundary (R-B1 v2) is lane 04's pass-3 novelty, double-grounding
  this family; from the fx side `ph_cc_swap` prices clean on both
  bases (7 / 3 ACTIVE, 0 INACTIVE fired either era).
- **ccirs** — no new form; thin and exact (see family table).
- **options** — no new form; the family's mass is era-split
  (pre-2001 15 unique ACTIVE vs post-2001 5, with 5 INACTIVE fired
  post-2001 — the post-2001 side is the thin one).
- **contracts** — no new form; the largest gold mass of any family
  in both eras, all of it recurring series forms.
- **futures** — no new form; thinnest live family (1 unique
  post-2001 ACTIVE on the priced bases).
- **ndf** — the phrase form priced in pass 1 and yielded nothing:
  7 docs post-2001, 0 panel tp, 0 gold of any state on either
  basis.
- Round 1a reads (lane 05's three) surfaced no fx form at all —
  three all-INACTIVE fx cells, consistent with the register seat's
  saturation reading for the class.

## Generator forms with zero gold that lane 05's passes can name

1. **`fx.ndf` / `ph_ndf`** — priced, fired on held bodies, zero
   gold on both bases (above). Unrepresented.
2. **`fx.tail_participating_forward` / `fx.tail_participating_forwards`**
   — zero specimens on lane 05's priced bases; the family's only
   gold is read-side (Lakeland 798081, the register seat's record).
   Thin-but-live, by exactly one read specimen.
3. **`fx.fcf_contracts`** — generator leaf with no phrase-side price
   in lane 05's passes and no gold specimen named from them;
   stands as a variant of the fce family until a specimen or a
   price separates it.
4. Era-split zeros (gold pre-2001, zero post-2001 on the priced
   bases): `ph_fx_option` (A 0 / B 4 ACTIVE), `ph_fx_futures`
   (A 0 / B 2) — the post-2001 fx option/futures phrase space is
   unrepresented on these bases while its pre-2001 side carries
   gold.

Context leaves (`fx.currency`, `fx.foreign_currency`,
`fx.foreign_exchange`, `fx.exchange_rate_risk`, `fx.fc_risk`) are
not instrument forms and carry no gold claim in this grain; their
mass is priced in pass 1 as context. Currency specifics
(`fx.cur_*`) are the currency grain, accounted in draw 1's record,
not this one.
