# Index-form capture (owner correction, 2026-11-29)

Staged captures resolve and verify a filing's document set from its
-index.html via the edgar repo's own index machinery — never by downloading
the complete submission (a full bundle is OOM for modern filings).

- `index_capture.py` — the payload. Submissions resolution (with the period
  pin and the in-payload period assertion) or a direct accession; fetches
  only the accession's `-index.html`; selects the primary with the repo's
  `select_index_entry` and any Exhibit 13 with `enumerate_index_targets`
  (`EX-13*`); fetches only the named documents. A `bundle_sequence`
  selection refuses-and-records.
- `indexpkg.tar.gz` — the edgar-sec modules the machinery needs, vendored
  verbatim (the import cone of `parse_html_index`, `parse_json_index`,
  `enumerate_index_targets`, `select_index_entry`: 268 files, ~102 KB
  compressed). Parser fingerprint: `index-page-v4`. Rebuild by re-copying
  the cone from the edgar repo's `edgar_sec` package (sibling checkout, via the untracked binding) and re-tarring with
  `--owner=1000 --group=1000 --numeric-owner`. Venue wraps extract with
  tarfile `filter="data"` and pip-install `selectolax` when absent.
- The manifest of every capture records the index page's sha256 (the
  parser's own `page_sha256`), the fingerprint, both selection results,
  and each fetched document's name/type/sequence/size/sha256.

Re-formed onto this basis (2026-11-29): the four staged EX-13 jobs
(Wintrust, Verizon, Energizer, Washington Federal), the four original-body
jobs (HCP, Pro-Pharmaceuticals, Hollywood Media, Black Hills), the ten
period-pinned corrective captures (Heinz, ConAgra, Access, Darden, Cherry,
Smithfield, CSC, Cascade, Tranzonic, AZZ), and K-Tron (split per year:
FY2002, FY2003). Captures already landed stand in their landed form.
