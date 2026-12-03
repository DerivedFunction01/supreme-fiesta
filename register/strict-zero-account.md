# Strict-zero account — decided keys with zero EFTS hits across the programme's term universe

Filed by the register seat on lane 02 successor 3's join return
(operative run derivative-hitjoin-20261203T192920Z on local-main,
collected and stamped; the v1 run T191750Z stands superseded by
it). Evidence of record: hitjoin-account.json and
per-key-totals.csv banked at the venue results tree
(pipeline/venue/results/derivative-hitjoin-20261203T192920Z/).

## Basis

Term set: the counts battery — every banked hits store at the
venue-runner seat (venue results + derivative store/efts),
deduplicated by run id: 28 distinct stores, 6,579,722 hit records
scanned, 266 distinct leaves. Union rule: a decided key is
non-zero iff any covered leaf hits any of its head accessions;
counted per key as distinct (leaf, hit id) pairs, existence once,
generations never summed. Register side: knowns.csv at HEAD
(git d7271bbb extract) — the join's heads computation reads 5,950
decided keys. Reconciliation: the catch-up line at the join's
snapshot read 5,947 — a Δ3 snapshot-timing difference; entries
continued after the snapshot (the register stands at 6,156
decided at catch-up 1150), so every figure below is stated on
the 5,950-key basis and the account re-issues on the open
tail's terminals.

## The four deliverables

1. **Strict-zero decided keys: 1,432 of 5,950.** The key list
   stands in hitjoin-account.json (strict_zero_keys).
2. **State distribution:** INACTIVE ×5 = 592. The remaining 840
   are exceptions to the expectation, every one named
   individually in hitjoin-account.json
   (2_exceptions_not_inactive_x5), with the full state-pattern
   census in the account's deliverables: the largest exception
   patterns are ACTIVE_YE in exactly one class (ir-only 179,
   cp-only 109, fx-only 84), then ir/fx ACTIVE pairs (87),
   ir/fx/cp ACTIVE triples (84), fx/cp pairs (44), ir/cp pairs
   (42), all-five ACTIVE (11), and a long tail of EXITED-bearing
   patterns. Zero hits under the battery sits badly with an
   ACTIVE_YE head — the 840 are named without a verdict; they
   are the register's own tension to resolve.
3. **Whole-primary-read restriction, under both rules:**
   literal rule (every head's evidence_document == "primary"
   and coverage == "whole" exactly) reads 6 — an artifact of
   the register's own vocabulary, since most heads record the
   primary by its form/filename ("10-K" ×28,795 head rows)
   rather than the word "primary", and coverage carries
   long-form "whole: …" strings; intent rule (coverage starts
   "whole", not scoped, evidence not an EX-13 surface) reads
   1,383. The full evidence_document and coverage censuses
   stand in the account. The strict-zero set barely moves
   between the rules, which is itself the finding: most
   strict-zero keys were decided on whole reads. The intent
   rule is the operative reading; the literal form is recorded
   as a vocabulary artifact.
4. **Contrast:** decided INACTIVE-×5 keys WITH hits = 2,185
   (against 592 strict-zero INACTIVE-×5) — the mention-only
   population.

## Open tail

Three stores stand excluded, named on the join's face:
beacon-a (walking at the join's fire), menu
(timeout-truncated), and the cpmatrix original (killed
mid-walk); the five FAILED counts shards (entryverb-a,
entryverb-b, v27-a, v27-b, beacon-b) likewise stand outside
the covered set pending their re-drives' terminal
collections. Completion of any excluded store can only shrink
the strict-zero set, so **1,432 is an upper bound** on strict
zeros over the full term universe. The account re-issues on
the tail's terminals with the re-run owed by name.
