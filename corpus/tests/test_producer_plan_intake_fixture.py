"""Fixture controls for the producer's plan intake: a population
enters as a published target plan, and the intake collects the
locatorless row. Fictional throughout."""


from __future__ import annotations

import hashlib
import html as html_mod
import importlib.util
import pathlib
import re

import pytest

from corpus.consumer import read as read_mod
from corpus.producer import build as build_mod
from corpus.producer import cache as cache_mod
from corpus.producer import catalog as catalog_mod
from corpus.producer import dag_specs
from corpus.producer import population as population_mod
from corpus.producer import publication as publication_mod
from corpus.producer import publish as publish_mod

HAS_PACKAGE = importlib.util.find_spec("edgar_sec") is not None
requires_package = pytest.mark.skipif(
    not HAS_PACKAGE,
    reason="published dependency not installed here",
)


from corpus.tests.producer_fixture_support import (
    ROWS, _accession, requires_package,
)


def _plan_fixture_root(tmp_path, targets):
    """A fixture target-plan bundle over the given filing_targets rows, in the
    published package's bundle form: a plan record and one part per form."""
    import json as json_mod

    import pyarrow as pa
    import pyarrow.parquet as pq
    from edgar_sec.domain.document.path_facts import (
        PLACEHOLDER_PRIMARY_FILENAMES,
    )
    from edgar_sec.domain.filing_catalog.document_names import (
        is_primary_exhibit_filename,
    )
    from edgar_sec.domain.filing_catalog.schemas import TARGET_SCHEMA
    from edgar_sec.pipelines.filing_catalog.paths import (
        form_partition_directory,
    )

    from corpus.producer import catalog_intake as intake_mod

    bundle = tmp_path / "plan-bundle"
    count = len(targets)

    def materialized(target):
        """One target's materialized resolution columns, in the filing
        catalog pipeline's own form."""
        primary = target["primary_document"]
        if primary:
            leaf = (
                target["accession"] + "-" + primary
                if primary in PLACEHOLDER_PRIMARY_FILENAMES
                else primary
            )
            return {
                "document_path": target.get(
                    "document_path", primary),
                "document_path_source": target.get(
                    "document_path_source", "primary_document"),
                "archive_url": target.get(
                    "archive_url",
                    f"https://example.invalid/"
                    f"{target['accession']}/{leaf}"),
                "primary_exhibit_like": target.get(
                    "primary_exhibit_like",
                    is_primary_exhibit_filename(primary)),
            }
        bundle_name = target["accession"] + ".txt"
        return {
            "document_path": target.get("document_path", bundle_name),
            "document_path_source": target.get(
                "document_path_source", "submission_bundle"),
            "archive_url": target.get(
                "archive_url",
                f"https://example.invalid/"
                f"{target['accession']}/{bundle_name}"),
            "primary_exhibit_like": target.get(
                "primary_exhibit_like", False),
        }

    resolved = [materialized(t) for t in targets]
    rows = {
        "occurrence_id": [f"occ-{i + 1}" for i in range(count)],
        "document_locator_key": [f"loc-{i + 1}" for i in range(count)],
        "source_cik": [t["source_cik"] for t in targets],
        "accession": [t["accession"] for t in targets],
        "form": [t["form"] for t in targets],
        "filing_date": [t["filing_date"] for t in targets],
        "report_date": [t["report_date"] for t in targets],
        "primary_document": [t["primary_document"] for t in targets],
        "document_path": [r["document_path"] for r in resolved],
        "archive_url": [r["archive_url"] for r in resolved],
        "document_path_source": [
            r["document_path_source"] for r in resolved
        ],
        "primary_exhibit_like": [
            r["primary_exhibit_like"] for r in resolved
        ],
        "reported_size": [100] * count,
    }
    for name in TARGET_SCHEMA.names:
        if name.startswith("is_"):
            rows[name] = (
                [False] * count if name.endswith("numeric")
                else [True] * count
            )
    assert set(rows) == set(TARGET_SCHEMA.names)
    table = pa.table(rows, schema=TARGET_SCHEMA)
    forms = []
    for target in targets:
        if target["form"] not in forms:
            forms.append(target["form"])
    target_parts = []
    counts = {}
    for form in forms:
        indices = [
            i for i, t in enumerate(targets) if t["form"] == form
        ]
        part_table = table.take(pa.array(indices))
        relative = (
            "targets/" + form_partition_directory(form)
            + "/data.parquet"
        )
        part_path = bundle / relative
        part_path.parent.mkdir(parents=True, exist_ok=True)
        pq.write_table(part_table, part_path)
        data = part_path.read_bytes()
        counts[form] = len(indices)
        target_parts.append({
            "form": form,
            "path": relative,
            "row_count": len(indices),
            "sha256": hashlib.sha256(data).hexdigest(),
            "byte_size": len(data),
        })
    locator = pa.table({
        "document_locator_key": [f"loc-{i + 1}" for i in range(count)],
    })
    pq.write_table(locator, bundle / "locator_groups.parquet")
    (bundle / "selection_report.json").write_text("{}\n")
    plan = {
        "plan_id": "fixture-plan",
        "catalog_id": "fixture-catalog",
        "scope": "deterministic",
        "plan_schema_version": "1.4",
        "counts": counts,
        "target_parts": target_parts,
    }
    (bundle / "plan.json").write_text(
        json_mod.dumps(plan, indent=1) + "\n"
    )
    return intake_mod.PlanIntake(bundle)


