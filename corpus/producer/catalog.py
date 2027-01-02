"""Filing catalog rows: the producer's metadata intake.

A catalog row names one filing occurrence: its accession, CIK, form,
file date, period of report, and the documents to fetch (the primary
document, and Exhibit 13 where the row names one). Rows arrive as a
JSON-lines export of the filing catalog or through the plan
intake; the fields read here are the ones corpus/schema.json
declares.

Every row carries the primary document's resolution in the filing
catalog pipeline's solved form: document_path (the locator the
build fetches), document_path_source (the pipeline class that
produced the locator: primary_document, or submission_bundle where
the primary document is missing and the locator is the
complete-submission bundle), archive_url, and primary_exhibit_like.
Rows the catalog materialized carry the four fields already; rows
arriving without them (the JSON-lines export form) derive them
here, at validation, so both forms emit one shape.
"""

from __future__ import annotations

import json
import pathlib

REQUIRED = ("accession", "cik", "form", "file_date", "document_path")

SKIPPABLE_MISSING = ("document_path",)

PATH_SOURCE_PRIMARY = "primary_document"
PATH_SOURCE_BUNDLE = "submission_bundle"


def _resolution_surface():
    """The published package's resolution surface, imported at
    call time as clean.py imports the cleaner: the callable
    primary-resolution derivation, the placeholder filename
    set its stub class names, and the accession identity type
    whose from_any form normalizes either accession spelling
    to the hyphenated one."""
    try:
        from edgar_sec.domain.document.path_facts import (
            PLACEHOLDER_PRIMARY_FILENAMES,
        )
        from edgar_sec.domain.filing_catalog.primary_resolution import (
            resolve_primary_document,
        )
        from edgar_sec.domain.identity import AccessionNumber
    except ImportError as exc:
        raise RuntimeError(
            "catalog resolution requires the published dependency "
            "(the pin stands in pyproject.toml)"
        ) from exc
    return resolve_primary_document, PLACEHOLDER_PRIMARY_FILENAMES, AccessionNumber


def resolve_row(row):
    """One catalog row with its resolution fields carried.

    A row that already carries document_path is the catalog's
    materialized form and returns unchanged. A row without it
    derives the same fields through the package's callable
    derivation (resolve_primary_document), whose semantics the
    package pins against its materialization across the classes;
    this module carries no derivation rule of its own. A row
    whose accession is empty cannot ground a derivation and keeps
    no document_path, so validation names the lack instead of
    this function raising over it.

    The callable's contract takes the hyphenated accession, and
    the catalog's rows carry the flat spelling, so the accession
    is normalized here, at this one derivation home, through the
    package's identity surface before the call: without it the
    bundle and stub classes derive locators off the flat string,
    which the materialization never produces. The row itself
    keeps its own spelling; only the derivation input is
    normalized. A string that is no accession in either spelling
    passes through unchanged, under the derivation's standing
    behavior over it.

    One marker is this side's own: a derived placeholder-stub
    locator (the primary names one of the package's placeholder
    filenames) is locator construction, not evidence authorizing
    retrieval, so the row carries archive_url_constructed and
    the fetch leg lands it under the placeholder-unresolved
    class instead of fetching on the strength of the
    construction. A catalog-materialized stub row carries no
    marker: its qualified locator is the catalog's own.
    """
    if row.get("document_path"):
        return dict(row)
    accession = str(row.get("accession") or "").strip()
    if not accession:
        return dict(row)
    resolve_primary_document, placeholder_names, accession_type = (
        _resolution_surface()
    )
    try:
        accession_number = accession_type.from_any(accession).value
    except ValueError:
        accession_number = accession
    primary = str(row.get("primary_document") or "").strip() or None
    resolution = resolve_primary_document(
        source_cik=row.get("cik"),
        accession_number=accession_number,
        primary_document=primary,
        archive_url=row.get("archive_url"),
    )
    resolved = dict(row)
    resolved["primary_document"] = resolution.primary_document
    resolved["document_path"] = resolution.document_path
    resolved["document_path_source"] = resolution.document_path_source
    resolved["archive_url"] = resolution.archive_url
    resolved["primary_exhibit_like"] = resolution.primary_exhibit_like
    if primary is not None:
        stub_name = primary[1:] if primary.startswith("/") else primary
        if stub_name in placeholder_names:
            resolved["archive_url_constructed"] = True
    return resolved


def missing_fields(row):
    """The required fields a catalog row lacks, in declaration
    order."""
    return [name for name in REQUIRED if not row.get(name)]


def validate_row(row):
    """Return one catalog row in its resolved shape, or refuse it
    by name.

    A row missing a required field is refused: the accession it
    cannot name is a row the build cannot fetch. Every intake form
    (a JSON-lines export, the plan intake in catalog_intake)
    validates through this one home, and resolution runs here so
    both forms emit one shape.
    """
    resolved = resolve_row(row)
    missing = missing_fields(resolved)
    if missing:
        raise ValueError(
            "catalog row missing required fields: " + ", ".join(missing)
        )
    return resolved


def partition_row(row):
    """One catalog row's intake disposition, as a (row, skip) pair.

    A row that validates returns (row, None). A row with no
    derivable locator at all returns (None, skip): after
    resolution, the only way a row lacks document_path is an
    accession that cannot ground the bundle derivation, a catalog
    defect the pipeline's materialization cannot produce (its
    locator branch always yields a path), and the intake collects
    the row under the build's skip record instead of refusing the
    whole intake on it. The skip entry names the row's accession
    and the missing field. Every other defect refuses through
    validate_row, by name.
    """
    resolved = resolve_row(row)
    missing = missing_fields(resolved)
    if not missing:
        return resolved, None
    if tuple(missing) == SKIPPABLE_MISSING:
        return None, {
            "accession": resolved.get("accession"),
            "missing": list(missing),
        }
    return validate_row(resolved), None


def read_catalog_rows(path):
    """Yield catalog rows from a JSON-lines export, in file order."""
    for line in pathlib.Path(path).read_text().splitlines():
        if not line.strip():
            continue
        yield validate_row(json.loads(line))


def fiscal_year_of(row):
    """The filing's fiscal year: the period of report's year, falling
    back to the file date's year."""
    for field in ("period_of_report", "file_date"):
        value = row.get(field)
        if value:
            return int(str(value)[:4])
    raise ValueError("catalog row carries no dated field: " + str(row.get("accession")))


def filing_key_of(row):
    """The corpus key for a catalog row: cik_fiscal-year."""
    return f"{row['cik']}_{fiscal_year_of(row)}"
