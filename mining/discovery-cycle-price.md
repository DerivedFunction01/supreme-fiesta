# Standing discovery cycle — build price (lane 03)

Findings first. **Recommendation: build.** The generation machinery
already exists and is priced (the pipeline's ranking / PMI / KMeans /
combination / window-sweep legs); what is missing is one bounded
build: a cycle driver, an emission/survival accounting check, a
staging emitter at provenance (d), and two handoff packagers. Across
the whole programme to date, zero ML-derived leaves have entered the
counted battery — not because generation fails (the settled smoke
alone carries 69 distinct surviving ranking terms and 20 surviving
PMI pairs on the pre-2001 panel) but because no standing path
carries a survivor from a leg's output to a staged, counted,
adoption-ready candidate. Per-cycle running cost at current supply
is ~12–15 minutes of one local venue. The honest bound is body
supply, stated per era in §4: the cycle yields where held bodies
exist and yields nothing where they do not.

## §1 — The cycle, per component

(1) **Generation legs, per era × class, on a gold-growth trigger.**
Trigger: gold growth, not cadence. The legs are deterministic on a
fixed basis (fixed seed), so a cadence re-run over unchanged gold
re-emits the identical survivor stock and buys only re-pricing;
discovery yield is a function of the gold basis, so the cycle fires
when the basis moves: **≥150 new gold cells programme-wide, or ≥40
in any single era × class cell, since the last cycle** — sized from
observed tranche shapes (round 1a landed 83 cells; audit wave 2
landed 49 filings; a cycle per ~2 tranches). The trigger check is a
register count against the cycle's own watermark file — a
scheduler-shaped check, zero agent turns.

(2) **Survival pricing on held-out halves at the standing bar**
(held-out precision ≥ .80, ≥3 pricing-half firings), unchanged.
**Accounting check, the anti-quiet-pass:** every cycle emits a
per-(leg × basis) table — emitted, survived, staged — and a leg
emitting zero on a non-degenerate basis reads as a DEFECT in the
cycle report, never a pass (the pass-2 PMI zero-emission is the
named hazard; the pipeline form cured the mechanism, the check
makes a recurrence visible). A cycle whose accounting check fails
stages nothing and reports the defect.

(3) **Staging at provenance (d).** Survivors from the leaf-shaped
legs (ranking terms, PMI pairs, KMeans family terms) are staged as
candidate leaves carrying (term, class, era, leg, held-out price,
basis watermark). NEAR variants are generated mechanically: each
staged term × the class's instrument anchors × the battery's
counted NEAR widths {6, 10, 15, 20} — corrected by the coverage
census (pass 1): {20, 40, 80} are the window sweep's discovery
widths over body windows, not the counted battery's widths, and a
staged variant enters the counted battery at the counted widths.
A staged NEAR variant carries the hit-equivalence pair as its
headline, in the direction of the set it would join (owner
objective, 2026-11-29, both directions): a recall-side candidate
prices on recall kept against the standing hit set's recall on
gold (delta stated) and precision gained (strictly up, amount
stated); a precision-side candidate prices on FP admitted per
true gain (with the precision delta, bounded and stated) and
recall gained as the second number. Neither direction admits on
one number alone, the direction is named on every price, per
era × class; survival at the generic bar is necessary and the
equivalence numbers are the decision — a variant that gains
precision by spending recall stages as a named precision
variant, not an equivalent. Ranking among admitted candidates
is by J, the standing joint objective (weaker side ×3, surplus
above the bar halved, raw scores below .60 residue; F1 is not
used, as gate or rank) — staged at the cascade: J ranking takes
effect when the EFTS cascade portion begins, which the register
(lane 13) declares on gold depth per era × class; until that
declaration, staged candidates carry their equivalence pair
unranked, because a J rank computed on thin cells would state a
precision the gold cannot yet support.
Combination-leg survivors are rules, not
leaves: they stage only where a rule reduces to a single new term
against the counted battery; the rest are reported as rule
candidates in the cycle report, not forced into leaf shape.

(4) **Counts handoff to lane 02 — the form as received (lane 02,
2026-11-29).** A counts request is a committed pair: a leaves
file in the battery's leaves.json schema — a JSON list of
{id, class, kind, query, source, role}, the id namespaced to
this family, kind cascade/phrase/near, **query the EFTS query
string itself**, source the (d) provenance string naming the
deriving pass, role "evidence" — plus a short spec note (a .md
stating the construction rules, any relaxation from the leaves'
intent, and the counting order; the job counts in the file's
leaf order). Naming the committed pair to lane 02 is the whole
request. One hard constraint from the counts mechanism rides
the construction: **NEAR only over bare tokens** — a quoted
phrase as a NEAR operand returns empty by construction, so
staged NEAR variants are built over bare tokens with widths
stated in the query (NEAR(n)), quoted phrases ride as
standalone legs or under AND, and cascades parenthesize as
("phrase" AND (tok NEAR(n) tok)). Lane 02 stages the counts job
on local-main over the standing grid (10-K / 10-Q / EX-13 ×
2001–2025, recursive splitting on overflow), collects to
scratch/efts-counts/counts-<tag>.json and merges into the
master harvest/efts-counts.json under this family's ids and
source string. **Cost is batch-shaped, not per-leaf:** one
tranche per cycle's survivor set, ~30–60 minutes of local-main
wall per 40–50-leaf batch, scaling with the survivors'
populations (phrase/AND legs on rare terms at the ~0.6 min/leaf
end; broad bare-token NEAR legs at ~1.6 min/leaf), the
collect-and-merge movement at lane 02's seat. Expected staged
volume per cycle at current supply: first cycle ≈ 89
leaf-shaped survivors (69 ranking terms + 20 PMI pairs) plus
their mechanical NEAR variants (≈ ×3 widths on the subset
carrying class anchors — bare-token forms only, per the
constraint above); steady-state cycles ≈ the increment the
gold growth supports — small (register growth between passes 1
and 2 moved no headline price). A first cycle's NEAR-variant
set plausibly runs to two count batches; steady-state cycles
to one short batch.

