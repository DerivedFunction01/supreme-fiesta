# v3.0 delta dissection — lane 11 supplement, part 2 (2026-12-04)

The 16 chained-NEAR `_v30` leaves that part 1 left **unevaluated**,
priced by the old2 plausibility control after a chained-NEAR
extension to its evaluator. Instrument: `pricing/old2_control.py`
(extended in place; grammar and semantics below). Driver:
`pricing/old2-control-docs/run_v30_part2.py`. Raw output:
`pricing/old2-control-docs/v30-supplement-part2.json`. Documents:
the existing full-run set (390 docs, no regeneration), same arms
and three-way split as part 1.

**Standing discipline, named wherever it applies:** K-hop NEAR
chains stand admitted as **LINK REALIZATION only** in the
register's delta-test verdicts. The extension evaluates each chain
as written; every conviction or clearance below rests on a chain
and carries that standing on its face, so lane 14 prices the 16
with the LINK REALIZATION standing attached — a chain clearance is
a clearance of the chain as a link realization, not of the operand
set as a free conjunction.

## Findings

1. **None of the 16 fires on no-position prose: 0/16 on arm A**
   (0/60 pure, 0/60 policy; 0 prose-only and 0 with-instrument-leg
   firings). All 16 are therefore **cleared in the control's
   terms** — none is an existence leaf by the control's test and
   none joins the demotion list. Every one of these clearances
   rests on a NEAR chain evaluated as written and carries the
   **LINK REALIZATION** standing named above.
2. **The extension is verified before any leaf prices on it:**
   19 hand-computed chain specimens, checked three ways (hand
   expectation / extended evaluator / independent brute-force
   matcher), agree **19/19** on both the fired bit and the
   instrument-leg bit.
3. **The extension changes nothing else:** re-running the 609
   standing register leaves over the 390 full-run documents with
   the extended evaluator reproduces the recorded fired /
   prose-only / with-instrument-leg sets **exactly — 0 mismatch
   records** (the diff base is the full run; the smoke run's text
   files were superseded on disk by the full run's same-named
   files — part 1's defect N2 — so the smoke set cannot serve as
   a diff base).
4. Two leaves fire exactly once each, on arm B only, both with
   instrument leg: `v30_fx_curr_opts_v30` (doc b-ordinary-46) and
   `v30_ir_fwd_ir_swp_v30` (doc b-ordinary-75), 1/120 each. Arm B
   carries generator-stated positions and implausible instruments;
   it is not the no-position control, so these firings are context,
   not convictions. All 16 are silent on arms M, C and P entire.
   Both arm-B firings rest on chains as written and carry the
   LINK REALIZATION standing.

## Chain semantics, as implemented

A chain P1 NEAR(n1) P2 NEAR(n2) P3 … (3+ operands) fires iff there
exist occurrences of the operands **in the written order,
non-overlapping**, such that each successive pair's
intervening-token gap is within that hop's own NEAR bound:
gap_j = start(P_{j+1}) − end(P_j) ≤ n_j. Adjacent-pair chaining,
in-order — unlike the binary NEAR (unordered), a chain does not
fire on out-of-order occurrences; with two operands the single hop
reduces to the in-order case of the binary gap formula. The
evaluator computes this by propagating, hop by hop, the set of
occurrence starts that can end a valid in-order prefix chain.
A chain's instrument leg: the chain fired and any operand phrase
contains an `INSTRUMENT_TERMS` token (the binary NEAR rule
extended over all operands). Chain operands must be phrases; a
chain over a composite (parenthesized) operand does not port and
raises at parse time — none of the 16 is of that form. A query
with a single NEAR parses to exactly the pre-extension NEAR node,
which is why finding 3 holds by construction as well as by diff.

## Verification (smoke form, before the leaf run)

