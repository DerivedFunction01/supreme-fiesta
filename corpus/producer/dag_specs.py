"""The DAG relation declarations this package designs around: the
catalog's relations, the register's six relations, and the hit
relation, in plain data first and as the package's RelationSpec
objects on request."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RelationDeclaration:
    """One relation's declaration in plain data: the fields, the
    primary key, the merge strategy, the sort order, the declared
    index keys, and the schema version its nodes record."""

    name: str
    fields: tuple
    primary_key: tuple
    merge_strategy: str
    sort_order: tuple
    index_keys: tuple = ()
    schema_version: str = "1.0.0"


CATALOG_RELATIONS = (
    RelationDeclaration(
        name="filing_targets",
        fields=(),
        primary_key=("occurrence_id",),
        merge_strategy="append",
        sort_order=("source_cik", "filing_date", "accession",
                    "primary_document"),
        index_keys=("accession",),
        schema_version="1.2.0",
    ),
    RelationDeclaration(
        name="company_profiles",
        fields=(),
        primary_key=("cik",),
        merge_strategy="upsert",
        sort_order=("cik",),
        schema_version="1.0.0",
    ),
)
"""The catalog's standing declarations, recorded as the contract the
intake reads against. Their field sets are the package's own schemas
(TARGET_SCHEMA and PROFILE_SCHEMA in the package's filing catalog
domain module), so the plain form carries no field list of its own;
the RelationSpec objects come from the package, below."""

REGISTER_RELATIONS = (
    RelationDeclaration(
        name="filings",
        fields=(("accession", "string"), ("cik", "string"),
                ("fiscal_year", "int64"), ("form", "string"),
                ("file_date", "string"), ("period_of_report", "string")),
        primary_key=("accession",),
        merge_strategy="upsert",
        sort_order=("accession",),
    ),
    RelationDeclaration(
        name="accession_bridge",
        fields=(("accession", "string"), ("cik", "string"),
                ("fiscal_year", "int64")),
        primary_key=("accession",),
        merge_strategy="upsert",
        sort_order=("accession",),
    ),
    RelationDeclaration(
        name="cells",
        fields=(("cik", "string"), ("fiscal_year", "int64"),
                ("risk_class", "string")),
        primary_key=("cik", "fiscal_year", "risk_class"),
        merge_strategy="upsert",
        sort_order=("cik", "fiscal_year", "risk_class"),
    ),
    RelationDeclaration(
        name="flags",
        fields=(("cik", "string"), ("fiscal_year", "int64"),
                ("risk_class", "string")),
        primary_key=("cik", "fiscal_year", "risk_class"),
        merge_strategy="upsert",
        sort_order=("cik", "fiscal_year", "risk_class"),
    ),
    RelationDeclaration(
        name="gen_records",
        fields=(("accession", "string"), ("cik", "string"),
                ("fiscal_year", "int64"), ("risk_class", "string")),
        primary_key=("cik", "fiscal_year", "risk_class", "accession"),
        merge_strategy="append",
        sort_order=("cik", "fiscal_year", "risk_class", "accession"),
    ),
    RelationDeclaration(
        name="split",
        fields=(("accession", "string"), ("cik", "string"),
                ("fiscal_year", "int64"), ("tranche", "string")),
        primary_key=("accession",),
        merge_strategy="upsert",
        sort_order=("accession",),
    ),
)
"""The register's six relations. filings upserts on the filing key
(accession); accession_bridge upserts on accession, the join bridge
carrying accession, CIK, and fiscal year; cells and flags upsert on
the cell key (cik, fiscal_year, risk_class); gen_records appends;
split upserts on the filing key and is the tranche discriminator the
migration's partition rule reads. Fields beyond the key and join
fields are the migration's data mapping, executed on these
declarations."""

HIT_RELATION = RelationDeclaration(
    name="hits",
    fields=(("filing_key", "string"), ("accession", "string"),
            ("cik", "string"), ("fiscal_year", "int64"),
            ("sentence_index", "int64"), ("entry_id", "string"),
            ("token_positions", "list<int64>"),
            ("slot_assignments", "list<string>")),
    primary_key=("filing_key", "sentence_index", "entry_id"),
    merge_strategy="upsert",
    sort_order=("filing_key", "sentence_index", "entry_id"),
    index_keys=("filing_key",),
)
"""The hit relation: per document and per sentence, the list entries
that hit (entry_id), their token positions, and their slot
assignments. The filing key is a declared index key, so keyed mining
scans route through its key-index relation and part key ranges prune
before any read."""

COVERAGE_RELATION = RelationDeclaration(
    name="coverage",
    fields=(("filing_key", "string"), ("accession", "string"),
            ("cik", "string"), ("fiscal_year", "int64"),
            ("fully_read", "bool"), ("sentence_count", "int64")),
    primary_key=("filing_key",),
    merge_strategy="upsert",
    sort_order=("filing_key",),
    index_keys=("filing_key",),
)
"""Per-document scan coverage: one row per scanned filing,
including zero-hit filings, recording full-read certification
and sentence count."""


def _arrow_type(name):
    import pyarrow as pa

    simple = {"string": pa.string(), "int64": pa.int64(),
              "bool": pa.bool_()}
    if name in simple:
        return simple[name]
    if name.startswith("list<") and name.endswith(">"):
        return pa.list_(_arrow_type(name[5:-1]))
    raise ValueError("undeclared arrow type in a relation declaration: "
                     + name)


def _spec_module():
    try:
        from edgar_sec.infra.storage.dag.spec import RelationSpec
    except ImportError as exc:
        raise RuntimeError(
            "DAG relation specs require the published dependency "
            "(the pin stands in pyproject.toml)"
        ) from exc
    return RelationSpec


def relation_spec(declaration):
    """One declaration as the package's RelationSpec object."""
    import pyarrow as pa

    RelationSpec = _spec_module()
    schema = pa.schema(
        [(name, _arrow_type(kind)) for name, kind in declaration.fields]
    )
    return RelationSpec(
        name=declaration.name,
        schema=schema,
        primary_key=tuple(declaration.primary_key),
        merge_strategy=declaration.merge_strategy,
        sort_order=tuple(declaration.sort_order),
        index_keys=tuple(declaration.index_keys),
    )


def register_relation_specs():
    """The register's six RelationSpec objects, in declared order."""
    return tuple(relation_spec(d) for d in REGISTER_RELATIONS)


def hit_relation_spec():
    """The hit relation's RelationSpec object."""
    return relation_spec(HIT_RELATION)


def coverage_relation_spec():
    """The coverage relation's RelationSpec object."""
    return relation_spec(COVERAGE_RELATION)


def catalog_relation_specs():
    """The catalog's RelationSpec objects, from the package's own
    leaf module: the standing declarations the producer designs
    around, returned as they stand, never redeclared here."""
    try:
        from edgar_sec.pipelines.filing_catalog.specs import (
            CATALOG_RELATION_SPECS,
        )
    except ImportError as exc:
        raise RuntimeError(
            "catalog relation specs require the published dependency "
            "(the pin stands in pyproject.toml)"
        ) from exc
    return CATALOG_RELATION_SPECS
