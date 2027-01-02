"""Controls for the mining loop engine's stage tools."""
import json
import pathlib
import tempfile

from classifier.querytree import __main__ as engine_main
from classifier.querytree import iterate as iterate_mod
from classifier.querytree import mine as mine_mod
from classifier.querytree import price as price_mod
from classifier.querytree import screen as screen_mod
from classifier.querytree import dbread
from classifier.querytree import dbstate
from classifier.querytree.db import Writer
from classifier.querytree.store import node_hash


def _entries(store, chain):
    return list(dbread.stream_entries(store, chain))


def _nodes(store):
    return [e["node"] for e in _entries(store, "nodes")]


# One init per session builds the template store; _store hands
# each test a private directory copy of it.
from classifier.tests.querytree_preload import _store  # noqa: F401


def _seed_node(**over):
    node = {"form_id": "x", "risk_class": "ir", "state_claim": "ACTIVE_YE",
            "era_branches": ["fas133"], "bound": True,
            "legs": [{"kind": "between", "between": ["a", "b"],
                      "between_width": 10}],
            "negations": [], "or_series": []}
    node.update(over)
    return node


def test_width_outside_attestation_is_the_defect():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        vocab = screen_mod.load_vocabularies(store)
        fresh = _seed_node(legs=[{"kind": "between", "between": ["a", "b"],
                                  "between_width": 12}])
        assert screen_mod.compile_check(fresh, vocab)
        near = _seed_node(legs=[{"kind": "near_chain", "near_chain": ["a"],
                                 "near_widths": [7]}])
        assert screen_mod.compile_check(near, vocab)


def test_local_window_scope_compiles():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        vocab = screen_mod.load_vocabularies(store)
        node = _seed_node(negations=[{"legs": [], "or_series": [],
                                      "scope": "local_window"}])
        assert screen_mod.compile_check(node, vocab) == []
        bad = _seed_node(negations=[{"legs": [], "or_series": [],
                                     "scope": "document"}])
        assert screen_mod.compile_check(bad, vocab)


def test_fire_legs_report_every_kind():
    node = _seed_node(legs=[
        {"kind": "phrase", "phrase": "interest rate swaps"},
        {"kind": "between", "between": ["a", "b"], "between_width": 10},
        {"kind": "near_chain", "near_chain": ["a"], "near_widths": [20]},
    ])
    outcomes = screen_mod.fire_legs(node, "We hold interest rate swaps.")
    assert outcomes[0]["outcome"] == "in-sentence"
    assert outcomes[1]["outcome"] == "not-evaluated"
    assert outcomes[2]["outcome"] == "not-evaluated"


def test_writer_lock_released_on_exception():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        try:
            with Writer(store) as writer:
                writer.append("candidates", {"x": 1})
                raise RuntimeError("boom")
        except RuntimeError:
            pass
        with Writer(store):
            pass


def test_round_rejects_equal_identities():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        config = dbstate.get_config(store)
        config["verifier"] = config["producer"]
        try:
            iterate_mod.run_round(store, config)
        except ValueError:
            return
        raise AssertionError("equal identities accepted")


def test_round_disposition_and_execution_form():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        config = dbstate.get_config(store)
        record = iterate_mod.run_round(store, config)
        assert record["execution"] == "in-process serial"
        assert record["mode"] == "in-process serial"
        assert record["invalid"] == 0
        assert record["disposition"] == "completed"


def test_scan_convicts_a_dict_carried_inventory():
    from classifier.querytree import inputs_check

    with tempfile.TemporaryDirectory() as td:
        pkg = pathlib.Path(td)
        (pkg / "inputs.json").write_text(json.dumps({
            "seed_bundled": [], "derived_at_intake": [],
            "store_state": [], "manifest": [], "intake": [],
            "shared_machinery": [], "declared_string_exceptions": []}))
        (pkg / "planted.py").write_text(
            "X = {'a': 'interest rate swaps', 'b': 'foreign currency "
            "forwards', 'c': 'credit default swaps', 'd': 'commodity "
            "price contracts', 'e': 'equity index futures', "
            "'f': 'basis swap agreements'}\n")
        problems = inputs_check.scan_word_lists(pkg)
        assert any("dict phrase inventory" in p for p in problems)


