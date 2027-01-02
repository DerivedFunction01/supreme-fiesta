"""The register's one-time migration acts, in code.

This module carries the gold register's migration into two DAG
snapshots roots under its own bucket, one per tranche, executing
the register RelationSpec declarations in dag_specs under the
publication discipline in publication and publish (parts first,
catalog last).

Register data mapping, executed on the dag_specs declarations
(the declarations govern each relation's primary key, merge
strategy, and sort order; fields beyond the key and join fields
are this mapping):

- Every relation's rows are restricted to its tranche's filings.
  The filing key is (cik, fiscal_year), the register's grain; the
  tranche of a filing is the tranche its cells were resolved
  under: a filing whose cells carry the unseen manual read's
  resolving lane is unseen, and every other filing is seen. On
  the standing register this rule yields the tranches of record:
  4,716 unseen filings and 10,284 seen filings.
- accession_bridge carries its source columns entire.
- filings gains its accession from accession_bridge (the bridge
  is in the dataset, so the join contract does not change); its
  declared form and filing-date fields carry null, because the
  standing register's filings relation carries no such values.
- cells and flags carry their source columns entire, beyond
  their declared key fields: the payload is the register.
- gen_records gains its accession from accession_bridge and
  carries the GEN risk class, the class-independent class its
  records stand for; its other columns are its source columns.
- split gains its accession from accession_bridge and a tranche
  column naming its filing's tranche; its other columns are its
  source columns.

Each tranche root publishes one checkpoint node whose snapshot id
names the tranche and the source manifest (publication's
register_snapshot_id over the source catalog.json and its sha256),
with the tranche and the source manifest recorded in the node's
metadata. Uploads ride publish.upload_dag_root under the seen/
and unseen/ prefixes, parts first and catalog last.

The spanning-join read contract over the two roots stands in
spanning_join_sample: pin one snapshot id per DAG, compile the
same views per DAG through the package's resolution, union each
relation, and join on accession, CIK, and fiscal year.

Transfer sources are read only: this module carries no act on
any source-org bucket or dataset beyond reading it.
"""

from __future__ import annotations

import hashlib
import json
import pathlib

from . import dag_specs, population, publication
from . import publish as publish_mod

SOURCE_REGISTER_BUCKET = "open-edgar-sec/derivative-gold-register"
SOURCE_REGISTER_MANIFEST = "catalog.json"
REGISTER_RELATION_FILES = (
    "filings", "accession_bridge", "cells", "flags",
    "gen_records", "split",
)
UNSEEN_RESOLVING_LANE = "unseen-manual-read"
GEN_RISK_CLASS = "GEN"
ROOT_PREFIXES = {"seen": "seen/", "unseen": "unseen/"}


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tranche_keys(source_dir):
    """The two tranches' filing keys, read from the standing
    register's relations in source_dir: unseen is the set of keys
    whose cells the unseen manual read resolved; seen is every
    other filing key the register carries."""
    import pyarrow.parquet as pq

    source_dir = pathlib.Path(source_dir)
    cells = pq.read_table(source_dir / "cells.parquet").to_pylist()
    filings = pq.read_table(source_dir / "filings.parquet").to_pylist()
    unseen = {
        (row["cik"], row["fiscal_year"])
        for row in cells
        if row["resolving_lane"] == UNSEEN_RESOLVING_LANE
    }
    all_keys = {(row["cik"], row["fiscal_year"]) for row in filings}
    return {"seen": all_keys - unseen, "unseen": unseen & all_keys}


def _mapped_rows(name, rows, keys, bridge, tranche):
    """One relation's rows restricted to one tranche's filings,
    under the data mapping this module's docstring states."""
    kept = [
        row for row in rows
        if (row["cik"], row["fiscal_year"]) in keys
    ]
    if name == "filings":
        return [
            {
                "accession": bridge[(row["cik"], row["fiscal_year"])],
                "cik": row["cik"],
                "fiscal_year": row["fiscal_year"],
                "form": None,
                "file_date": None,
                "period_of_report": None,
                **{
                    col: row[col] for col in row
                    if col not in ("cik", "fiscal_year")
                },
            }
            for row in kept
        ]
    if name == "gen_records":
        return [
            {
                "accession": bridge[(row["cik"], row["fiscal_year"])],
                **row,
                "risk_class": GEN_RISK_CLASS,
            }
            for row in kept
        ]
    if name == "split":
        return [
            {
                "accession": bridge[(row["cik"], row["fiscal_year"])],
                **row,
                "tranche": tranche,
            }
            for row in kept
        ]
    return kept


