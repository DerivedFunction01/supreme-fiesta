# CP cascade — extraction pass 1: n-gram leaves derived from the pre-2001 gold (lane 06)

Findings first:

- **The naive form fails, and the failure is the first finding.**
  An unanchored document-precision census over the register's
  pre-2001 base (45 positives / 26 INACTIVE) yields 26,096
  "candidates" at precision ≥ .85 — boilerplate accidents of a
  26-document contrast set ("u.s. dollars.", "period ended
  march"). Derivation against the register's INACTIVE rows alone
  cannot work at this base size; the direction's own seed side is
  the cure, not an ornament.
- **Seed-anchored derivation works.** Restricting the census to
  n-grams (n=2,3) carrying a commodity-specific or instrument
  token — the commodity-specific lists as seed side — yields 843
  candidates whose head is real instrument vocabulary. The
  stated shortlist rule (derived FY1996–98: derivation precision
  ≥ .90, positive document frequency ≥ 5, holdout precision
  ≥ .80) keeps **38 candidates whose union prices P .842 /
  R .941 on the untouched FY1999–2000 holdout** (16 tp / 3 fp /
  1 fn). That is a validated detector set, derived from gold,
  priced as a set on its own spotting.
- **The extracted set is era-bound, and says so.** The same
  38-candidate union on the full register prices P .414 /
  R .968: pre-2001 vocabulary does not transfer post-2001 — the
  same era wall every other instrument in this programme has
  hit. The set enters as a pre-2001 detector set; post-2001
  derivation waits for post-2001 cells at floor (the hunt draws).
- **Three extracted leaves price as standalone detectors on the
  full register** and are new to the hand-built battery:
  `commodity swaps` P .941 / R .258 (16 tp / 1 fp);
  `futures contracts` P .725 / R .468 (29 tp / 11 fp) — lane 03's
  era carrier, now gold-priced as a CP detector in its own
  right; `forward contracts` holdout P 1.000 / R .529.
  `commodity futures` bare prices holdout P 1.000 / R .294 in
  the pre-2001 world: the era's frame boilerplate is thin, and
  the stance discriminator earns its keep post-2001, where the
  pooled raw phrase prices .679.
- **One contaminated member is named, not silently kept:**
  `option contracts` (holdout P 1.000 / R .529) and its sibling
  `employee stock option` (holdout P .800) spot equity-
  compensation prose as readily as commodity positions. As CP
  detectors they are priced on their spotting and carry that
  reading; a CP-specific option form needs the commodity anchor
  the specific NEAR forms already supply.

Passes of record (MSI, caller `derivative-user`, exit 0):
`derivative-cp-extract1-20261129-20261129T135218Z` (naive census —
the negative result), `derivative-cp-extract2-20261129-20261129T135545Z`
(seed-anchored census; `pricing/cp-extract2-results.json`, 843 +
845 candidates with per-candidate prices in-sample, on holdout,
and on the full register), `derivative-cp-extract3-20261129-20261129T140017Z`
(shortlists and union prices; `pricing/cp-extract3-results.json`).
Scripts `pricing/cp_extract1.py`, `cp_extract2.py`, `cp_extract3.py`.
Derivation base: the 71 priced pre-2001 register accessions
(45 positives); split derivation FY1996–98 (41 docs), holdout
FY1999–2000 (30 docs).

## What enters, and how

Under "detectors spot; nothing chains" and "candidates enter only
priced": the 38-candidate shortlist union is a priced pre-2001 CP
detector set (holdout .842/.941); `commodity swaps`,
`futures contracts`, and `forward contracts` are priced
standalone detectors. None of them refines another set's output;
each stands on its own spotting at the price printed. The
full-base-derived shortlist (22 candidates at derivation
precision 1.0, df ≥ 8; union pre-2001 P 1.000 / R .822) is
in-sample derivation and is recorded as a candidate register
only — it has no holdout and enters nothing until a validation
base exists.

## Method note for the next ripe cell

The derivation recipe that worked: seed-anchored census +
split-by-time derivation + holdout-priced shortlist rule. The
recipe that failed: unanchored precision against a small
register contrast set. Both are recorded because the FX cell
(pre-2001 fx at floor) is the other ripe extraction candidate,
and its lane should not have to rediscover the contrast-set
wall.
