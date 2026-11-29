# Pre-2001 fixture capture — outcome (lane 02, 2026-11-29)

**Captured: 487 of the 500-filing draw; 13 missing, all named in the
manifest — every one `no_10k_in_window` (no 10-K in the filing
window; a population fact).** The store gates the pre-133 gold build.

Store: `store/pre2001/fixture.sqlite` (untracked), 49,618,944 bytes,
sha256 `0532424149dbba8a0b78f6d0264c505bd7a15724d0b9026dae9fcfdb902fd90d`;
487 cases, 464 body blobs (blobs dedupe by content — duplicate
accessions serving several draw rows share one blob), integrity ok.
Manifest (tracked): `harvest/pre2001-manifest.csv`, 500 rows.

Captured by fiscal year: 1996: 100, 1997: 98, 1998: 98, 1999: 98,
2000: 93. By stratum: continuity_panel0 225, continuity_panel1 120,
era_user 98, panel_nonuser 44.

Top-up: the full capture's 15 missing included 2 transient SEC
gateway errors (CIK 29646 FY1999, accession 0001005477-00-002441,
HTTP 502; CIK 1093799 FY1999, accession 0000893838-00-000095, HTTP
504). Both were captured by the top-up (local-main run
`derivative-pre2001-topup-20261129T051423Z` proved the captures; the
landed store was rebuilt by the Colab top-up run
`derivative-pre2001-topup-20261129T051632Z` and salvaged flat by
`derivative-collect-topup-20261129T053136Z`). The earlier 485 store
(sha256 `bf2176aa…`) is superseded by the 487 store above.

Route: Colab standard session teal-delta-62, caller
derivative-user:lane-02. Pipeline proven on the 25-filing slice first
(run `derivative-pre2001-capture-20261129T034052Z`, 25/25), then the
full draw (run `derivative-pre2001-capture-20261129T035758Z`, DONE
venue-side stored=485). The full run's declared outputs failed to
collect (object-form output declarations pull empty — venue-runner
collection defect, routed to its owning thread); the store was
salvaged complete by flat string-form collect run
`derivative-collect-full-20261129T045354Z`.
