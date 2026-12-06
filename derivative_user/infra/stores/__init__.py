"""stores: document stores in the snapshot DAG form.

Stored fixtures live as content-addressed DAG nodes; each publish
is one immutable node, CAS-guarded on a branch tip pointer. One
catalog loader is the single reader, and full reads are chunked
iterators — there is no whole-store read API.
"""
