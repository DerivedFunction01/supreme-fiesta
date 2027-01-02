"""Fixture controls for Step 2: tag partition and the reversible
Option C view at pool formation and claim evaluation. Fixtures are
fictional and minimal."""

from classifier.querytree import cells as cells_mod
from classifier.querytree import pool as pool_mod
from corpus.consumer import pool as consumer_pool

USE_SENT = "The guild entered into harbor swaps in 2020."
NOISE_SENT = "For further information see note 12 on harbor swaps."
NON_USE_SENT = "The guild had no derivative instruments outstanding."
ZERO_SENT = "The aggregate notional amount of harbor swaps was 0."

USE_NODE = {
    "form_id": "fx-pool-use",
    "risk_class": "fx",
    "state_claim": "ACTIVE_YE",
    "legs": [{"kind": "phrase", "phrase": "harbor swaps"}],
}
USE_NODE_WITH_EXCL = {
    "form_id": "fx-pool-use-excl",
    "risk_class": "fx",
    "state_claim": "ACTIVE_YE",
    "legs": [{"kind": "phrase", "phrase": "harbor swaps"}],
    "exclude_boilerplate": ["cross_reference_pointer"],
}
NON_USE_NODE = {
    "form_id": "fx-pool-none",
    "risk_class": "fx",
    "state_claim": "EXPLICIT_NONE",
    "legs": [{"kind": "phrase", "phrase": "no derivative instruments outstanding"}],
}


class _Context:
    def __init__(self, bodies):
        self._bodies = bodies
        self.claim_cache = {}
        self.evaluations = 0

    def cell_view(self, cell):
        return {"bodies": self._bodies, "gold_docs": set()}


def test_noise_sentence_fires_nothing_under_partition():
    doc = "noise-only"
    pool = pool_mod.build_pool([NOISE_SENT])
    assert pool[0]["partition"] == "noise"
    assert "cross_reference_pointer" in pool[0]["boilerplate"]
    svc = cells_mod.ClaimService(_Context({doc: NOISE_SENT}), ("fx", "e1"))
    fired, hits = svc.evaluate_partitioned(USE_NODE, doc, pool=pool)
    assert fired is False
    assert hits == {"use": []}


def test_non_use_asserts_from_its_partition_not_use():
    doc = "none-doc"
    pool = pool_mod.build_pool([NON_USE_SENT])
    assert pool[0]["partition"] == "non_use"
    assert "non_use_statement" in pool[0]["boilerplate"]
    svc = cells_mod.ClaimService(_Context({doc: NON_USE_SENT}), ("fx", "e1"))
    use_fired, use_hits = svc.evaluate_partitioned(USE_NODE, doc, pool=pool)
    none_fired, none_hits = svc.evaluate_partitioned(
        NON_USE_NODE, doc, pool=pool)
    assert use_fired is False
    assert use_hits == {"use": []}
    assert none_fired is True
    assert none_hits == {"non_use": [0]}


def test_zero_sentence_isolated_from_use_partition():
    doc = "zero-doc"
    pool = pool_mod.build_pool([ZERO_SENT])
    assert pool[0]["partition"] == "zero"
    svc = cells_mod.ClaimService(_Context({doc: ZERO_SENT}), ("fx", "e1"))
    fired, hits = svc.evaluate_partitioned(USE_NODE, doc, pool=pool)
    assert fired is False
    assert hits == {"use": []}


def test_substantive_sentence_untouched_under_both_forms():
    doc = "use-doc"
    stmts = [NOISE_SENT, USE_SENT, NON_USE_SENT, ZERO_SENT]
    pool = pool_mod.build_pool(
        stmts, excluded_families={"cross_reference_pointer"})
    acct = pool_mod.partition_accounting(pool)
    assert acct["total"] == 4
    assert acct["excluded"] == 1
    assert acct["excluded_by_family"] == {"cross_reference_pointer": 1}
    assert acct["base_by_partition"] == {
        "use": 1, "non_use": 1, "zero": 1, "noise": 1}
    assert acct["view_by_partition"] == {
        "use": 1, "non_use": 1, "zero": 1, "noise": 0}
    svc = cells_mod.ClaimService(
        _Context({doc: " ".join(stmts)}), ("fx", "e1"))
    fired_part, hits_part = svc.evaluate_partitioned(
        USE_NODE, doc, pool=pool, excluded_families=())
    fired_optc, hits_optc = svc.evaluate_partitioned(
        USE_NODE, doc, pool=pool)
    assert fired_part is True and hits_part == {"use": [1]}
    assert fired_optc is True and hits_optc == {"use": [1]}


def test_option_c_view_is_reversible_and_protects_non_use():
    stmts = [NOISE_SENT, USE_SENT, NON_USE_SENT]
    pool = pool_mod.build_pool(
        stmts,
        excluded_families={"cross_reference_pointer", "non_use_statement"})
    # Option C view drops noise family, retains non_use_statement and base.
    assert len(pool) == 3
    view = pool_mod.view_pool(pool)
    assert [e["index"] for e in view] == [1, 2]
    # Reversing restores all 3 sentences without mutating the base.
    restored = pool_mod.view_pool(pool, excluded_families=())
    assert [e["index"] for e in restored] == [0, 1, 2]


def test_in_tree_exclude_boilerplate_applied_at_decision_time():
    entry = {"index": 0, "text": NOISE_SENT,
             "boilerplate": ["cross_reference_pointer"],
             "reasons": [], "partition": "use", "section": None,
             "excluded_by": []}
    assert pool_mod.sentence_excluded_for_node(
        entry, USE_NODE_WITH_EXCL) is True
    assert pool_mod.sentence_excluded_for_node(entry, USE_NODE) is False
    svc = cells_mod.ClaimService(_Context({"d": NOISE_SENT}), ("fx", "e1"))
    fired, _hits = svc.evaluate_partitioned(
        USE_NODE_WITH_EXCL, "d", pool=[entry])
    assert fired is False


def test_partition_face_accounting():
    bodies = {"u": USE_SENT, "n": NON_USE_SENT, "z": ZERO_SENT}
    pools = {d: pool_mod.build_pool([t]) for d, t in bodies.items()}
    svc = cells_mod.ClaimService(_Context(bodies), ("fx", "e1"))
    face = svc.partition_face_of(
        [USE_NODE, NON_USE_NODE], pools_by_doc=pools)
    assert face["claimed"] == 2
    assert face["by_partition"] == {"use": 1, "non_use": 1, "zero": 0, "noise": 0}


def test_consumer_pool_forms_reversible_view():
    pool = consumer_pool.form_document_pool(
        [NOISE_SENT.split(), USE_SENT.split()],
        excluded_families={"cross_reference_pointer"})
    acct = consumer_pool.document_pool_accounting(pool)
    assert acct["total"] == 2
    assert acct["excluded"] == 1
    assert len(consumer_pool.view_document_pool(pool)) == 1
    assert len(consumer_pool.view_document_pool(
        pool, excluded_families=())) == 2
