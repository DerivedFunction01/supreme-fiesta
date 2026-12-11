# Direction-pairing pass 2 — tier-gated strips (external candidate item 1)

Findings first. The gate is the survival matrix's cure, and it
prices exactly as the matrix predicts: wherever the pool reaching
the strips stage carries bound-obligation evidence (P1 — notional
+ fair-value artifact leaves, or an AOCI-derivative leaf), the
gated strips stage preserves it entire; wherever the pool is
mention-only, strips act as before. In order (b) — whose first
stage is P1 itself — every unit reaching the strips stage is
P1-firing by construction, so the ungated stage's total
destruction (the cascade pool taken to zero on all seven bases)
becomes total preservation under the gate, at unchanged precision.
In order (a) the protection is basis-shaped: full on A-fx, partial
on A-cp / B-fx / B-cr / B-eq, none on B-ir, whose cascade survivors
carry no P1 evidence, and moot on B-cp, whose cascade is already
empty.

Instrument: `mining/direction_pairing_gated.py` — pass 1's two
orders, each run ungated and gated on identical inputs within the
run (corrected pre-2001 store, current register export; pass 1 ran
on the earlier store/register, and the pre-2001 pass-2 account
established that delta moves no carrier materially — the gated vs
ungated comparison is internal to this run). Run of record
`derivative-mining-dirpair-gated-20261130T022221Z` on local-main
(MSI), exit 0, wall 175 s. Data:
`mining/direction-pairing-gated.json`.

## Stage accounts at the strips stage (pool → after strips)

Order (b), precision-first — ungated → gated:

| basis | cascade_plus pool | ungated strips | gated strips |
|---|---|---|---|
| A-fx | 13 (13 keepers, P 1.0) | 0 | 13 (P 1.0) |
| A-cp | 9 (7, .778) | 0 | 9 (.778) |
| B-ir | 0 | 0 | 0 |
| B-fx | 5 (3, .600) | 0 | 5 (.600) |
| B-cp | 0 | 0 | 0 |
| B-cr | 15 (13, .867) | 0 | 15 (.867) |
| B-eq | 13 (11, .846) | 0 | 13 (.846) |

Order (a), recall-first — ungated → gated:

| basis | cascade pool | ungated strips | gated strips |
|---|---|---|---|
| A-fx | 15 (14, .933) | 1 | 14 (P 1.0) |
| A-cp | 17 (14, .824) | 0 | 9 (7, .778) |
| B-ir | 18 (18, 1.0) | 0 | 0 |
| B-fx | 12 (8, .667) | 0 | 5 (3, .600) |
| B-cp | 0 | 0 | 0 |
| B-cr | 23 (21, .913) | 0 | 13 (11, .846) |
| B-eq | 27 (25, .926) | 1 | 12 (11, .917) |

## Reading

Pass 1's finding 1 — the strips stage destroys every priced pool
in both orders — is confirmed in this run's ungated arms (order
(b): zero on five bases with a pool; order (a): zero or one on six
bases with a pool) and cured by the gate exactly on the
P1-carrying population. The order-(a) residue is the honest
boundary of the cure: on A-cp the gate preserves 9 of 17 (the
P1-firing core; the 8 stripped units include 7 keepers whose
cascade evidence is not artifact-form), and on B-ir it preserves
none of 18 — B-ir's cascade survivors are combination units
without notional/fair-value/AOCI artifact leaves, so under the
survival matrix they are mention-tier for strips purposes, and
whether combination evidence should also immunize is a question
this pass prices the boundary of but does not decide. That
question, and adoption of the gated form into the strips leg, are
the register's acts; the prices are here.