19 specimens with hand-computed expectations, spanning: positive
at the exact bound on both hops; positive inside bounds; negative
just past the bound on hop 1 and on hop 2 separately; negative on
operand order (all operands present, wrong order — the case that
discriminates the in-order chain from unordered pairwise NEAR);
negative on a missing middle operand; a second-occurrence rescue
(the first operand pair cannot complete, a later occurrence pair
can — the case a greedy earliest-occurrence matcher would miss);
a 4-operand chain, positive and negative on its last hop;
multiword-phrase operands, positive and negative; a threefold
self-chain (`swap NEAR swap NEAR swap`), positive and negative;
a chain under AND with parens, positive and with the conjunct
absent; a chain under OR whose binary-NEAR branch fires; a
prose-only chain (no instrument term in any operand — fires with
the instrument-leg bit False); a NEAR(0) hop; and one real part-2
leaf query (`cap NEAR(3) agreements NEAR(4) swap`) on hand text.
The independent check is a separate implementation in the driver
(separate lexer and precedence-climbing parser; chain evaluation
by brute force over all occurrence tuples — no shared code path
with `old2_control.evaluate`). **Agreement: hand = extended =
independent on 19/19 specimens.** No disagreement arose; had one
arisen, the leaf run would not have proceeded.

## The 16 leaves

Arm A rates are the control read (pure / policy, of 60 docs each);
split is (prose-only / with-instrument-leg) firings. B of 120,
M of 60, C of 40, P of 50, fired counts for context. Every row is
a NEAR chain evaluated as written — **LINK REALIZATION form** —
and every clearance in the right-hand column carries that standing.

| leaf | class | chain | A pure | A policy | B | M | C | P | verdict |
|---|---|---|---|---|---|---|---|---|---|
| `v30_eq_conv_bif_der_v30` | eq | 4-op / 3-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_eq_warr_apic_v30` | shared | 4-op / 3-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_eq_warr_bs_mod_v30` | shared | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_eq_warr_der_fv_v30` | shared | 4-op / 3-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_eq_warr_lvl3_fv_v30` | shared | 4-op / 3-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_ex_no_deriv_out_v30` | shared | 4-op / 3-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_ex_no_warr_out_v30` | shared | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_fx_curr_opts_v30` | fx | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 1 (0/1) | 0 | 0 | 0 | cleared on arm A — LINK REALIZATION; arm-B firing noted |
| `v30_ir_cap_col_swp_v30` | ir | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_ir_cap_swp_v30` | ir | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_ir_fix_by_swp_v30` | ir | 4-op / 3-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30_ir_fwd_ir_swp_v30` | ir | 4-op / 3-hop | 0 (0/0) | 0 (0/0) | 1 (0/1) | 0 | 0 | 0 | cleared on arm A — LINK REALIZATION; arm-B firing noted |
| `v30p2_eq_swp_defcomp_v30` | shared | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30p2_eq_trs_v30` | shared | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30p2_ex_no_fwd_out_v30` | shared | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |
| `v30p2_ex_no_swp_out_v30` | shared | 3-op / 2-hop | 0 (0/0) | 0 (0/0) | 0 | 0 | 0 | 0 | cleared — LINK REALIZATION |

Queries of record (from part 1): e.g. `v30_ir_cap_swp_v30` =
`cap NEAR(3) agreements NEAR(4) swap`; `v30_eq_warr_lvl3_fv_v30` =
`warrants NEAR(6) level NEAR(2) 3 NEAR(4) fair`;
`v30_ex_no_deriv_out_v30` =
`no NEAR(4) derivative NEAR(2) contracts NEAR(3) outstanding`.
The full query set is carried in the raw output.

## Conviction statement

**0 of the 16 fire on no-position prose in the control's terms;
0 are convicted; 16 of 16 are cleared on arm A** — with the
standing attached to every clearance: each leaf is a K-hop NEAR
chain, admitted as **LINK REALIZATION only** in the register's
delta-test verdicts, evaluated here exactly as written. The
clearance therefore reads: as a link realization, the chain does
not realize on plausible prose that carries no position — its
conjunction carries a condition generated prose does not satisfy,
which is the discriminator shape the control exists to detect.
It does not read as a clearance of the leaves' operand sets under
any weaker (pairwise or unordered) composition; no such
composition was evaluated, and part 1's no-approximation rule is
preserved — the chains were priced as chains or not at all.
Combined with part 1 (11 ported leaves, all silent on arm A),
the supplement's full account of the 27 `_v30` leaves is now:
**27 evaluated, 0 convicted, 0 left unevaluated.**
