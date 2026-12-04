# Strict-zero account — decided keys with zero EFTS hits across the programme's term universe

Filed by the register seat on lane 02 successor 3's settled-basis
join return (operative run derivative-hitjoin4-20261203T234627Z
on local-main, complete exit 0, stamped collected). Evidence of
record: hitjoin-account.json (197,657 B, sha256 prefix a2835be2)
and per-key-totals.csv (543,956 B, sha256 prefix 053bcaad)
banked at the venue results tree (pipeline/venue/results/
derivative-hitjoin4-20261203T234627Z/), verified against the
delivery at this seat before filing. This account supersedes
the settled account filed on run
derivative-hitjoin3-20261203T204250Z (commit 5dccf7f9) entire,
and with it the earlier superseded runs' figures (1,432 of
5,950; 1,919 of 6,152; 1,553 of 6,152) — none of those figures
stands.

## Basis (the settled form)

Term set: the union of distinct EFTS query strings across the
leaf registers committed under pricing/ at HEAD d0d7ebc9
(catch-up 1161) — 3,410 distinct query strings (the set grew by
678 against the prior filing as newly committed registers
entered). Register version: lifecycle HEAD
d0d7ebc95f39628fd33949d57bf94ce1d7f561f3, knowns.csv extracted
at that commit. The v27 supplement and held_out leaves are in
the set; the four ev_fence_* entries are not — their register
entries carry descriptive text, not query strings, and their
fired forms were constructed uncommitted (named in the tail).
Coverage: a term counts only where a banked hit store covers
it — 516 covered terms; 2,894 uncovered terms form the open
tail named below. Counting: existence, once — leaf ids
resolved to query strings (8,076 ids mapped: HEAD registers
first, then every fired leaves.json banked at the runner seat;
47 id→query conflicts across generations, HEAD bindings
preferred), membership on the query string never the id; a
decided key is non-zero iff any covered term hits any of its
accessions in any banked store; generations never summed.
Stores scanned: 33 (the prior 30 plus beacon-b-rd1,
beacon-a-supp and entryverb-b-rd2); hit records scanned
7,342,742; unmapped records 0.

Reconciliation (named on the delivery's face): the run's
heads-rule computation reads 6,164 decided keys at d0d7ebc9
against the catch-up 1161 account's 6,189. This seat's own
heads recount at d0d7ebc9 also reads 6,164 — the run's figure
and this seat's recount agree; the 6,189 was the catch-up
series' increment tally at that commit, which wanders against
the heads count by small per-batch differences in both
directions (the class named at catch-up 1170, where the
decided line was restated on the heads basis). The heads
govern; every figure below is computed on the 6,164.

## The four deliverables

1. **Strict-zero decided keys: 1,563 of 6,164 — an UPPER
   BOUND.** Only 516 of the 3,410 settled terms carry banked
   coverage; every tail term that lands can only move keys out
   of the strict-zero set. The key list stands in the evidence
   JSON (strict_zero_keys).
2. **State distribution:** INACTIVE ×5 = 678. The remaining
   **885 exceptions are named individually** in the evidence
   JSON with the full state-pattern census (largest: ir-only
   ACTIVE_YE 190, cp-only ACTIVE_YE 111, ir/fx ACTIVE_YE 95,
   fx-only ACTIVE_YE 90, ir/fx/cp ACTIVE_YE 84, fx/cp
   ACTIVE_YE 45, ir/cp ACTIVE_YE 42, plus EXITED-bearing
   tails) — named without a verdict, as the register's own
   tension to resolve.
3. **Whole-primary-read restriction: 47 strict-zero keys under
   the literal rule and 47 under the intent rule** — the two
   rules converge at this HEAD, as at the prior filing.
4. **Contrast: decided INACTIVE-×5 keys WITH covered hits =
   2,251** (against the 678 strict-zero INACTIVE-×5 keys).

## Open tail — the re-run is owed by name

The headline remains an upper bound while any of these stands
open, each as named in the evidence account: the v27-a and
v27-b re-drives (rd2) and the entryverb-a re-drive (rd2) in
flight, with the v27-b re-fire named alongside; the gen
spine's hit set (gen.deriv_instruments,
owed via lane 02's by-reference census); the twins2b hits.jsonl
shortfall; the r3 leaves under the collector (the
commodity-names register's leaves dominate the uncovered set);
the ev_fence_* terms (fired from constructed uncommitted
forms — uncovered by the settlement's own term-set rule); and
the newly committed registers' unfired leaves. Cleared
since: the beacon family's shard-B seven counts-only leaves
— lane 02's verify verdict (the banked counts carry exactly
the seven leaves, 525 cells, zero error cells, grand total
267,081; the beacon7b2 resume banked the one errored cell)
and lane 14's re-issuance (6f436840) stand as the evidence;
the seven are in the battery on that pair. On the tail's
terminals the join re-runs and this account re-issues.
