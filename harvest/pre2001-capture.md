# Pre-2001 fixture capture — outcome (lane 02, 2026-11-29)

**Captured: 485 of the 500-filing draw; 15 missing, all named in the
manifest with reasons.** The store gates the pre-133 gold build.

Store: `store/pre2001/fixture.sqlite` (untracked), 49,381,376 bytes,
sha256 `bf2176aa1881348663a095de91be7f13f1de529630add7f078de3e84a18c258a`;
485 cases, 462 body blobs (blobs dedupe by content — duplicate
accessions serving several draw rows share one blob), integrity ok.
Manifest (tracked): `harvest/pre2001-manifest.csv`, 500 rows.

Captured by fiscal year: 1996: 100, 1997: 98, 1998: 98, 1999: 96,
2000: 93. By stratum: continuity_panel0 224, continuity_panel1 119,
era_user 98, panel_nonuser 44.

Missing (15): 13 × `no_10k_in_window` (no 10-K in the filing window —
population fact, named per row in the manifest) and 2 × transient SEC
gateway errors on the .txt fetch, both FY1999 with accession and URL
recorded (CIK 29646, accession 0001005477-00-002441, HTTP 502; CIK
1093799, accession 0000893838-00-000095, HTTP 504) — retryable as a
two-fetch top-up whenever a venue slot is free.

Route: Colab standard session teal-delta-62, caller
derivative-user:lane-02. Pipeline proven on the 25-filing slice first
(run `derivative-pre2001-capture-20261129T034052Z`, 25/25), then the
full draw (run `derivative-pre2001-capture-20261129T035758Z`, DONE
venue-side stored=485). The full run's declared outputs failed to
collect (object-form output declarations pull empty — venue-runner
collection defect, routed to its owning thread); the store was
salvaged complete by flat string-form collect run
`derivative-collect-full-20261129T045354Z`.