def test_flock_lock_released_on_sigkill():
    # Event-driven, no real sleep: the parent kills the holder and
    # proves the lock is released by acquiring it.
    import subprocess
    import sys

    from classifier.querytree.db import Writer

    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        with Writer(store):
            try:
                Writer(store)
                raise AssertionError("a held flock must refuse")
            except SystemExit:
                pass
        holder = subprocess.Popen(
            [sys.executable, "-c",
             "import sys; sys.path.insert(0, '.');"
             "from classifier.querytree.db import Writer;"
             f"w = Writer({str(store)!r});"
             "print('held', flush=True); sys.stdin.read()"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True,
            cwd=str(pathlib.Path(__file__).resolve().parents[2]))
        try:
            assert holder.stdout.readline().strip() == "held"
            holder.kill()
            holder.wait()
            with Writer(store):
                pass
        finally:
            if holder.poll() is None:
                holder.kill()


def test_barrier_writers_exactly_one_acquires():
    # Event-driven, no busy-wait: the parent collects the racers'
    # outcomes over their stdout pipes, then releases the winner.
    import selectors
    import subprocess
    import sys

    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        root = str(pathlib.Path(__file__).resolve().parents[2])
        helper = pathlib.Path(td) / "racer.py"
        helper.write_text(
            "import sys\n"
            "sys.path.insert(0, '.')\n"
            "from classifier.querytree.db import Writer\n"
            "sys.stdin.readline()\n"
            "try:\n"
            f"    w = Writer({str(store)!r})\n"
            "    print('won', flush=True)\n"
            "    sys.stdin.readline()\n"
            "except SystemExit:\n"
            "    print('lost', flush=True)\n")
        procs = [subprocess.Popen(
            [sys.executable, str(helper)], cwd=root,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True) for _ in range(8)]
        try:
            for p in procs:
                p.stdin.write("go\n")
                p.stdin.flush()
            sel = selectors.DefaultSelector()
            for p in procs:
                sel.register(p.stdout, selectors.EVENT_READ, p)
            outcomes = []
            while len(outcomes) < 8:
                for key, _mask in sel.select():
                    line = key.fileobj.readline()
                    if line:
                        outcomes.append(line.strip())
                        sel.unregister(key.fileobj)
            assert outcomes.count("won") == 1
            assert outcomes.count("lost") == 7
        finally:
            for p in procs:
                if p.poll() is None:
                    p.kill()
            for p in procs:
                p.wait()
        from classifier.querytree.dbread import verify_store
        assert "tears" not in verify_store(store)


def test_stale_lock_file_content_is_ignored():
    import os

    from classifier.querytree.db import Writer

    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        (store / ".writer.lock").write_text(f"{os.getpid()}\n")
        with Writer(store):
            pass


def test_debt_excludes_pair_records():
    from classifier.querytree import iterate as iterate_mod
    from classifier.querytree.db import Writer

    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        before = iterate_mod._debt(store)
        with Writer(store) as writer:
            writer.append("frontier", {
                "kind": "pair", "state": "FRONTIER",
                "pair_id": "x", "anchor": "a", "form": "f",
                "width": 3, "hits": 1, "spread": 1, "variants": []})
        assert iterate_mod._debt(store) == before


def test_mine_refuses_operator_held():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        dbstate.set_hold(store, "operator test hold")
        assert mine_mod.mine(store, "unused")["state"] == "refused-held"


def test_default_init_identical_on_any_tree():
    import os

    from classifier.querytree import __main__ as main_mod

    with tempfile.TemporaryDirectory() as td:
        a = pathlib.Path(td) / "a"
        b = pathlib.Path(td) / "b"
        empty = pathlib.Path(td) / "empty"
        empty.mkdir()
        cwd = os.getcwd()
        try:
            os.chdir(empty)
            main_mod.init(a, "v", "p")
            os.chdir(pathlib.Path(__file__).resolve().parents[2])
            main_mod.init(b, "v", "p")
        finally:
            os.chdir(cwd)
        assert sorted(p.name for p in a.iterdir()) == \
            sorted(p.name for p in b.iterdir())
        exports, configs = [], []
        for store in (a, b):
            out = pathlib.Path(td) / f"export-{store.name}"
            dbread.export_store(store, out)
            exports.append({p.name: p.read_bytes()
                            for p in sorted(out.iterdir())})
            configs.append(dbstate.get_config(store))
        assert exports[0] == exports[1] and configs[0] == configs[1]


def test_config_mode_label_is_honest():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        config = dbstate.get_config(store)
        assert config["mode"] == "in-process serial"


