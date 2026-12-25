"""stores: document stores in snapshot DAG form.
Fixtures live as content-addressed DAG nodes; each publish is one
immutable node, CAS-guarded on a branch tip pointer. A single
catalog loader reads, and full reads are chunked iterators only.
"""
