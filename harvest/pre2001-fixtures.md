# Pre-2001 fixture acquisition — venue job brief

Status: briefed 2026-11-28; runs on a local venue (MSI first, hp-envy spillover) **when the machine is not loaded with other work**. No SEC fetch runs from the Muse VM under any route; this job exists because EFTS cannot substitute for it.

## Why

EFTS full-text coverage is a filing-date boundary at 2001 (verified 2026-11-28: zero hits for known derivative users' 1994–2000 filings; control filings from Feb 2001 answer normally). The pre-FAS 133 era therefore has no harvest route — its evidence base must be **fixtures**: the actual pre-2001 10-K family filings, acquired once, held, and mined/adjudicated locally like the post-2001 fixture store.

## Population (from the oracle panel, counted 2026-11-28)

- 60,904 panel firm-years, fiscal 1996–2000 (11,369 / 12,120 / 12,134 / 12,483 / 12,798), 18,370 distinct CIKs.
- Panel user=1 in 10,451 of them (IR 7,903; FX 3,881; CP 1,270) — the acquisition priority order is users first, then a matched slice of panel non-users, then the remainder as capacity allows. The full 10-K-family universe (incl. 1994–95) is larger; the catalog count for it is a separate scheduler-route query, not this job's blocker.

## Era fact that governs seeding (owner, 2026-11-28)

**Before FAS 133, derivative disclosure never had to be in Item 7A.** The post-2001 mining result — Item 7A as the densest derivative section, "risk management" as its signature — is an artifact of the FAS 133 / market-risk disclosure regime and **does not transfer** to this era. Pre-133 evidence lives in the financial statement notes and in MD&A at large. Consequences:

- No Item 7A section probe, signature, or expectation is valid for pre-133 specimens; a pre-133 adjudication that reports "no 7A evidence" has reported nothing.
- Fixture mining over this set measures whole-document and notes vocabulary; era lanes derive their section expectations from this era's fixtures, never imported from the table/prose eras.
- Gold-set seeding from these fixtures completes the core from a whole-document read, per the whole-document rule — which is what the rule was designed for.

## Job shape

1. Target list: panel CIK × fiscal year (1996–2000), priority-ordered as above; resolve each to its 10-K family filing(s) from the filing catalog (accession, primary document).
2. Acquire the primary documents (10-K, 10-K405; amendments out of scope) from SEC archives on the venue; store in the same fixture shape as the existing store (body blobs + case metadata: cik, accession, form, filing date, fiscal year) so the mining and adjudication tooling reads both stores identically.
3. Report: acquired / missing / failed counts per year × panel-user status, with missing named (delisted/never-digitised is a finding, not a silent gap — pre-1996 EDGAR phase-in makes some of this population paper-era).
4. On completion, the prose-eras lane seeds from these fixtures: mining first (era vocabulary), then gold-set core capture for a stratified slice.

## Bounds

- Venue only, when free; yields to any priced programme work on the machine.
- Rate: ordinary SEC fair-access pace from the venue; the job is resumable from its own manifest and never restarts from zero.
