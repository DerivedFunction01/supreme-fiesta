# Pre-2001 fixture acquisition — venue job brief

Status: briefed 2026-11-28; runs on a local venue (MSI first, hp-envy spillover) **when the machine is not loaded with other work**. No SEC fetch runs from the Muse VM under any route; this job exists because EFTS cannot substitute for it.

## Why

EFTS full-text coverage is a filing-date boundary at 2001 (verified 2026-11-28: zero hits for known derivative users' 1994–2000 filings; control filings from Feb 2001 answer normally). The pre-FAS 133 era therefore has no harvest route — its evidence base must be **fixtures**: the actual pre-2001 10-K family filings, acquired once, held, and mined/adjudicated locally like the post-2001 fixture store.

## Population, and why we do not acquire it (owner, 2026-11-28)

- 60,904 panel firm-years, fiscal 1996–2000 (11,369 / 12,120 / 12,134 / 12,483 / 12,798), 18,370 distinct CIKs; panel user=1 in 10,451 (IR 7,903; FX 3,881; CP 1,270).
- **Acquiring all 61K is rejected**: catalog resolution plus 61K fetches is a long job buying population coverage this era does not need yet. What the era needs first is *seeding* — era vocabulary for mining and a gold-set slice — and that is a sample's job.

## What we use instead: a stratified seed sample (~500 filings)

- **Fiscal 2000 is partly reachable without fixtures**: Dec-year-end FY2000 10-Ks were filed in early 2001, inside the EFTS boundary, so the harvest covers much of the era's last year. Fixtures concentrate on **1996–1999**.
- Composition (~500): CP users oversampled (the rarest class — up to 200 of the 1,270), IR users ~120, FX users ~80, panel non-users ~100 matched by year and rough size; spread across all four years. Exact draw is the prose-eras lane's, from the panel, recorded in the job manifest.
- Sizing logic: pre-133 filings are short and their derivative disclosure is sparse (see the threshold note below), so each acquired filing is cheap and the vocabulary saturates fast; 500 filings seed mining and a gold slice, and the sample can be *extended by named strata* later if a priced question needs more — extension is a decision, never a drift into the 61K.
- Also check before fetching: any pre-2001 bodies already held in edgar's other fixture groups are used first (the renderer store sampled 2000–2026; other groups were not censused for this era).

## The 20-hit oracle threshold does not transfer to this era (owner, 2026-11-28)

The panel's user label required ≥20 derivative hits under a disclosure regime that demanded substantially more reporting. Before FAS 133, required reporting was substantially less — a firm could be a genuine user with a handful of mentions. Consequences, all binding on pre-133 work:

- **Panel user=0 pre-2001 is weak evidence**: thin-disclosing users fall under the 20-hit line, so panel false negatives concentrate in this era. Tree-side evidence of use against a panel 0 is *expected* here, not anomalous; adjudication against the original filing arbitrates, per the register rules.
- **No imported calibration**: the ≥20 NEAR-probe approximation and any hit-density band calibrated on post-2001 data are invalid pre-133. This era calibrates its own, much lower, density expectations from its fixtures.
- **Sampling strata shift down**: hit-density strata for pre-133 sampling use the era's own distribution, so genuinely-thin users land in the sample instead of being filtered out as noise.

## Era fact that governs seeding (owner, 2026-11-28)

**Before FAS 133, derivative disclosure never had to be in Item 7A.** The post-2001 mining result — Item 7A as the densest derivative section, "risk management" as its signature — is an artifact of the FAS 133 / market-risk disclosure regime and **does not transfer** to this era. Pre-133 evidence lives in the financial statement notes and in MD&A at large. Consequences:

- No Item 7A section probe, signature, or expectation is valid for pre-133 specimens; a pre-133 adjudication that reports "no 7A evidence" has reported nothing.
- Fixture mining over this set measures whole-document and notes vocabulary; era lanes derive their section expectations from this era's fixtures, never imported from the table/prose eras.
- Gold-set seeding from these fixtures completes the core from a whole-document read, per the whole-document rule — which is what the rule was designed for.

## Job shape

1. Target list: the ~500-filing seed sample drawn from panel CIK × fiscal year (1996–1999 core, 2000 only where EFTS cannot reach the filing); resolve each to its 10-K family filing from the filing catalog (accession, primary document).
2. Acquire the primary documents (10-K, 10-K405; amendments out of scope) from SEC archives on the venue; store in the same fixture shape as the existing store (body blobs + case metadata: cik, accession, form, filing date, fiscal year) so the mining and adjudication tooling reads both stores identically.
3. Report: acquired / missing / failed counts per year × panel-user status, with missing named (delisted/never-digitised is a finding, not a silent gap — pre-1996 EDGAR phase-in makes some of this population paper-era).
4. On completion, the prose-eras lane seeds from these fixtures: mining first (era vocabulary), then gold-set core capture for a stratified slice.

## Bounds

- Venue only, when free; yields to any priced programme work on the machine.
- Rate: ordinary SEC fair-access pace from the venue; the job is resumable from its own manifest and never restarts from zero.
