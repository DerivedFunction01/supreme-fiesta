"""Population intake: the producer's rows, from a published target
plan. A population enters as an immutable, content-addressed plan
bundle, never as a read over the whole catalog; this intake verifies
the bundle and reads its target parts through the catalog module."""

from __future__ import annotations

import json
import pathlib

from . import catalog as catalog_mod


def _plan_surface():
    """The published package's filing-catalog planning surface,
    imported at call time: the bundle completeness check, the
    selection fingerprint, and the plan file name constants."""
    try:
        from edgar_sec.foundation.runtime.paths import (
            DATA_FILE_NAME,
            PLAN_FILE_NAME,
        )
        from edgar_sec.pipelines.filing_catalog.paths import (
            PLAN_TARGETS_DIR,
        )
        from edgar_sec.pipelines.filing_catalog.publication import (
            plan_bundle_complete,
            plan_fingerprint_from_plan,
        )
    except ImportError as exc:
        raise RuntimeError(
            "plan intake requires the published dependency "
            "(the pin stands in pyproject.toml)"
        ) from exc
    return (
        PLAN_FILE_NAME, DATA_FILE_NAME, PLAN_TARGETS_DIR,
        plan_bundle_complete, plan_fingerprint_from_plan,
    )


def map_target(target):
    """One filing_targets row mapped to the corpus catalog-row fields,
    unvalidated, the catalog's materialized resolution columns carried
    beside the standing fields, never discarded."""
    return {
        "accession": target["accession"],
        "cik": target["source_cik"],
        "form": target["form"],
        "file_date": target["filing_date"],
        "period_of_report": target.get("report_date") or None,
        "primary_document": target["primary_document"],
        "exhibit13_document": None,
        "document_path": target.get("document_path"),
        "document_path_source": target.get("document_path_source"),
        "archive_url": target.get("archive_url"),
        "primary_exhibit_like": target.get("primary_exhibit_like"),
    }


def row_of_target(target):
    """One filing_targets row as a validated corpus catalog row."""
    return catalog_mod.validate_row(map_target(target))


class PlanIntake:
    """The intake over one published target-plan bundle: its plan record, its
    completeness under the package's check, and its target rows as validated
    catalog rows. Unbuildable rows collect in self.skipped."""

    def __init__(self, plan_dir):
        self.plan_dir = pathlib.Path(plan_dir)
        (plan_file, _data_file, _targets_dir, _complete, _fingerprint) = (
            _plan_surface()
        )
        meta_path = self.plan_dir / plan_file
        if not meta_path.is_file():
            raise FileNotFoundError(
                "plan bundle carries no plan record: " + str(self.plan_dir)
            )
        self._meta = json.loads(meta_path.read_text())
        self.skipped = []

    def meta(self):
        """The bundle's plan record, as published."""
        return dict(self._meta)

    def plan_id(self):
        """The plan's content-addressed identity, as its record
        names it."""
        return self._meta.get("plan_id")

    def scope(self):
        """The planning scope the bundle was selected under."""
        return self._meta.get("scope")

    def verify(self):
        """The bundle's completeness under the package's own
        check: every required file standing, every recorded target
        part present with its recorded rows, bytes, and digest."""
        (_f, _d, _t, plan_bundle_complete, _fp) = _plan_surface()
        if not plan_bundle_complete(self.plan_dir, self.scope() or ""):
            raise ValueError(
                "plan bundle is incomplete: " + str(self.plan_dir)
            )
        return True

    def fingerprint(self):
        """The bundle's selection fingerprint, recomputed through
        the package's form over its plan record and locator keys."""
        (_f, _d, _t, _c, plan_fingerprint_from_plan) = _plan_surface()
        return plan_fingerprint_from_plan(self.plan_dir, self._meta)

    def _target_part_paths(self):
        """The bundle's target parts, in the plan's recorded
        order: the plan record's target_parts entries where it
        carries them, else the targets partitions in path order."""
        recorded = self._meta.get("target_parts")
        if recorded:
            return [self.plan_dir / part["path"] for part in recorded]
        (_f, data_file, targets_dir, _c, _fp) = _plan_surface()
        return sorted(
            self.plan_dir.glob(
                targets_dir + "/form=*/" + data_file
            )
        )

    def _collect_skip(self, skip):
        if all(entry["accession"] != skip["accession"]
               for entry in self.skipped):
            self.skipped.append(skip)

    def iter_rows(self, batch_size=1024):
        """Yield rows the plan selects, in target-part order, reading
        one Arrow batch per target part at a time so no plan-wide list
        stands in memory."""
        import pyarrow.parquet as pq

        self.verify()
        for path in self._target_part_paths():
            parquet_file = pq.ParquetFile(path)
            for batch in parquet_file.iter_batches(batch_size=batch_size):
                for target in batch.to_pylist():
                    row, skip = catalog_mod.partition_row(
                        map_target(target)
                    )
                    if skip is not None:
                        self._collect_skip(skip)
                        continue
                    yield row

    def rows(self):
        """Every row the plan selects, in target-part order: the
        completeness check first, then each part's targets mapped and
        validated through the catalog module."""
        return list(self.iter_rows())
