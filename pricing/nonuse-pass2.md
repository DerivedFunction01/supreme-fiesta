# Lane 11 — Pass 2: ZERO probe results + blind re-read audit spec

## 1. ZERO fixture probe — priced, form rejected at sentence/line scope

Run of record: `derivative-nonuse-zero-20261129-20261129T121505Z`, local-main
(MSI), caller `derivative-user:lane-11`, exit 0. Two earlier fires failed at
upload (SSH connection closed on the 8 MB parts); the landed form re-split
the store into 4 MB parts — the store reassembled venue-side and matched
SHA-256 `58851d15…` before the probe ran. Readback run
`derivative-nonuse-zero-readback-20261129-20261129T121827Z` returned the
data file gzip+base64; it is deposited at `pricing/nonuse-zero-probe-data.json`.
Script: `pricing/nonuse_zero_probe.py`. No compute ran on the agent VM.

Population: the 222 held register bodies (the adjudicated filings' own
bodies, accession-keyed; 202 carry chain-head register states). Forms were
searched at sentence scope (Z-A amount-slot zero, Z-C count zero) and at
linearized table-line scope (Z-B), with the priced guards applied
(zero-cost, zero-coupon, "not zero", non-zero excluded and counted: 11
guarded sentences).

**Result: 13 candidate hits in 9 filings — and not one grounds an INACTIVE
class row.** Hand-priced from the returned snippets:

| form | hits / filings | priced composition |
|---|---|---|
| Z-A amount-slot zero | 9 / 5 | 0 grounding INACTIVE |
| Z-B table-line zero | 4 / 4 | 0 grounding INACTIVE |
| Z-C count zero | 0 / 0 | form never fires |

Where the zeros actually sit:

- **Sub-position scope (the A2 pattern, again):** 1136893 FY2024 — "€0
  million" notional for one currency leg while the $/£ legs of the same
  swap book are active; a £0 million liability line beside live positions.
  The zero is real and class-internal, and the class is ACTIVE_YE.
- **Margin-settled carrying zero on live positions:** 1258602 FY2020 —
  derivative contracts recorded "with a fair value of zero" because
  variation margin settles the mark daily; positions are outstanding and
  the ir row is ACTIVE_YE. A zero carrying amount here is a settlement
  mechanic, not an absence.
- **Hypothetical / future zeros:** 1064728 FY2011 (collateral that "would
  have been zero" on a downgrade that did not occur); 71824 FY2000 (call
  options whose fair value "will be zero" at expiration, in an ACTIVE
  filing); 1258602's "LIBOR below zero percent" (zero as a rate level) and
  "will equal zero over the life of the contract" (a lifecycle truism).
- **A true zero statement at the wrong scope:** 1581760 FY2024 — "the fair
  value of the derivative liability was zero" at year-end. Genuine,
  anchor-dated, and it grounds absence of that *liability*; the same
  filing's eq row is ACTIVE_YE on a held warrant asset. Liability-side
  zero ≠ class non-use.
- **Non-position zeros (Z-B residue):** lease-expiry "none of the tenants",
  options "none in excess of market value", a "zero expected dividend
  rate", and one AOCI reclassification line carrying "$-" for a single
  prior-year column in an otherwise ACTIVE filing (1140361 FY2017) —
  period-column residue, not a position row.

**Verdict on A3:** a filer-stated zero, at sentence or table-line scope,
is **not INACTIVE evidence** — in this population it never once coincides
with a non-user class, and its commonest true forms (sub-position zero,
margin-settled zero) coincide with ACTIVE_YE. ZERO therefore does **not**
join the NU forms as a grounding shape; it is recorded as a priced
false-friend family for the INACTIVE side, which is the counterweight
result the audit in §2 also uses: a cascade or reader that treats a zero
amount as absence will manufacture INACTIVE rows out of active books.
One residual stays named and untested: a *position-table row* that is
zero/dash for the class across all period columns would be genuine zero
evidence, but linearization (R-S2: no table geometry anywhere in this
programme) destroys row identity, so this probe cannot see it; the one
dash candidate it did surface was a reclassification row. Pricing that
residual would need a row-aware look at the handful of FAS 161-era
filings whose position tables a zero-row claim is made for — no such
claim currently stands on the register, so the residual is priced at
zero specimens and left named, not open-ended.

## 2. Blind re-read audit spec

Delivered at `pricing/nonuse-audit-spec.md`: sample of 40 NU-0
whole-coverage filings era-quota'd from the measured population (415 rows
/ 139 filings; pre-2001 16 of 40 against its 46% row share, floors of 5
per era, ≥60% carrying a cr/eq NU-0 row), 12 blind-interleaved NU-1/NU-2
positive controls, readers receiving bodies + year-end anchor only, the
instrument-failure rule (a missed control statement voids the wave), and
per era × class false-negative pricing with rotation. Ready for the
coordinator to staff for execution.

## 3. Carried boundaries

A1/A2 stand as NU-2's stated limits per the commission (instrument-scoped;
INACTIVE vs EXITED separated only by stated in-year use) — and the ZERO
probe independently reproduced the A2 shape inside the zero family
(1136893's €0 leg), which is recorded here as corroboration, not a new
defect. The rules-queue items (proposed R-B9 NPNS; A4 own-share forwards)
are with lane 13 per the coordinator's routing.
