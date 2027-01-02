"""Store-form controls: the fresh DuckDB database, built from zero
over the sources of record. Its surviving behaviors are build from
sources, append atomicity, and latest-state correctness."""
import pathlib
import tempfile

from classifier.tests.test_querytree import _store


def test_append_batch_is_atomic_and_hashes_verify():
    from classifier.querytree import db
    from classifier.querytree import dbread

    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        with db.Writer(store) as writer:
            writer.append_many("rounds", [{"round": 1, "x": 1},
                                          {"round": 2, "x": 2}])
        assert dbread.chain_count(store, "rounds") == 2
        try:
            with db.Writer(store) as writer:
                writer.append_many("rounds", [{"round": 3, "x": 3},
                                              {"round": 4, "x": object()}])
            raise AssertionError("unflattenable batch accepted")
        except TypeError:
            pass
        assert dbread.chain_count(store, "rounds") == 2
        rounds = [e["node"] for e in dbread.stream_entries(store, "rounds")]
        assert rounds == [{"round": 1, "x": 1}, {"round": 2, "x": 2}]
        verified = dbread.verify_hashes(store)
        assert "tears" not in verified
        assert verified["rounds"] == 2


def test_hash_verification_convicts_a_tampered_field_on_demand():
    from classifier.querytree import db
    from classifier.querytree import dbread

    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        with db.Writer(store) as writer:
            writer.append("rounds", {"round": 1, "x": 1})
            writer.append("rounds", {"round": 2, "x": 2})
        conn = db.connect(store)
        try:
            conn.execute(
                "UPDATE fields SET vtext='99' WHERE chain='rounds'"
                " AND seq=1 AND name='x'")
        finally:
            conn.close()
        tears = dbread.verify_hashes(store)["tears"]
        assert tears["rounds"] == {"tear_at": 1, "prefix": 1}
        counts = dbread.verify_store(store)
        assert counts["rounds"] == 2


def test_export_replay_byte_identical_across_stores():
    from classifier.querytree import dbread
    from classifier.querytree import dbstate
    from classifier.querytree import iterate as iterate_mod

    outs = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as td:
            store = _store(td)
            config = dbstate.get_config(store)
            iterate_mod.run_round(store, config)
            out = pathlib.Path(td) / "export"
            dbread.export_store(store, out)
            outs.append({p.name: p.read_bytes()
                         for p in sorted(out.iterdir())})
    assert outs[0] == outs[1]
