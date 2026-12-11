"""The hit cache, SQL-engaged: cascade evaluation as SQL over
the shard set. Node relations materialize once per (operator,
child hashes, shard-set version) key and are reused on match.
The entry face mirrors families.hitcache.evaluate's contract.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from typing import Any

from derivative_user.engine.families import hitcache as famcache
from derivative_user.infra.stores.hitcache import HitCache

_SCHEMA = "hitcache_sql"

_HITS_VIEW = f"""
CREATE OR REPLACE VIEW {_SCHEMA}.hits AS
SELECT p.doc_id AS doc, s.leaf_id AS term, s.source AS source,
       s.snapshot_id AS snapshot_id,
       s.start_tok AS pos_start, s.end_tok AS pos_end,
       p.adsh AS adsh, p.cik AS cik, p.file_date AS file_date,
       p.form_doc AS form_doc, p.file_type AS file_type
FROM spans s
LEFT JOIN postings p
  ON p.leaf_id = s.leaf_id AND p.source = s.source
 AND p.snapshot_id = s.snapshot_id AND p.doc_id = s.doc_id
UNION ALL
SELECT p.doc_id, p.leaf_id, p.source, p.snapshot_id,
       NULL, NULL,
       p.adsh, p.cik, p.file_date, p.form_doc, p.file_type
FROM postings p
WHERE NOT EXISTS (
    SELECT 1 FROM spans s
    WHERE s.leaf_id = p.leaf_id AND s.source = p.source
      AND s.snapshot_id = p.snapshot_id AND s.doc_id = p.doc_id)
