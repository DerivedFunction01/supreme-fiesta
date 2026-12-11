# Entryverb scoring — shard A completion fragment (lane 14, 2026-12-04)

Register scored: `pricing/family-entryverb-queue.json` (lane 11
phrase-decomposition family 1, entry-verb construction; 16
variants). This fragment prices the **shard A partition** — the
8 leaves the shard-B fragment (`db7aa459`) left as its main
gap — and with it the family's two operative chains and the
fence combination. Data companion:
`pricing/entryverb-scoring-completion-20261204.json`.

**Delivery as it stands:** shard A stands entire as the union
of two banks. `entryverb-a-rd2`
(`derivative-efts-counts-entryverb-a-rd2-20261203T195404Z`,
FAILED exit 1) banked a partial set; `entryverb-a-rd3`
(`derivative-efts-counts-entryverb-a-rd3-20261204T010845Z`,
ok rc 0) is a **resume over rd2's bank**, not a second walk:
its harvested cells (302) are a superset of rd2's (231;
rd2-only cells 0), its counts file is byte-identical to rd2's
(sha256 933f341a… in both run dirs), and its hit pairs cover
all but 391 of rd2's 486,620 pairs — the union is priced, so
those 391 stand included. Two faces ride rd3 and are named,
not amended: its run record still lists `hits.jsonl` in
missing_outputs, and its banked progress carries
`tranche_complete: false` while the hits file agrees
line-exact with its face (933,259 lines = hits_stored
933,259) — the pricing stands on the hits. One divergence in
rd2: its banked hits file carries 659,474 lines against its
progress face's hits_stored 655,774 (3,700 rows; named here,
the union pricing is insensitive to which face is read).

**The shard's anatomy is the finding.** Only 3 of the 8
leaves carry any hit rows. Four leaves — both exact forms,
the primary anchor `ev_anchor_past`, and `ev_pair_swap` —
carry a leaf-level `query_error` (HTTP 500) in the counts
phase, and the hits phase skipped each of them wholesale:
no hit set for any of them exists in either bank. Their
recorded counts totals stand under an errored phase and are
not prices (for `ev_anchor_past`, 39 of its 64 standing cells
are gte-capped at 10,000, so its 390,000 counts total is cap
arithmetic, not a measurement). This is the same error-gap
class the shard-B fragment named for `ev_slot_fx` /
`ev_slot_cp_futures`, now on the family's precision leg and
its primary anchor.

**Specimen frame:** register current heads, decided states
only (ACTIVE_YE / EXITED_YE / INACTIVE), accession filing-year
2001–2025 — the menu chain frame. **Join: accession-exact,
with dash normalization on both sides. Dedupe:** hit rows
deduped on (leaf, accession) before any intersection —
1,592,733 raw rows across both banks, 868,311 duplicates
removed, 724,422 distinct (leaf, accession) pairs. Frame per
class: ir 5,267 (usage 1,434; EXITED 137), fx 5,265 (1,210;
108), cp 5,267 (618; 42), eq 5,269 (834; 109), cr 5,264
(339; 19). Pooled specimens (decided in all five classes):
5,258, of which 2,620 bear usage in some class. Accessions
registered under two keys with divergent states (ir 1, fx 3)
cannot take an accession-exact join and are dropped from the
frame, as in the earlier fragments; 126 decided head rows per
class carry no accession and cannot join.

**Case rule (query scope only):** EFTS case variants of a
leaf are one leaf for retrieval and hit counting. The census
finds nothing to pool: the only leaf strings in either
shard-A bank or the shard-B bank are the canonical registered
ids, every casefold group a singleton. No text was
case-folded anywhere in this pricing — spans, model text and
reader text carry no case normalization; the rule's scope
here is leaf-id grouping for hit counting, and it was
vacuous.

## Verdicts

- **`ev_pair_interest` (entered NEAR(4) interest, pairwise,
  ir) — ADOPT as an ir stratum.** 109,426 hit rows, counts
  total exact, 104,534 distinct accessions. On frame in ir:
  966 (641 ACTIVE / 63 EXITED / 262 INACTIVE) — P(usage)
  **.729**, R(usage) **.491**; pooled specimens P(any usage)
  .853. The evidence basis's ir concentration reproduces on
  bodies. Cross-class prices (fx .342, cp .171, eq .180,
  cr .112) are programme co-occurrence and are not adopted.
