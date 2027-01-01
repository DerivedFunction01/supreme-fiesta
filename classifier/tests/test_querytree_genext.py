"""Generator-extension controls: scope, variants, and the
measure and price faces."""
import json
import pathlib
import tempfile

from classifier.tests.test_querytree import _nodes, _store

from classifier.querytree import dbstate


def test_scope_pair_prices_differently_on_a_planted_fixture():
    from classifier.querytree import screen as screen_mod
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        vocab = screen_mod.load_vocabularies(store)
        sentence = ("interest rate swaps are used by the company "
                    "in its ordinary operations across many "
                    "different markets and never hedges anything")
        base = {"form_id": "x", "bound": True, "risk_class": "ir",
                "state_claim": "ACTIVE_YE",
                "era_branches": ["fas161"],
                "legs": [{"kind": "phrase",
                          "phrase": "interest rate swaps"}],
                "negations": [{"legs": [{"kind": "phrase",
                                         "phrase": "never hedges"}],
                               "or_series": [], "scope": "sentence"}]}
        far = dict(base, negations=[{"legs": [{"kind": "phrase",
                                              "phrase": "never hedges"}],
                                     "or_series": [],
                                     "scope": "local_window",
                                     "width": 3}])
        a = screen_mod.screen([base], [sentence], vocab)[0]
        b = screen_mod.screen([far], [sentence], vocab)[0]
        assert a["vetoed"] == [True]
        assert b["vetoed"] == [False]


def test_section_scope_is_not_generated():
    from classifier.querytree import expand as expand_mod
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        ctx = expand_mod.context(store)
        for node in _nodes(store):
            if not node.get("bound"):
                continue
            before = [n.get("scope")
                      for n in node.get("negations") or []]
            for prop, cand in expand_mod.variants(node, ctx):
                if prop != "negation_scope":
                    continue
                after = [n.get("scope")
                         for n in cand.get("negations") or []]
                changed = [s for s, b in zip(after, before) if s != b]
                assert all(s in ("sentence", "local_window")
                           for s in changed)


def test_ceiling_carries_beam_pruning_and_anti_narrowing():
    from classifier.querytree import ceiling as ceiling_mod
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)

        def face(nodes):
            return {"precision": 0.5, "recall": 0.5, "tp": 1,
                    "claimed": 2, "gold_positive": 2}
        result = ceiling_mod.greedy_ceiling(
            store, "ir|fas161", face, 50, beam=2)
        assert result["beam"] == 2
        assert result["pruned_by_bound"] == 0
        assert "anti_narrowing_forced" in result


def test_ceiling_beam_is_an_operator_budget():
    from classifier.querytree.dbstate import read_budgets, set_budget
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        assert read_budgets(store)["ceiling_beam"] == 1
        set_budget(store, "ceiling_beam", 3)
        assert read_budgets(store)["ceiling_beam"] == 3


if __name__ == "__main__":
    test_scope_pair_prices_differently_on_a_planted_fixture()
    test_section_scope_is_not_generated()
    test_ceiling_carries_beam_pruning_and_anti_narrowing()
    test_ceiling_beam_is_an_operator_budget()