def _target(row, **overrides):
    target = {
        "source_cik": row["cik"],
        "accession": row["accession"],
        "form": row["form"],
        "filing_date": row["file_date"],
        "report_date": row["period_of_report"],
        "primary_document": row["primary_document"],
    }
    target.update(overrides)
    return target


def test_plan_intake_collects_an_empty_primary_document_row_as_a_bundle_row(tmp_path):
    empty_accession = _accession("0000000999", "26", "000009")
    intake = _plan_fixture_root(tmp_path, [
        _target(ROWS[0]),
        _target(ROWS[1], accession=empty_accession,
                primary_document=""),
        _target(ROWS[2]),
    ])
    rows = intake.rows()
    assert [r["accession"] for r in rows] == [
        ROWS[0]["accession"], empty_accession, ROWS[2]["accession"],
    ]
    assert intake.skipped == []
    bundle_row = rows[1]
    assert bundle_row["primary_document"] == ""
    assert bundle_row["document_path"] == empty_accession + ".txt"
    assert bundle_row["document_path_source"] == "submission_bundle"
    assert bundle_row["archive_url"].endswith(
        empty_accession + ".txt"
    )
    assert bundle_row["primary_exhibit_like"] is False


def test_plan_intake_refuses_other_validation_failures(tmp_path):
    intake = _plan_fixture_root(tmp_path, [
        _target(ROWS[0], form=""),
    ])
    with pytest.raises(ValueError, match="missing required fields"):
        intake.rows()
    assert intake.skipped == []

    intake = _plan_fixture_root(tmp_path / "second", [
        _target(ROWS[0], form="", primary_document=""),
    ])
    with pytest.raises(ValueError, match="missing required fields"):
        intake.rows()
    assert intake.skipped == []


def test_plan_intake_names_its_plan_and_collects_the_locatorless_row(tmp_path):
    intake = _plan_fixture_root(tmp_path, [
        _target(ROWS[0]),
        _target(ROWS[1], accession=" ",
                primary_document="", document_path=None,
                archive_url=None),
    ])
    assert intake.verify() is True
    assert intake.plan_id() == "fixture-plan"
    assert intake.scope() == "deterministic"
    rows = intake.rows()
    assert [r["accession"] for r in rows] == [ROWS[0]["accession"]]
    assert intake.skipped == [
        {"accession": " ", "missing": ["document_path"]}
    ]
    assert catalog_mod.validate_row(rows[0]) == rows[0]