- **`ev_anchor_present` ("enters into", anchor) — HOLD,
  priced as the family's present-tense chain head.** 198,438
  hit rows (counts exact), 177,008 distinct accessions;
  on-frame ~1,966 per class. Per-class P(usage) ir .409 /
  fx .338 / cp .198 / eq .198 / cr .121, R(usage)
  .466–.702; pooled P(any usage) .681 on 1,962 specimens.
  Anchor-grade precision by construction — it is not adopted
  as a standalone leaf; its operative use is composition,
  priced below.
- **`ev_anchor_infinitive_potential` ("enter into",
  anchor-potential-surface) — HOLD, priced as a
  potential-surface stratum.** 625,395 hit rows in rd3 (the
  counts face understates: 35 cells gte-capped), 442,880
  distinct accessions in the union; on-frame ~4,166 per
  class. Per-class P(INACTIVE) .710 (ir) to .933 (cr) with
  R(INACTIVE) .772–.790 — but pooled, .531 of its on-frame
  specimens bear usage in some class. The body price supports
  the family account's routing (potential/non-use surfaces,
  NOT the usage family) and refuses the stronger reading: it
  is not a pooled non-use detector.
- **`ev_slot_ir` (entered NEAR(6) swap / cap / collar /
  floor / swaption, slot, ir) — REJECT: zero body yield.**
  75/75 cells fired, counts total 0 in every cell, no query
  error, no hit rows in either bank. Recall against the
  frame's ir usage is 0/1,434. The shard-B fragment left this
  as the slot leg's open question — the one slot whose
  evidence mass was largest (ACT total 336, ir 209). The body
  answer is the same as cr and eq: zero. The slot leg's body
  realization fails in every cleanly-fired class.
- **`ev_exact_seed_ir`, `ev_exact_seedshape`,
  `ev_anchor_past`, `ev_pair_swap` — HOLD-BY-ERROR-GAP, not
  priced.** Each carries a leaf-level `query_error: HTTP
  500` in counts (34, 68, 64 and 58 cells standing
  respectively) and no hit set exists behind any of them.
  Their evidence-basis prices (seed_ir 20/90/11; seedshape
  3/73/8; anchor_past 420/473/79; pair_swap 113/277/22) stand
  unrestated as verdicts. They price on a clean re-fire of
  the four leaves.

## The fence combination (anchor ∧ ¬`ev_fence_force`)

Lane 03's rated-feature fragment (`19724d79`) carries
`ev_fence_force` as a **guard feature by construction**: its
per-leaf rating is nil (4 decided accessions, separation
≈ 0), and a fence's price exists only inside a combination.
The combination is priced here against the one usage anchor
whose hit set stands, `ev_anchor_present`; against
`ev_anchor_past` it cannot price — that anchor is
error-gapped, and the primary combination waits on its
re-fire.

The fence's entire on-frame population — 4 specimens — stands
inside the anchor's on-frame population (the cut set is
exactly those 4), and its composition is the shard-B body
evidence reproduced inside the combination: **3 usage-bearing
in some class, 1 all-INACTIVE**. The guard therefore moves
nothing: pooled P(any usage) .681 → .681, R(any usage)
.510 → .509; per class, precision movement is ≤ .001 in
every class (ir .409 → .410; fx, cp, eq, cr unmoved at three
decimals) and recall is unmoved except ir's cut of one ACTIVE
specimen (R .561 → .561). Read against lane 03: the
guard-by-construction reading stands — the fence is no signal
— but its in-combination price is **adverse-neutral**: applied
as a guard over the anchor population it buys no precision
and removes usage specimens at the same 3:1 rate the shard-B
fragment measured standalone. The fence programme's verdict
from `db7aa459` (REJECT as a NOT leg) is confirmed at anchor
scale, not softened by it.

## The slot-negative chain (anchor ∧ ¬`ev_fence_slot_negative`)

**Priced — and the price is the identity.** Shard A carries
the chain's missing operand: the anchor. The
`ev_fence_slot_negative` set itself is empty on bodies (75
cells, true zero, no error — `db7aa459`), so the subtraction
term is empty against any anchor and the chain's price is the
anchor's price entire, cut 0. Against `ev_anchor_present`:
pooled P(any usage) .681 / R .510 on 1,962 specimens, and the
per-class prices of the anchor alone, unchanged. The
slot-negative form's priced-by-absence HOLD discharges into
this chain price: the fenced construction is absent from
bodies, so the family's designated NOT form has nothing to
exclude — which is itself the priced fact.

## Gaps

