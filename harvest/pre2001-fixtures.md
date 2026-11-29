# Pre-2001 fixture acquisition — lane 02 task brief

Status: briefed 2026-11-28. **Capturing raw filings is a thread-bound task** (owner, 2026-11-28): this acquisition belongs to **lane 02 (harvest & store)** as its own task, owned end-to-end by that thread — its manifest, its checkpoints, its completion report. The venue (MSI first, hp-envy spillover) is only the lane's execution route, used when the machine is not loaded with other work; the task is never a detached venue job floating without its owning thread, and the same holds for the post-2001 harvest capture. No SEC fetch runs from the Muse VM under any route; this task exists because EFTS cannot substitute for it.

## Why

EFTS full-text coverage is a filing-date boundary at 2001 (verified 2026-11-28: zero hits for known derivative users' 1994–2000 filings; control filings from Feb 2001 answer normally). The pre-FAS 133 era therefore has no harvest route — its evidence base must be **fixtures**: the actual pre-2001 10-K family filings, acquired once, held, and mined/adjudicated locally like the post-2001 fixture store.

## Population, and why we do not acquire it (owner, 2026-11-28)

- 60,904 panel firm-years, fiscal 1996–2000 (11,369 / 12,120 / 12,134 / 12,483 / 12,798), 18,370 distinct CIKs; panel user=1 in 10,451 (IR 7,903; FX 3,881; CP 1,270).
- **Acquiring all 61K is rejected**: catalog resolution plus 61K fetches is a long job buying population coverage this era does not need yet. What the era needs first is *seeding* — era vocabulary for mining and a gold-set slice — and that is a sample's job.

## What we use instead: a stratified seed sample (~500 filings)

- **Fiscal 2000 is partly reachable without fixtures**: Dec-year-end FY2000 10-Ks were filed in early 2001, inside the EFTS boundary, so the harvest covers much of the era's last year. Fixtures concentrate on **1996–1999**.
- **Primary stratum: continuity seeding from fiscal 2001 (owner, 2026-11-28).** 2001 is the first fully reachable year (EFTS + fixtures + panel), so seed backwards from it: firms the panel calls users in FY2001, looked for in their own 1996–2000 filings. Counted from the panel: 3,063 FY2001 user firms; 2,879 of them have pre-2001 panel rows (12,076 firm-years; 1,852 firms present all five years). A firm using derivatives in 2001 is the best available prior for a pre-133 user, and its earlier filings show exactly what this programme needs to learn: how a known user reported under the sparse regime.
- The highest-information specimens in that stratum are the **panel-0 years of 2001 users**: of their 12,076 earlier firm-years, 5,715 (47%) read panel user=0 — the 20-hit line missing firms we have strong reason to believe used derivatives. Those filings are where era calibration and the panel's era false-negative rate get measured.
- Composition (~500): continuity stratum first (~350, weighted to panel-0 years of 2001 users and to CP — only 335 FY2001 CP users, 1,329 earlier firm-years), then era panel users not in the 2001 set (~100, CP oversampled), then matched panel non-users (~50). Exact draw is the prose-eras lane's, from the panel, recorded in the job manifest.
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

## Capture form: raw .txt only, no normalization (owner, 2026-11-28)

Capture would be compute-bound only if it normalized — so it doesn't. In this era EDGAR filings are basically ASCII documents, not HTML: the complete submission is one ASCII .txt file, and the raw .txt is more than abundant for everything downstream: mining reads it as-is, adjudication reads it as-is, and the one file carries the whole submission (primary document and exhibits, EX-13 included, inside the SGML envelope). Therefore:

- **Capture is fetch + store, I/O-bound, not compute-bound** — no HTML stripping, no parsing, no normalization at capture time, and none needed later as a capture-stage concern; any reading transformation happens in the reading lane, at read time, over the raw store.
- The "when the machine is not loaded" condition relaxes accordingly: an I/O-bound fetch at fair-access pace does not contend with compute work. The binding constraint stays origin, not load — SEC fetches run from the venue route, never from the Muse VM.
- A drawn filing that exists only in HTML (rare pre-2001) is recorded as missing-with-reason, not normalized into the set; the .txt-only rule keeps the store one uniform shape.

## Task shape (lane 02)

1. Target list: the ~500-filing seed sample drawn from panel CIK × fiscal year (1996–1999 core, 2000 only where EFTS cannot reach the filing); resolve each to its 10-K family filing from the filing catalog (accession, primary document).
2. Acquire the primary documents (10-K, 10-K405; amendments out of scope) from SEC archives on the venue; store in the same fixture shape as the existing store (body blobs + case metadata: cik, accession, form, filing date, fiscal year) so the mining and adjudication tooling reads both stores identically.
3. Report: acquired / missing / failed counts per year × panel-user status, with missing named (delisted/never-digitised is a finding, not a silent gap — pre-1996 EDGAR phase-in makes some of this population paper-era).
4. On completion, the prose-eras lane seeds from these fixtures: mining first (era vocabulary), then gold-set core capture for a stratified slice.

## Bounds

- Venue only; on the local machines it yields to priced programme work, and capture is also a named load for Colab standard sessions (owner, 2026-11-28) — SQL-shaped queries, fetch/store/light shaping only; anything compute-bound is re-shaped into a query or moved to a strong venue.
- Rate: ordinary SEC fair-access pace from the venue; the job is resumable from its own manifest and never restarts from zero.
