# Direction-pairing pass 1 — the order, priced (2026-11-29)

Prices order (a) recall-first (harvest → cascade → strips)
against order (b) precision-first (P1 obligatory artifacts →
P3 seed-and-expand → cascade-plus → strips in noise-matrix
order) on the seven priced bases, stages built on the
derivation half and priced on the pricing half under the
shared harness. Script `mining/direction_pairing.py`; run of
record `derivative-mining-dirpair-20261129T173108Z` on
local-main (MSI), exit 0, wall 354 s; data
`mining/direction-pairing.json`. P1's artifact leaves, resolved
in-script and printed for audit: notional —
`cp.near_comm_notional`, `fx.near_fx_notional`, `gen.notional`,
`ir.near_swap_notional`; fair value — `cp.near_comm_fv`,
`gen.fair_value`, `gen.zero_fv_none`, `ir.near_swap_fv`; AOCI —
`gen.near_reclass_aoci`. Adoption follows the prices and is
the register's act; this pass recommends nothing by itself.

## The stage tables (pricing half; pool → keepers, precision)

A-fx (target ACTIVE_YE; 35 units, 14 keepers):

| order | stages |
|---|---|
| (a) | harvest 25 → 14k (.56) · cascade 14 → 13k (.929) · strips 1 → 1k (1.0) |
| (b) | P1 15 → 12k (.80) · P3 15 → 12k (.80) · cascade-plus 12 → 12k (1.0) · strips 0 |

A-cp (target ACTIVE_YE; 36 units, 21 keepers):

| order | stages |
|---|---|
| (a) | harvest 27 → 20k (.741) · cascade 0 · strips 0 |
| (b) | P1 14 → 10k (.714) · P3 14 → 10k (.714) · cascade-plus 0 · strips 0 |

B-ir (target INACTIVE; 34 units, 20 keepers):

| order | stages |
|---|---|
| (a) | harvest 34 → 20k (.588) · cascade 20 → 17k (.85) · strips 0 |
| (b) | P1 14 → 3k (.214) · P3 14 → 3k (.214) · cascade-plus 0 · strips 0 |

B-fx (target INACTIVE; 35 units, 21 keepers):

| order | stages |
|---|---|
| (a) | harvest 22 → 8k (.364) · cascade 6 → 5k (.833) · strips 0 |
| (b) | P1 13 → 1k (.077) · P3 13 → 1k (.077) · cascade-plus 1 → 0k · strips 0 |

B-cp (target INACTIVE; 36 units, 14 keepers):

| order | stages |
|---|---|
| (a) | harvest 25 → 7k (.28) · cascade 0 · strips 0 |
| (b) | P1 16 → 4k (.25) · P3 16 → 4k (.25) · cascade-plus 0 · strips 0 |

B-cr (target INACTIVE; 35 units, 32 keepers):

| order | stages |
|---|---|
| (a) | harvest 17 → 14k (.824) · cascade 14 → 14k (1.0) · strips 0 |
| (b) | P1 15 → 12k (.80) · P3 15 → 12k (.80) · cascade-plus 12 → 12k (1.0) · strips 0 |

B-eq (target INACTIVE; 35 units, 29 keepers):

| order | stages |
|---|---|
| (a) | harvest 32 → 26k (.812) · cascade 29 → 26k (.897) · strips 1 → 1k (1.0) |
| (b) | P1 16 → 11k (.688) · P3 16 → 11k (.688) · cascade-plus 14 → 11k (.786) · strips 0 |

## Findings

**1. The strips stage, as specified, is a pool-destroyer in
both orders.** A unit is stripped if it fires *any* priced
context phrase, and the context families (equity compensation,
PSLRA boilerplate, incorporation by reference) live inside
genuine derivative filings too. Everywhere the cascade had
built a priced pool, strips empty it or nearly: A-fx (a)
13 keepers at .929 → 1 unit; B-cr (a) a perfect 14/14 → 0;
B-eq (a) 26 keepers → 1. Noise-matrix ordering in (b) does not
save it — ordering decides which strip fires first, and the
stage removes on first match regardless. The order comparison
is therefore priced at the cascade stage, the last stage
before strips, and the strips form itself is the pass's
priced defect: a strip that requires the context phrase to
fire *without* class evidence is a different instrument from
the one priced here.

**2. On the ACTIVE basis, precision-first wins the cascade
stage.** A-fx: (b)'s cascade-plus holds 12 of 14 keepers at
precision 1.0 with zero false mass; (a)'s cascade holds 13 at
.929 with one false unit. (b) trades one keeper for the last
false unit — at the survival cut, the better pool. P1 does
the early work: 35 → 15 units at .80 before any combination
is consulted, where (a)'s harvest needs 25 units to hold the
same keepers at .56.

**3. P3 seed-and-expand's marginal yield is zero on every
basis.** After P1, the expansion (characteristic-profile
match at ≥40% seed prevalence / ≥50% profile match, or
same-cik adjacent-year neighbour) admits no additional
pricing-half unit anywhere — pool and keepers are identical
before and after P3 on all seven bases. On these bases the
P1 gate already contains everything the profile would add;
the stage earns nothing and costs nothing measurable.

**4. The orders are asymmetric, as designed — and the
asymmetry is priced.** Order (b) is an ACTIVE-hunting order:
on INACTIVE-target bases its P1 gate collapses the pool
toward the wrong side (B-ir 3/20 keepers at .214; B-fx 1/21
at .077), because obligatory artifacts are evidence of
presence, not absence. Order (a) prices the INACTIVE bases
better (B-ir .85, B-fx .833, B-cr 1.0, B-eq .897 at cascade).
Neither order dominates; each prices its own direction.

**5. CP fails under both orders, for the third time.** A-cp's
cascade is empty in (a) and (b) alike, and B-cp's likewise —
the same null result as bake-off pass 2 and the smoke test's
combination-plus. CP's priced forms remain the pass-2
price-risk prose and its carriers (`cp.near_comm_fv` .855–.87
across passes); no combination in the current space carries
the class on the held pre-2001 population, in either order.