**Error-gap (4 leaves, this shard):** `ev_exact_seed_ir`,
`ev_exact_seedshape`, `ev_anchor_past`, `ev_pair_swap` —
leaf-level HTTP 500 in counts, hits phase skipped each leaf
wholesale, named above. With shard B's `ev_slot_fx` and
`ev_slot_cp_futures`, the family's error-gap stands at **6 of
16 leaves**, and it holds the family's precision leg (both
exact forms) and its primary anchor. One clean re-fire of
the six leaves prices the family entire with no gap; nothing
else is owed.

## What this fragment settles

The family is priced entire except its error-gap. The slot
leg is dead on bodies in all three cleanly-fired classes
(ir, cr, eq — all zero). The pairwise leg carries the
family's one adoption (`ev_pair_interest` for ir). The
present-tense anchor prices as a broad chain head; the
infinitive form prices as a potential-surface stratum whose
pooled contamination (.531 any-usage) keeps it out of the
usage family, as lane 11's account routed it. The fence
combination — the price lane 03's guard construction owed —
is adverse-neutral at anchor scale, and the slot-negative
chain completes as the identity. Lane 11's adoption ruling
can now rule the family on body prices for 10 of 16 leaves,
with the 6 error-gapped leaves named as a fire defect, not a
pending walk.

## Family census (16 variants)

Priced on bodies: **10** (shard A: pair_interest, anchor_present,
anchor_infinitive_potential, slot_ir; shard B: fence_force,
fence_merger, fence_credit_facility, fence_slot_negative,
slot_cr, slot_eq). Hold-by-error-gap: **6** (exact_seed_ir,
exact_seedshape, anchor_past, pair_swap, slot_fx,
slot_cp_futures). Adopted: **1** (`ev_pair_interest`, ir
stratum). By leg — exact 0/2 priced (both error-gapped);
anchor 2/3 (primary anchor error-gapped); pairwise 1/2;
slot 3/5, all three zero; fence 4/4, including both chains.

## Checklist lines (lane 13 extraction form)

- EV-A-1 `ev_anchor_present` (anchor, shared): HOLD as chain
  head — pooled P(any usage) .681 / R .510 on 1,962 on-frame
  specimens; per-class P_usage ir .409 / fx .338 / cp .198 /
  eq .198 / cr .121, R_usage .466–.702
  (`entryverb-scoring-completion-20261204`).
- EV-A-2 `ev_anchor_infinitive_potential`
  (anchor-potential-surface, shared): HOLD as potential-surface
  stratum — per-class P_INACTIVE .710–.933, R_INACTIVE
  .772–.790; pooled specimens usage-bearing .531 — not a
  pooled non-use detector; family routing to potential
  surfaces stands.
- EV-A-3 `ev_pair_interest` (pairwise-class, ir): ADOPT as ir
  stratum — ir P_usage .729 / R_usage .491 (on-frame 966);
  cross-class prices are co-occurrence, not adopted.
- EV-A-4 `ev_slot_ir` (slot, ir): REJECT at zero body yield
  (75 cells, counts 0, no error; recall 0/1,434) — the slot
  leg prices zero on bodies in every cleanly-fired class
  (ir, cr, eq).
- EV-A-5 error-gap, shard A (4 leaves): `ev_exact_seed_ir`,
  `ev_exact_seedshape`, `ev_anchor_past`, `ev_pair_swap` —
  HOLD-BY-ERROR-GAP (leaf-level query_error HTTP 500; hits
  phase skipped each leaf wholesale; recorded counts totals
  are not prices). With shard B's `ev_slot_fx` and
  `ev_slot_cp_futures` the family error-gap stands at 6
  leaves; one clean re-fire closes the family.
- EV-A-6 combination anchor ∧ ¬`ev_fence_force`: priced
  against `ev_anchor_present` — cut set is the fence's entire
  on-frame population (4 specimens, 3 usage-bearing, the
  shard-B body evidence reproduced inside the combination);
  pooled P(any usage) .681 → .681, R .510 → .509; per-class
  precision movement ≤ .001. The guard buys no precision at
  anchor scale and cuts usage specimens 3:1 — lane 03's
  guard-by-construction reading stands, the in-combination
  price is adverse-neutral. The primary combination
  (`ev_anchor_past` ∧ ¬fence) is unpriced: `ev_anchor_past`
  is error-gapped.
- EV-A-7 chain anchor ∧ ¬`ev_fence_slot_negative`: PRICED —
  the slot-negative set is empty on bodies (true zero), so
  the chain is the identity on any anchor (cut 0); against
  `ev_anchor_present` its price is the anchor's price entire.
  `ev_fence_slot_negative`'s priced-by-absence HOLD from
  `db7aa459` discharges into this chain price.
