# A7 finalized classifier build — pricing account (lane 03, 2026-12-05)

Assembly: lane 13's gold key-cell frame, catch-up 1564
(48,394 events / 8,190 registered / 8,003 decided
keys; carried to origin/master at d07ce9a83), read
from the local tree at e8354d27f ahead of the
catch-up's landing — the same 48,394-event population;
this seat's count of the frame read 8,028 decided keys
/ 44,434 ACTIVE/INACTIVE cells, the 25-key difference
being counting convention against lane 13's citable
8,003 (the frame of record is lane 13's) × the rated leaf battery's banked hit stores
(chain-a/b, beacon-b, entryverb-b, entryverb-a rd3,
gtrev2a1/2, gtrev2b pair assembly) slimmed to unique
(adsh, leaf) pairs — 224 leaves (slim run
derivative-a7-slim-20261205T083305Z; 161,069,212 B,
sha256 5b464fc1…). Instrument: mining/a7_build.py over
model_era_weighting + sklearn HistGBDT; sha1-parity
split halves both directions, every cell one held-out
prediction per arm. Bar: AUC ACTIVE_YE vs INACTIVE
held-out; era-cells price at the §4 floor (30 per side
held-out), else specimen; McNemar paired per class.
EXITED_YE excluded (the H2 basis). Shards: ir/fx/cp
local-main, cr/eq local-main re-drives (the azure pair
stood polling ~45 min past launch, evidence frozen at
launch — unverdicted under the frozen-projection rule;
they stand as duplicates if they settle).

## Per-class AUC (champion / per-class GBDT / pooled GBDT)

- ir (7,596 cells, 1,877 pos): .8599 / .8595 / **.8675**
- fx (7,647, 1,579): .8064 / .8169 / **.8261**
- cp (7,719, 955): .8142 / .8174 / **.8237**
- cr (7,760, 353): .8922 / .8868 / **.9024**
- eq (7,615, 947): .6777 / .6851 / **.6950**

## McNemar vs the champion (p; discordant pairs)

- per-class GBDT: ir .578 (136/126) · fx .763 (194/201)
  · cp **.0001** (99/161) · cr .113 (37/53) · eq .279
  (129/148)
- pooled GBDT: ir .216 (108/128) · fx .155 (154/181)
  · cp **.022** (87/121) · cr **.014** (29/52) · eq
  **.028** (102/137)

## Verdicts

- **The v3.0 §2.1 claim does not reproduce on the live
  basis.** Per-class GBDT beats the A6 champion
  significantly in one class of five (cp), ties in ir/fx/
  eq, and trails in cr — and against the pooled GBDT arm
  it loses on AUC in all five classes. The claim's
  margin was a stale-basis artifact (Clean Gold-Only
  N=4,378), as priced.
- **The winning architecture is pooled GBDT** — one
  HistGBDT over all classes' cells with class-indicator
  + era features over the leaf battery: top AUC in 5 of
  5 classes, McNemar-significant over the champion in
  cp, cr, and eq, directionally ahead in ir and fx.
  A6's pooling settlement survives; the learner changes
  from logistic to trees. The finalized classifier
  configuration is therefore: pooled GBDT (max_iter 300,
  lr .06, max_leaf_nodes 63, min_samples_leaf 40) over
  the 224-leaf battery + era one-hots + class one-hots,
  trained on the full decided basis; per-class thresholds
  set on the same held-out predictions.
- **Era-cell limits, named:** every ir/fx/cp/eq era-cell
  prices. cr pre2001 (19 positives) and cr fas161 (23)
  are specimen-only under the floor — the same cr ACTIVE
  thinness the supplement draw priced as population-
  bound at the register (pre2001/cr population 12 against
  a gap of 25); no capture closes those cells, they wait
  on register growth. pre2001 cells price but weakly in
  ir/fx/cp/eq (.48–.57 AUC across arms) — the pre-2001
  leaf battery barely separates on any architecture; the
  supplement's second pass re-prices the lifted cells
  when the supplemented store re-plants.
- The (a)/(b) bake-off legs stand as priced on their
  two body-basis cells (fx/cp pre2001) and do not join
  this basis; the (d) v3.0-component entrants (H2 head,
  IR HMM, era weights) join on their harvest's landing,
  against this account's winner as the bar.

## Owner target (wired in 2026-12-05, after the pricing)

Held-out AUC ≥ 0.90 in EVERY risk class, per class, on
the parity protocol — a macro average does not
discharge it. Against the best arm per class
(pooled_gbdt in all five):

- ir .8675 — SHORTFALL .0325
- fx .8261 — SHORTFALL .0739
- cp .8237 — SHORTFALL .0763
- cr .9024 — MEETS THE LINE
- eq .6950 — SHORTFALL .2050

Four of five classes fall short on the atomic-leaf
basis. The owner's basis for the target, stated with
it: the original long statements were broken down with
NEAR clauses and anchor terms, so single rules can
stack 15+ features — the derivation is the stack (§7),
and a feature construction capped at atomic leaves
(arity 1) cannot express what the rules carry.

CORRECTION (coordinator's a7c v2, T101332Z, priced
after this account): the compound-feature iteration
in its PAIR form — conjunctions of this battery's own
224 rated leaves — is FALSIFIED as the cure: ~2,200–
2,600 train-selected pair conjunctions per fold move
no class toward the line (cr .9053, McNemar p=.71,
noise; fx .8223, p=.62; eq .6945, p=1.0; ir .8619 and
cp .8153 significantly WORSE on decisions, p=.001 /
p<.0001). The cure re-scopes precisely: the register's
§7 stacks are compound LEAVES in the wider 609-leaf
vocabulary, most of which the 224-leaf rated battery
does not carry — the live cure path is a BATTERY
WIDENING (every harvested leaf incl. the adopted stack
forms, served from the hit cache's step-2 load at
lane 02), with the A7 arms re-priced on the widened
basis as a named v3 pass. Until that load lands, the
shortfalls above stand as battery-content gaps
(pre2001 prose, eq content across eras), not as gaps
any feature construction over the current 224 closes.

## Landing

The module landing (families/ + stores/ form, model
artifacts, gate-green) routes through the finalized
seat with the configuration above as its spec; this
account + mining/a7-{ir,fx,cp,cr,eq}.json are its
pricing record.
