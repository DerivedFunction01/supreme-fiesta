# Gold staging — tracked home

The lane13-gold-stage staging code lives here (re-homed from the
scratch staging directory; leg-2 fires run from this tracked home, never
from a scratch directory).

Pinned extractor form: `stage_extract.py`, sha256
727b9775df440007edb111f725ef867354c0c51c60f0ea73e2e6b0317dc1f9e7
(30,703 B): the acquisition re-route form with the accession-route cure:
its resolution leg rides the supplier acquisition system
(engine.submissions record leg, document_acquisition pinned selection,
SecBroker transport) with the period-of-report acceptance rule; the
derivation walk fails a key on a failed governing candidate and accepts
no candidate on an unread cover year. Prior form (the re-route proof
set: run deriv-gold-stage-acqroute-20261206-20261207T033628Z, 16/16
status ok): sha256 eb8201fcf20abf21c0a4ffae109059a02c66c4adada6d46fd14b8944b6f65c08.
Vendored exposure: `pkg.tar.gz` (sha256
50ea2e6bedb82c0196c70cb53ffc930fee83cf08ecc656253814e27d93ff1f2b) with
`pkg-manifest.json`; both ride every fire's uploads. Battery payloads
(ir/fx/cp/cr/eq.json) are copies of the repo `battery/` files. Any change
to the extractor lands here first, with its new sha256 named to the
coordinator in the same act; no fire seals an ad hoc variant.

`fire_leg2.py` installs the batch's keys, reseals job lane13-gold-stage,
verifies the seal, and daemonizes the fire; it refuses to reseal while a
run of the job stands in flight. `keys.json` and `run_id.txt` in this
directory are runtime state, rewritten by each fire.

The Colab form (`fire_leg2_colab.py`) seals the same pinned extractor
under its own job identity, with the session-local broker stood up from
the runner's standup kit by the wrap entry. Its reseal guard is a
two-face test: a barring poll verdict and daemon liveness each bar the
reseal independently, because the record face alone can read
false-negative on a live daemon in a silent upload window; a terminal
record, or a live-state record whose daemon process is dead, is
terminal evidence and does not bar. The session pin is honoured or
refused loudly by the lease, never silently retargeted, and the lease
admits only the high-memory shape for this caller. Installed Python
job scripts are made write-only, the dispatch guard's named remedy for
untracked scripts in readable plaintext form.

The wrap (`wrap_colab.py`) stands the session-local broker up from the
uploaded bundle, probes candidate interpreters with the bundle's own
import test before launch (the bundle's compiled libraries are
interpreter-generation-specific, so an unprobed launch can die at
import before the socket binds), tails the broker log into the wrap
log when the socket never appears, verifies the broker with a health
check plus one real fetch, and only then runs the pinned extractor
against the session broker.

## The extractor's spec

Lane13 gold staging extraction, acquisition re-route form. (This
section is the extractor's spec of record, moved here from the
stage_extract.py module docstring; stage_extract_base.py carries
the broker, fetch, census, and subject-resolution legs.)

Owner ruling (relayed through the coordinator seat): the
resolution leg rides the supplier acquisition system: the machinery in
the supplier repo that resolves a filer and period to the filing and its
documents, instead of a bespoke submissions-record walk. The
hand-rolled legs rediscovered acquisition's edge cases one batch at a
time (the reportDate-year pairing; the filing-index fallback 404s on
the 1996/1997 filings). The period-of-report acceptance rule stands
as ruled (it is the selection semantics); what changes is the
machinery the resolution leg rides.

The acquisition surfaces consumed, all vendored verbatim from the
supplier tree into the job's pkg.tar.gz (fingerprints in
pkg-manifest.json; the capture legs' exposure form):

- Record leg: supplier_sec.engine.submissions.filings:
  zip_filing_arrays / normalize_submission_files / dedupe_filings,
  the normalization core the metadata_sync pipeline runs to build
  submission_metadata. The filer's own record entire (recent + every
  historical file) is zipped into canonical filing records and
  deduplicated first-wins on the accession, disagreements reported
  as anomalies, never silently dropped.
- Document leg: the document_acquisition pipeline's pinned selection
  policy. A usable record primaryDocument is the submitted_primary
  pin (direct fetch). A placeholder primary (the PLACEHOLDER_PRIMARY_
  FILENAMES set) takes the record leg's constructed accession-
  qualified direct URL (build_archive_url, inside zip_filing_arrays'
  archive_url). No usable primary on a pre-2000 filing takes
  bundle_scan: the complete submission text fetched once, the one
  sub-document whose SGML <TYPE> matches the form selected by
  supplier_sec.engine.document.unpacking.streaming; no index page is
  fetched, because pre-2000 indexes carry no further selection
  evidence; this is the route that closes the era index-fallback
  404s. Otherwise exact_form_with_lazy_index: the accession's
  -index.html parsed by supplier_sec.engine.index_pages.parser and the
  primary selected by supplier_sec.pipelines.document_acquisition.
  execution.index_selection.select_index_entry; a bundle_sequence
  selection is extracted from the bundle by sequence with the same
  streaming machinery.
- Exhibit leg: EX-13 documents enumerated by
  supplier_sec.engine.index_pages.enumeration.enumerate_index_targets
  over the parsed index page.
- Identity: supplier_sec.domain.identity.AccessionNumber is the one
  accession form; URLs are supplier_sec.domain.sec_urls'.

Named residual: the subject route for a filing-agent-prefix accession
(the filing's documents stand only under the registrant's directory)
still reads the registrant CIK from the filing's own faces (index
Filer block; complete-submission header CENTRAL INDEX KEY). No
acquisition surface names a registrant CIK from an accession: the supplier platform
resolves subjects through its catalog dataset, which the staging job
does not carry. The route's output feeds the acquisition census on
the subject's own record, which is where its resolution lands.

The derivation leg (the period-of-report cure, with the accession-route
cure): for a key carrying only (cik, fiscal_year), the
acceptance rule keys on the PERIOD OF REPORT, the fiscal period the
filing covers, not on calendar-year equality with the reportDate. The
cured leg censuses the filer's own record entire through the
acquisition record leg, takes the annual family as filed, and selects
in tiers: (A) the period of report ends in the keyed fiscal year; (B)
the period field stands blank on the record, with filingDate in the
fiscal year or the year after; (C) the period pairing stands shifted a
year either side, with filingDate in the fiscal year or the year
after. Within a tier, originals stand before amendments and the first
candidate whose body carries a financial-statements surface governs
(the t111 rule: an amendment shell yields to the original annual).
Tiers B and C are verified on the candidate's own cover: the
fiscal-year-ended year read from the cover must equal the keyed fiscal
year; a candidate whose cover year cannot be read is not accepted on
surface alone (the cover-unverified acceptance form is struck). A
tier-A candidate whose document leg fails steps only within tier A,
same period of report, period-safe; when every tier-A candidate's
document leg has failed the key fails with a named error: the walk
never steps from a failed governing candidate to a different-period
candidate. Year validation is reference-year-relative
only: candidate rows anchor within [fiscal year - 15, fiscal year +
20]; no fixed calendar lock and no century-form filtering enters the
derivation.

Every fetch routes through the host-local SecBroker. Counting form
(unchanged): every battery term regex from the class JSONs
(context_terms + instrument_patterns + named_lists, flattened),
patterns longer than 1500 chars excluded, case-insensitive;
total_hits = deriv-stem + hedg-stem occurrences. Outputs land in
$VENUE_OUTPUT_DIR (default: cwd): per-key .txt, counts.json,
stage-report.json.