def _write_part(stage_dir, declaration, rows):
    """Write one relation's single part under the staging dir and
    return its part descriptor for the node manifest."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    sort_cols = [
        col for col in declaration.sort_order
    ]
    rows = sorted(
        rows,
        key=lambda row: tuple(
            "" if row.get(col) is None else str(row[col])
            for col in sort_cols
        ),
    )
    declared = [name for name, _ in declaration.fields]
    columns = declared + [
        col for col in (rows[0] if rows else {})
        if col not in declared
    ]
    table = pa.table(
        {col: [row.get(col) for row in rows] for col in columns}
    )
    rel_dir = pathlib.Path(stage_dir) / declaration.name
    rel_dir.mkdir(parents=True, exist_ok=True)
    part_path = rel_dir / "part-00000.parquet"
    pq.write_table(table, part_path)
    first_key = declaration.primary_key[0]
    key_values = [str(row[first_key]) for row in rows if row.get(first_key)]
    return {
        "path": declaration.name + "/part-00000.parquet",
        "sha256": _sha256_file(part_path),
        "row_count": len(rows),
        "byte_size": part_path.stat().st_size,
        "key_min": min(key_values) if key_values else None,
        "key_max": max(key_values) if key_values else None,
    }


def build_register_root(source_dir, tranche, keys, root_dir,
                        source_manifest_id):
    """Build and publish one tranche's snapshots root at root_dir
    from the standing register's relations in source_dir. Returns
    the publication record (snapshot id and manifest sha256)."""
    import pyarrow.parquet as pq

    source_dir = pathlib.Path(source_dir)
    root_dir = pathlib.Path(root_dir)
    root_dir.mkdir(parents=True, exist_ok=True)
    tables = {
        name: pq.read_table(source_dir / (name + ".parquet")).to_pylist()
        for name in REGISTER_RELATION_FILES
    }
    bridge = {
        (row["cik"], row["fiscal_year"]): row["accession"]
        for row in tables["accession_bridge"]
    }
    snapshot_id = publication.register_snapshot_id(
        tranche, source_manifest_id
    )
    stage_dir = root_dir / (".stage-" + snapshot_id)
    relations = {}
    for declaration in dag_specs.REGISTER_RELATIONS:
        rows = _mapped_rows(
            declaration.name, tables[declaration.name], keys,
            bridge, tranche,
        )
        relations[declaration.name] = [
            _write_part(stage_dir, declaration, rows)
        ]
    manifest = publication.build_manifest(
        snapshot_id, "checkpoint", relations,
        schema_versions={
            d.name: d.schema_version for d in dag_specs.REGISTER_RELATIONS
        },
        metadata={
            "tranche": tranche,
            "source_manifest": source_manifest_id,
            "source_bucket": SOURCE_REGISTER_BUCKET,
        },
        created_at="2026-12-30",
    )
    return publication.publish_snapshot(
        root_dir, manifest, expected_parent_id=None,
        staged_dir=stage_dir,
    )


def migrate_register(source_dir, work_dir, bucket=None, token=None,
                     provider=None):
    """The register migration entire: download-side relations in
    source_dir, both roots built under work_dir and uploaded to
    the register bucket under their tranche prefixes, parts first
    and catalog last. Returns one record per tranche root."""
    bucket = bucket or population.REGISTER_BUCKET
    source_dir = pathlib.Path(source_dir)
    manifest_sha = _sha256_file(source_dir / SOURCE_REGISTER_MANIFEST)
    source_manifest_id = "catalog-" + manifest_sha[:16]
    tranches = tranche_keys(source_dir)
    records = {}
    for tranche in ("seen", "unseen"):
        root_dir = pathlib.Path(work_dir) / tranche
        record = build_register_root(
            source_dir, tranche, tranches[tranche], root_dir,
            source_manifest_id,
        )
        record["tranche"] = tranche
        record["filing_keys"] = len(tranches[tranche])
        record["uploaded"] = publish_mod.upload_dag_root(
            root_dir, bucket, token=token, provider=provider,
            prefix=ROOT_PREFIXES[tranche],
        )
        records[tranche] = record
    return records


def spanning_join_sample(seen_root, unseen_root, snapshot_ids, keys):
    """The spanning-join read over a drawn sample of filing keys:
    pin one snapshot id per DAG, compile the same views per DAG,
    union each relation, and join the bridge to cells on
    accession, CIK, and fiscal year. Returns the joined rows for
    the sample, one mapping per (key, risk class)."""
    from edgar_sec.infra.storage.dag.working import resolution, traversal

    specs = dag_specs.register_relation_specs()
    joined = {}
    for root, tranche in ((seen_root, "seen"), (unseen_root, "unseen")):
        chain = traversal.walk_lineage(
            root, snapshot_ids[tranche], read_only=True
        )
        import duckdb

        con = duckdb.connect()
        try:
            views = resolution.compile_virtual_views(
                con, specs, chain, root,
            )
            rows = con.execute(
                "SELECT b.accession, b.cik, b.fiscal_year, "
                "c.risk_class, c.state FROM "
                + views["accession_bridge"] + " b JOIN "
                + views["cells"] + " c ON c.cik = b.cik AND "
                "c.fiscal_year = b.fiscal_year"
            ).fetchall()
        finally:
            con.close()
        for accession, cik, fiscal_year, risk_class, state in rows:
            if (cik, fiscal_year) in keys:
                joined[(cik, fiscal_year, risk_class)] = {
                    "accession": accession,
                    "cik": cik,
                    "fiscal_year": fiscal_year,
                    "risk_class": risk_class,
                    "state": state,
                }
    return [joined[key] for key in sorted(joined)]
