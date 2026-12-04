# Battery phrase split — cure pricing (lane 03)

Priced item from the finalized seat's record (2026-12-04);
spec as amended: the cure is the **case-insensitive
split** (split before normalization — the form EFTS, which
is case-insensitive, would honour); battery_phrases'
lowercasing stands as the counting/clustering
materialization, behaviour-exact, and is never an LLM
input (register/MODELS.md input contract: raw text, no
case folding — the correction of 2026-12-04 is carried
here: case-insensitivity is an EFTS-query property only).

## The defect

`mining/kmeans_extract.py::load_battery_phrases` lowercases
each query, then splits on `\s+OR\s+|\s+NEAR\(\d+\)\s+` —
uppercase patterns against lowercased text. The split has
never fired. Measured on the real battery
(`harvest/build_leaves.py` L, **184 leaves**): **16 queries
carry OR, 35 carry NEAR(** — exactly the commission's
counts — and the status-quo materialization is **184
phrases, one whole query per leaf**.

## The cured materialization

Split on the raw query with the same patterns under
case-insensitive matching, normalize each part as the
whole queries are normalized: **229 phrases (+45, −0)**.
The 45 new phrases: 41 single tokens (swap, swaps,
forward, forwards, option, options, cap, caps, collar,
futures, hedge, hedges, derivative, derivatives,
currency, currencies, commodity, commodities, credit,
equity, floor, floors, future, contract, counterparty,
counterparties, warrant, swaption, swaptions, bitcoin(s),
cryptocurrency/-ies, stablecoin(s), participation, nil,
none, 0) and **4 multi-word phrases: protection bought,
protection sold, reference entity, reference obligation**.
One junk fragment: "0", the left operand of the
zero-value leaves (`0 NEAR(10) "fair value"`, `0 NEAR(10)
notional`) — named so the landing drops it deliberately;
it is inert under every consumer (below).

## Which consumers move, and by how much

The phrase set has exactly one consumption form across
the mining line: a **candidate-exclusion set**. Cluster
top-terms with ≥ 2 tokens that appear in the battery are
excluded from candidate lists (already-known phrases are
not discoveries). Single-token additions therefore move
nothing — every consumer's filter passes single tokens
before the battery is consulted.

- **kmeans_extract.run_basis** (candidate generation over
  clustered bases): moves by the 4 multi-word phrases.
- **bakeoff_pass2.leg_ranking** (same filter, line 332):
  moves by the same 4. **sic_priors** consumes leg_ranking
  and inherits the movement unchanged.
- **extraction_pipeline** (run_basis + leg_ranking routes):
  same 4, no other route.
- **forma_benchmark, coverage_census, split_grouped,
  opt_proof_harness, inflection_price**: import the
  loader; every use routes through the two filters above.
- **What does NOT move**: leaf firing sets
  (bakeoff_pass2.leaf_firing_sets parses each query's
  boolean structure via mine_pre2001.leaf_operands — it
  never reads the phrase set), class battery counts,
  every rating, model, and register price earned to date.
  The cure touches candidate generation only.

## The defect has already shipped

"reference entity" stands in landed candidate lists as a
discovery — mining/full-1000.json (3 occurrences),
mining/glue-1000.json (2), mining/old_candidates.json (1)
— a battery surface form the unsplit set failed to
exclude, carried through candidate processing as if new.
The other three phrases do not appear in the landed
lists that were searched; the class, not just the
instance, is the finding.

## Verdict

**Adopt the cure as its own landing.** The price is: one
function's split (case-insensitive, split before
normalization, "0" fragment dropped by name), the phrase
set 184 → 228, candidate lists re-generated on the next
pass of each consumer (no stored artifact needs a
corrective re-run — candidate lists are pass outputs, and
the one shipped instance is named above for lane 13's
checklist line). Standing on the unsplit sets prices as:
a candidate pool known to admit battery surface forms as
discoveries, indefinitely, to save a one-function change.
The cure is priced, bounded, and fires no downstream
recounts; the status quo is the expensive option.