"""

_REGISTRY = f"""
CREATE TABLE IF NOT EXISTS {_SCHEMA}.nodes (
    node_table VARCHAR PRIMARY KEY,
    canon VARCHAR NOT NULL,
    operator VARCHAR NOT NULL,
    shardset_version VARCHAR NOT NULL,
    doc_count BIGINT NOT NULL
)
"""


def _lit(value: Any) -> str:
    """A SQL string literal for a register-face value: single
    quotes doubled, nothing else passes through unquoted."""
    return "'" + str(value).replace("'", "''") + "'"


def _con(cache: HitCache):
    """The store's own connection, by the package's standing
    private-access convention; node relations live in the
    cache database itself, beside the shard set they cache."""
    return cache._con


def _stream(result, batch_size: int = 4096):
    """Yield a DuckDB result's rows in bounded batches; the
    result is never read whole into memory."""
    while batch := result.fetchmany(batch_size):
        yield from batch


def _engage(con) -> None:
    create_schema = f"CREATE SCHEMA IF NOT EXISTS {_SCHEMA}"
    con.execute(create_schema)
    con.execute(_HITS_VIEW)
    con.execute(_REGISTRY)


def shardset_version(cache: HitCache, snapshot_id: str) -> str:
    """The shard set's version, read from the set's own face:
    sha256 over the snapshot's leaves registry rows and its
    universe cardinality."""
    con = _con(cache)
    rows_sql = (
        "SELECT leaf_id, source, hit_count, harvested_at FROM leaves "
        "WHERE snapshot_id = ? ORDER BY leaf_id, source"
    )
    universe_sql = "SELECT count(*) FROM universe WHERE snapshot_id = ?"
    universe_n = con.execute(universe_sql, [snapshot_id]).fetchone()[0]
    h = hashlib.sha256()
    h.update(f"snapshot={snapshot_id}|universe={universe_n}\n".encode())
    for row in _stream(con.execute(rows_sql, [snapshot_id])):
        h.update(repr(tuple(row)).encode())
        h.update(b"\n")
    return h.hexdigest()


def _filters_key(filters: Mapping[str, Any] | None) -> str:
    if not filters:
        return ""
    return json.dumps(dict(filters), sort_keys=True, default=str)


def _equality_clause(filters: Mapping[str, Any], alias: str, key: str) -> str:
    if key not in filters:
        return ""
    value = filters[key]
    if isinstance(value, (list, tuple, set)):
        options = sorted(str(v) for v in value)
        joined = ", ".join(_lit(v) for v in options)
        return f"{alias}.{key} IN ({joined})"
    return f"{alias}.{key} = {_lit(value)}"


def _filter_clauses(filters: Mapping[str, Any] | None, alias: str) -> str:
    """fetch_postings' predicate face, restated over the hits
    relation's posting columns: form_doc / file_type equality
    or IN, the inclusive file_date range."""
    if not filters:
        return ""
    clauses = (
        _equality_clause(filters, alias, "form_doc"),
        _equality_clause(filters, alias, "file_type"),
        (
            f"{alias}.file_date >= CAST({_lit(filters['file_date_min'])} AS DATE)"
            if "file_date_min" in filters
            else ""
        ),
        (
            f"{alias}.file_date <= CAST({_lit(filters['file_date_max'])} AS DATE)"
            if "file_date_max" in filters
            else ""
        ),
    )
    return "".join(f" AND {clause}" for clause in clauses if clause)


class _Ctx:
    def __init__(
        self,
        cache: HitCache,
        *,
        snapshot_id: str,
        resolved: dict[str, str],
        filters: Mapping[str, Any] | None,
        version: str,
    ) -> None:
        self.con = _con(cache)
        self.snapshot_id = snapshot_id
        self.resolved = resolved
        self.filters = filters
        self.filters_key = _filters_key(filters)
        self.version = version
        self.materialized = 0
        self.reused = 0

    def node_table(self, canon: str) -> str:
        digest = hashlib.sha256(f"{self.version}|{canon}".encode()).hexdigest()
        return f"n_{digest[:40]}"


def _canon(node: famcache.Node, ctx: _Ctx) -> str:
    if isinstance(node, famcache.Leaf):
        return f"leaf|{node.leaf_id}|{ctx.resolved[node.leaf_id]}|{ctx.filters_key}"
    if isinstance(node, famcache.And):
        return f"and|{_canon(node.left, ctx)}|{_canon(node.right, ctx)}"
    if isinstance(node, famcache.Or):
        return f"or|{_canon(node.left, ctx)}|{_canon(node.right, ctx)}"
    if isinstance(node, famcache.NotDiff):
        return f"notdiff|{_canon(node.left, ctx)}|{_canon(node.right, ctx)}"
    if isinstance(node, famcache.NotUniv):
        return f"notuniv|{_canon(node.operand, ctx)}"
    if isinstance(node, famcache.Near):
        return f"near:{node.width}|{_canon(node.left, ctx)}|{_canon(node.right, ctx)}"
    raise TypeError(f"unknown AST node: {node!r}")


def _node_sql(node: famcache.Node, ctx: _Ctx, tables: dict[int, str]) -> str:
    """The node's doc-relation SQL over its children's
    materialized relations (and, for leaves and NEAR, over
    the hits relation itself)."""
    if isinstance(node, famcache.Leaf):
        source = ctx.resolved[node.leaf_id]
        return (
            f"SELECT DISTINCT h.doc FROM {_SCHEMA}.hits h "
            f"WHERE h.term = {_lit(node.leaf_id)} "
            f"AND h.source = {_lit(source)} "
            f"AND h.snapshot_id = {_lit(ctx.snapshot_id)}"
            f"{_filter_clauses(ctx.filters, 'h')}"
        )
    if isinstance(node, famcache.And):
        left, right = tables[id(node.left)], tables[id(node.right)]
        return (
            f"SELECT l.doc FROM {_SCHEMA}.{left} l WHERE EXISTS "
            f"(SELECT 1 FROM {_SCHEMA}.{right} r WHERE r.doc = l.doc)"
        )
    if isinstance(node, famcache.Or):
        left, right = tables[id(node.left)], tables[id(node.right)]
        return (
            f"SELECT doc FROM {_SCHEMA}.{left} UNION SELECT doc FROM {_SCHEMA}.{right}"
        )
    if isinstance(node, famcache.NotDiff):
        left, right = tables[id(node.left)], tables[id(node.right)]
        return (
            f"SELECT l.doc FROM {_SCHEMA}.{left} l WHERE NOT EXISTS "
            f"(SELECT 1 FROM {_SCHEMA}.{right} r WHERE r.doc = l.doc)"
        )
    if isinstance(node, famcache.NotUniv):
        child = tables[id(node.operand)]
        return (
            f"SELECT u.doc_id AS doc FROM universe u "
            f"WHERE u.snapshot_id = {_lit(ctx.snapshot_id)} "
            f"AND NOT EXISTS (SELECT 1 FROM {_SCHEMA}.{child} c "
            f"WHERE c.doc = u.doc_id)"
        )
    if isinstance(node, famcache.Near):
        if not isinstance(node.left, famcache.Leaf) or not isinstance(
            node.right, famcache.Leaf
        ):
            raise TypeError("NEAR operands must be leaf references")
        left_src = ctx.resolved[node.left.leaf_id]
        right_src = ctx.resolved[node.right.leaf_id]
        # fetch_spans carries no filters in the contract face;
        # the band join reads the positioned rows unfiltered,
        # exactly as families.hitcache's NEAR leg does.
        return (
            f"SELECT DISTINCT a.doc FROM {_SCHEMA}.hits a "
            f"JOIN {_SCHEMA}.hits b "
            f"ON b.doc = a.doc "
            f"AND b.term = {_lit(node.right.leaf_id)} "
            f"AND b.source = {_lit(right_src)} "
            f"AND b.snapshot_id = {_lit(ctx.snapshot_id)} "
            f"AND a.pos_start IS NOT NULL AND b.pos_start IS NOT NULL "
            f"AND greatest(0, greatest(a.pos_start, b.pos_start) "
            f"- least(a.pos_end, b.pos_end)) <= {int(node.width)} "
            f"WHERE a.term = {_lit(node.left.leaf_id)} "
            f"AND a.source = {_lit(left_src)} "
            f"AND a.snapshot_id = {_lit(ctx.snapshot_id)}"
        )
    raise TypeError(f"unknown AST node: {node!r}")


def _materialize(node: famcache.Node, ctx: _Ctx) -> str:
    """Materialize the node's doc relation under its key, or reuse
    the standing relation when the key already stands; children
    materialize first (post-order), so a shared subtree computes once."""
    tables: dict[int, str] = {}

    def walk(current: famcache.Node) -> str:
        if isinstance(current, (famcache.And, famcache.Or, famcache.NotDiff)):
            tables[id(current.left)] = walk(current.left)
            tables[id(current.right)] = walk(current.right)
        elif isinstance(current, famcache.NotUniv):
            tables[id(current.operand)] = walk(current.operand)
        canon = _canon(current, ctx)
        table = ctx.node_table(canon)
        lookup = f"SELECT doc_count FROM {_SCHEMA}.nodes WHERE node_table = ?"
        row = ctx.con.execute(lookup, [table]).fetchone()
        if row:
            ctx.reused += 1
            return table
        sql = _node_sql(current, ctx, tables)
        create = f"CREATE TABLE {_SCHEMA}.{table} AS {sql}"
        ctx.con.execute(create)
        count_sql = f"SELECT count(*) FROM {_SCHEMA}.{table}"
        count = ctx.con.execute(count_sql).fetchone()[0]
        operator = type(current).__name__.lower()
        insert = f"INSERT INTO {_SCHEMA}.nodes VALUES (?, ?, ?, ?, ?)"
        ctx.con.execute(
            insert,
            [table, canon, operator, ctx.version, int(count)],
        )
        ctx.materialized += 1
        return table

    return walk(node)


def evaluate_with_stats(
    cache: HitCache,
    expression_or_ast: str | famcache.Node,
    *,
    source: str,
    snapshot_id: str,
    filters: Mapping[str, Any] | None = None,
) -> tuple[famcache.EvalResult, dict[str, int]]:
    """evaluate() with its node census: (result,
    {materialized, reused}) for the call. The census is the
    engagement's own face; the result is the contract face."""
    ast = (
        famcache.parse(expression_or_ast)
        if isinstance(expression_or_ast, str)
        else expression_or_ast
    )
    mix = isinstance(ast, famcache.Mix)
    root = ast.root if mix else ast
    leaf_ids = famcache._leaves_of(root)

    # Provenance: resolve each leaf's source before any fetch —
    # families.hitcache.evaluate's own resolution, unchanged.
    resolved: dict[str, str] = {}
    if mix:
        for leaf_id in leaf_ids:
            sources = cache.registered_sources(leaf_id, snapshot_id)
            if len(sources) > 1:
                raise famcache.AmbiguityError(
                    f"leaf {leaf_id!r} is registered under both sources "
                    f"{sources}; a MIX expression cannot resolve it"
                )
            if sources:
                resolved[leaf_id] = sources[0]
    else:
        registered: set[str] = set()
        for leaf_id in leaf_ids:
            registered.update(cache.registered_sources(leaf_id, snapshot_id))
        if len(registered) > 1:
            raise famcache.ProvenanceError(
                f"expression leaves span sources {sorted(registered)} "
                "but the expression does not state MIX"
            )
        for leaf_id in leaf_ids:
            resolved[leaf_id] = source

    # NEAR over an EFTS-sourced operand is refused, never degraded.
    for near in famcache._near_nodes(root):
        for operand in (near.left, near.right):
            if isinstance(operand, famcache.Leaf) and (
                resolved.get(operand.leaf_id) == "efts"
            ):
                raise famcache.NearRefusedError(
                    f"NEAR operand {operand.leaf_id!r} is EFTS-sourced; "
                    "EFTS postings carry no positions"
                )

    missing = tuple(
        leaf_id
        for leaf_id in leaf_ids
        if leaf_id not in resolved
        or cache.leaf_status(leaf_id, resolved[leaf_id], snapshot_id) is None
    )
    result_source = "mix" if mix else source
    if missing:
        return (
            famcache.EvalResult(documents=None, missing=missing, source=result_source),
            {"materialized": 0, "reused": 0},
        )

    con = _con(cache)
    _engage(con)
    version = shardset_version(cache, snapshot_id)
    ctx = _Ctx(
        cache,
        snapshot_id=snapshot_id,
        resolved=resolved,
        filters=filters,
        version=version,
    )
    root_table = _materialize(root, ctx)
    select_docs = f"SELECT doc FROM {_SCHEMA}.{root_table}"
    documents = frozenset(str(row[0]) for row in _stream(con.execute(select_docs)))
    return (
        famcache.EvalResult(documents=documents, missing=(), source=result_source),
        {"materialized": ctx.materialized, "reused": ctx.reused},
    )


def evaluate(
    cache: HitCache,
    expression_or_ast: str | famcache.Node,
    *,
    source: str,
    snapshot_id: str,
    filters: Mapping[str, Any] | None = None,
) -> famcache.EvalResult:
    """Evaluate an expression over the cache as SQL over the
    shard set; mirrors families.hitcache.evaluate's contract
    at document grain. Any miss: documents=None."""
    result, _stats = evaluate_with_stats(
        cache,
        expression_or_ast,
        source=source,
        snapshot_id=snapshot_id,
        filters=filters,
    )
    return result