(5) **Adoption handoff to lane 13 — the interface as received
(lane 13, 2026-11-29).** It is the promotion packet extended by
the equivalence objective's fields, not a new shape. A staged
candidate carries: (1) the term/leaf identity and the set it
would join; (2) class and era scope — adoption grain era ×
class, never pooled; (3) its direction (recall-side or
precision-side) and both numbers for that direction per era ×
class; (4) the gold basis the numbers were measured on — the
counts reference plus the gold population named (census state /
keys), so the price is reproducible from the register; (5)
specimen pointers — the adjudicated gold keys the price rests
on, including the FP specimens on the precision side; (6) the
provenance marker for the producing run/instrument, in (d)
form. **Queue shape:** candidates land as a file in this repo —
the cycle's candidate file, `mining/discovery-candidates.jsonl`,
one JSON object per candidate carrying the six fields — and
accumulate at lane 13's seat by citation; chat prose is not a
queue. **No specimen floor binds staging:** a candidate stages
with its two numbers computable on a named gold population,
however small, the basis named so the thinness is visible in
the price; the §4 floor binds adoption ranking only — on lane
13's per-cell floor declaration the accumulated candidates for
that cell rank by J and price for adoption; below floor they
accumulate unranked, exactly as §1(3) carries them. The cycle
ends at the handoff: adoption stays the register's act, gold
adjudication stays reads, nothing in the cycle writes the
battery or the register.

## §2 — Build cost

One lane-03 build pass: cycle driver + trigger/watermark check
(the legs are called, not rewritten; era × class basis
construction reuses the era leg's shard-join form), accounting
validator, staging emitter + NEAR generator, two handoff
packagers, and two venue proof cycles (a dry cycle on the current
register, one era cycle). Estimated at one lane-day of build plus
~30 minutes of venue proof time, from the component sizes above —
every expensive part (generation, pricing, counts machinery, the
register) already exists.

## §3 — Per-cycle running cost

Measured on the settled smoke (hp-class capacity, pre-2001 panel,
all seven bases): ranking 79 s, PMI 51.5 s, combinations 17.5 s,
combination_plus 365.6 s, KMeans 1.1 s, window sweep 0.3 s,
pass-1 pricing 0.5 s, subject-form + non-use legs ~6 s — ≈ 520 s
for the gold legs. Post-2001 era cells price off the shard matrix
(hit legs 71.9 s at the current shard population; era-leg leaf
pricing measured 59 s for two eras × five classes). **Per-cycle
total ≈ 12–15 minutes of one local venue**, plus lane 02's counts
cost for the staged set: one tranche batch per cycle on
local-main at ~30–60 minutes wall per 40–50 leaves (first cycle
plausibly two batches with the NEAR variants; steady state one
short batch), running concurrently with this seat's next cycle
rather than serially after it. No Colab, no EFTS fetch at
this seat: generation reads held bodies and the resident shards.

## §4 — Yield per era at current supply, stated honestly

- **pre-2001**: full supply (487 held bodies, at-floor gold on the
  priced cells). First cycle stages the standing stock (~89
  leaf-shaped survivors + NEAR variants); later cycles stage the
  growth increment only. PMI's survivors concentrate on the
  INACTIVE side and are boilerplate-heavy ('united states',
  'basic diluted') — they stage at provenance (d) like everything
  else and live or die at counting and lane 13's specimen
  adjudication; the cycle does not pre-judge them.
- **fas133 / fas161**: shard coverage ~30% of gold accessions;
  leaf-space generation prices (the era leg found A-ir and A-fx
  survivors), n-gram generation is thin — a handful of staged
  candidates per cycle, IR/FX-shaped, CP/CR/EQ ACTIVE-side
  near zero at current coverage.
- **offsetting / asu**: no held-body supply to speak of. N-gram
  discovery yields **zero** in these eras until body capture
  lands; the cycle still runs their shard-side leaf cells so the
  accounting is uniform, and reports zero as a supply fact, not a
  leg defect (the accounting check distinguishes the two: a
  degenerate basis is named degenerate).

## §5 — What the cycle does not do

It does not adopt (lane 13's act), does not adjudicate gold
(reads), does not fetch bodies or EFTS hits (lane 02's supply),
and does not re-price on a cadence. It closes exactly the mile
that is open: generation → survival → staging → counts →
adoption candidates, standing and accounted.
