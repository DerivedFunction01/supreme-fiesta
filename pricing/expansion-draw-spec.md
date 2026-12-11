# Expansion draw specification — past 5K (lane 13)

Owner direction via the coordinator, 2026-12-02: composition
rules for every draw past 5,000 decided filings. The 4K→5K leg
stands as commissioned (EFTS–Campbell disagreement stratum +
agreement-sample consistency checks); this specification
governs the 5K→7.5K composition (commodities, tail ends, delta
material) and any further draw.

## 1. Repeats vs diversity — named shares

Current gold (main's count, 2026-12-02): 4,524 distinct
accessions / 3,223 distinct firms — the diversity side has room
to grow.

- **Cross-year repeats: 25% of each draw.** The same firm at a
  different fiscal year is wanted — repeat keys are drawn from
  firms already in gold, at years not in gold.
- **New firms: 75% of each draw.** Firms with no key in gold.
- The share is a specification figure, stated on each draw's
  account; supply convenience does not set it. A draw whose
  candidate pool cannot fill the new-firm share at 75% states
  the shortfall and its cause on its face rather than silently
  rebalancing.

## 2. Diversity source — current ticker list

New-firm candidates are drawn from a current company ticker
list, so the pool stops circling the same names. **Source of
record for the next draws: the catalog republication's
company_tickers (7,956 firms), published on MSI in its Step A,
2026-12-02** — the SEC's live list is the same source and
serves as the fallback; each draw's account names which list
it used. Candidate firms from the list are joined to the EFTS
hit-store frame / panel keys for filers with a filed annual
report, then accession-deduped against the register before any
commission (the standing dedupe form).

## 3. Budget allocation

Remaining pools: OpenRouter ≈ $5, Liquid ≈ $2 — both
available, on either venue, no per-batch cap; the picked
decision-model set (true decision models only) remains the
sole guardrail.

- **Liquid pool (≈ $2)** funds the d1.2-carrying strata: the
  disagreement stratum's span decisions and the zero-hit
  control stratum, on the direct route (route=liquid-direct).
- **OpenRouter pool (≈ $5)** funds Jev: the agreement-sample
  consistency checks and the expansion batches' decision
  stage, including the gen retro completion.
- Spend reports per stratum from usage.cost / the key's
  account, in the batch-account form, to lane 13.

## 4. Strata and lanes

- Disagreement stratum (4K→5K): reader lanes on lane 13's
  commissions as slices land; decision spend per §3.
- Past-5K draws (this specification): repeats drawn across all
  five eras pro rata to gold's era mass; new firms drawn from
  the ticker source with era assigned by the firm's filed
  annuals. Commodities (cp) and the tail strata take priority
  in draw order, per the expansion composition.
- Every draw states, on its face: repeat count and share,
  new-firm count and share, ticker source used, exclusions
  applied (decided keys, UNRESOLVED shells, decided
  accessions), and the budget pool its decisions ride.
