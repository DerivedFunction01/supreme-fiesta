"""Parity controls for the querytree Step 5 remainder lane. Expected
values were recorded from the base implementation; fixtures are
fictional and minimal."""
import pathlib
import tempfile

from classifier.tests.querytree_preload import _store
from classifier.querytree.store import node_hash
from classifier.querytree import pairs as pairs_mod
from classifier.querytree import patterns as patterns_mod
from classifier.querytree.db import Writer

WIDTHS = {3, 4, 5, 6, 8, 10, 16, 18, 20}
NODE = {"form_id": "fx_t", "class": "fx",
        "legs": [{"kind": "phrase", "phrase": "velvet harbor"}]}
NODE_RC = {"form_id": "fx_r", "risk_class": "fxr",
           "legs": [{"kind": "phrase", "phrase": "copper meadow"}]}
EMPTY_ANCHOR_NODE = {"form_id": "fx_e", "class": "fx",
                     "legs": [{"kind": "phrase", "phrase": ""}]}
NO_LEG_NODE = {"form_id": "fx_n", "class": "fx", "legs": []}

ROWS = [
    {"doc": 0, "text": "The company entered into interest rate "
                       "swaps and foreign currency forwards."},
    {"doc": 1, "text": "Credit default swaps were not designated "
                       "as hedges during the period."},
    {"doc": 2, "text": "The company used interest rate swaps and "
                       "credit default swaps to manage risk."},
]


CASES = [
    ('full', "we periodically enter into forward velvet harbor contracts", NODE, {"foreign"}, WIDTHS, {},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:3d74a9f252',
      'granularity': 'sentence',
      'legs': [{'kind': 'token', 'token': 'periodically'},
               {'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'velvet harbor contracts'}],
      'measured_widths': [0, 1],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'modality', 'text': 'periodically'},
                            {'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'velvet harbor contracts'}]},
      'pattern_widths': [3, 3]}),
    ('modality_absent', "we enter into forward velvet harbor contracts", NODE, set(), WIDTHS, {},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:24c48dd4ef',
      'granularity': 'sentence',
      'legs': [{'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'velvet harbor contracts'}],
      'measured_widths': [1],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'velvet harbor contracts'}]},
      'pattern_widths': [3]}),
    ('rightmost_verb', "we use and use velvet harbor contracts", NODE, set(), WIDTHS, {},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:95eb946cc3',
      'granularity': 'sentence',
      'legs': [{'kind': 'phrase', 'phrase': 'use'},
               {'kind': 'phrase', 'phrase': 'velvet harbor contracts'}],
      'measured_widths': [0],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'verb', 'text': 'use'},
                            {'slot': 'core', 'text': 'velvet harbor contracts'}]},
      'pattern_widths': [3]}),
    ('longer_verb_wins', "we periodically enter into velvet harbor contracts", NODE, set(), WIDTHS, {},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:c15edd653f',
      'granularity': 'sentence',
      'legs': [{'kind': 'token', 'token': 'periodically'},
               {'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'velvet harbor contracts'}],
      'measured_widths': [0, 0],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'modality', 'text': 'periodically'},
                            {'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'velvet harbor contracts'}]},
      'pattern_widths': [3, 3]}),
    ('snap_failure', "we enter into one two three four five velvet harbor contracts", NODE, set(), {3}, {},
     None),
    ('prefix_suffix', "we may use sparkle velvet harbor contracts", NODE, {"sparkle"}, WIDTHS, {},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:20e711236d',
      'granularity': 'sentence',
      'legs': [{'kind': 'token', 'token': 'may'},
               {'kind': 'phrase', 'phrase': 'use'},
               {'kind': 'phrase', 'phrase': 'sparkle velvet harbor contracts'}],
      'measured_widths': [0, 0],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'modality', 'text': 'may'},
                            {'slot': 'verb', 'text': 'use'},
                            {'slot': 'core',
                             'text': 'sparkle velvet harbor contracts'}]},
      'pattern_widths': [3, 3]}),
    ('verb_absent', "we periodically hold velvet harbor contracts", NODE, set(), WIDTHS, {},
     None),
    ('doc_grain', "we periodically enter into forward velvet harbor contracts", NODE, {"foreign"}, WIDTHS, {"grain": "doc"},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:894d1b5f09',
      'granularity': 'doc',
      'legs': [{'kind': 'token', 'token': 'periodically'},
               {'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'velvet harbor contracts'}],
      'measured_widths': [0, 1],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'modality', 'text': 'periodically'},
                            {'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'velvet harbor contracts'}]},
      'pattern_widths': [3, 3]}),
    ('paragraph_grain', "we periodically enter into forward velvet harbor contracts", NODE, {"foreign"}, WIDTHS, {"grain": "paragraph", "window_ends": ["item 7a", "item 8"]},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:ae367d6618',
      'granularity': 'paragraph',
      'legs': [{'kind': 'token', 'token': 'periodically'},
               {'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'velvet harbor contracts'}],
      'measured_widths': [0, 1],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'modality', 'text': 'periodically'},
                            {'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'velvet harbor contracts'}]},
      'pattern_widths': [3, 3],
      'window_ends': ['item 7a', 'item 8']}),
    ('list_widths_unsorted', "we enter into one two three velvet harbor contracts", NODE, set(), [20, 3, 10, 5], {},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:d99027cf31',
      'granularity': 'sentence',
      'legs': [{'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'velvet harbor contracts'}],
      'measured_widths': [3],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'velvet harbor contracts'}]},
      'pattern_widths': [3]}),
    ('tuple_widths', "we enter into one two velvet harbor contracts", NODE, set(), (8, 4), {},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:e7b0ee71b4',
      'granularity': 'sentence',
      'legs': [{'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'velvet harbor contracts'}],
      'measured_widths': [2],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'velvet harbor contracts'}]},
      'pattern_widths': [4]}),
    ('risk_class_node', "we periodically enter into copper meadow coverage", NODE_RC, set(), WIDTHS, {},
     {'bound': False,
      'class': 'fxr',
      'delta': 'pattern',
      'form_id': 'fx_r:pattern:9918442677',
      'granularity': 'sentence',
      'legs': [{'kind': 'token', 'token': 'periodically'},
               {'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'copper meadow'}],
      'measured_widths': [0, 0],
      'negations': [],
      'parent': 'fx_r',
      'pattern': {'slots': [{'slot': 'modality', 'text': 'periodically'},
                            {'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'copper meadow'}]},
      'pattern_widths': [3, 3]}),
    ('empty_anchor', "we periodically enter into anything at all", EMPTY_ANCHOR_NODE, set(), WIDTHS, {},
     None),
    ('no_legs', "we periodically enter into velvet harbor contracts", NO_LEG_NODE, set(), WIDTHS, {},
     None),
    ('anchor_absent', "we periodically enter into distant fields", NODE, set(), WIDTHS, {},
     None),
    ('suffix_absent_core_only', "we may enter into velvet harbor", NODE, set(), WIDTHS, {},
     {'bound': False,
      'class': 'fx',
      'delta': 'pattern',
      'form_id': 'fx_t:pattern:314926e44e',
      'granularity': 'sentence',
      'legs': [{'kind': 'token', 'token': 'may'},
               {'kind': 'phrase', 'phrase': 'enter into'},
               {'kind': 'phrase', 'phrase': 'velvet harbor'}],
      'measured_widths': [0, 0],
      'negations': [],
      'parent': 'fx_t',
      'pattern': {'slots': [{'slot': 'modality', 'text': 'may'},
                            {'slot': 'verb', 'text': 'enter into'},
                            {'slot': 'core', 'text': 'velvet harbor'}]},
      'pattern_widths': [3, 3]}),
]

SNAPS_FROM_SET_WIDTHS = [3, 3, 3, 3, 4, 5, 6, 8, 8, 10, 10, 16, 16, 16, 16, 16, 16, 18, 18, 20, 20, None]
SNAPS_FROM_LIST_WIDTHS = [3, 3, 3, 3, 5, 5, 10, 10, 10, 10, 10, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, None]
SNAP_EMPTY_WIDTHS = None
SNAP_EXACT_WIDTH = 5

INTERLEAVED_WIDTHS = [WIDTHS, {3}, [20, 3, 10, 5], WIDTHS]
INTERLEAVED_PIN = [
    ('fx_t:pattern:88fc48fe13', (4,), (4,)), None,
    ('fx_t:pattern:fedebbcf13', (5,), (4,)), ('fx_t:pattern:88fc48fe13', (4,), (4,)),
]

FOLD_FULL_YIELDS = [{'anchor': 'currency', 'pairs': 4, 'total': 4},
 {'anchor': 'designated', 'pairs': 2, 'total': 6},
 {'anchor': 'foreign', 'pairs': 3, 'total': 9},
 {'anchor': 'forwards', 'pairs': 5, 'total': 14},
 {'anchor': 'hedges', 'pairs': 2, 'total': 16},
 {'anchor': 'not', 'pairs': 2, 'total': 18},
 {'anchor': 'risk', 'pairs': 4, 'total': 22},
 {'anchor': 'to', 'pairs': 4, 'total': 26},
 {'anchor': 'used', 'pairs': 4, 'total': 30},
 {'anchor': 'and', 'pairs': 7, 'total': 37},
 {'anchor': 'credit', 'pairs': 2, 'total': 39},
 {'anchor': 'default', 'pairs': 4, 'total': 43},
 {'anchor': 'interest', 'pairs': 5, 'total': 48},
 {'anchor': 'rate', 'pairs': 7, 'total': 55},
 {'anchor': 'swaps', 'pairs': 9, 'total': 64}]
FOLD_FULL_FACE = {'anchors_folded': 15,
 'anchors_resumed': 0,
 'anchors_total': 124,
 'budget': 500,
 'budget_stopped': False,
 'pairs_folded': 64,
 'round': 'r1',
 'statistics_face': 'frame'}
FOLD_FULL_PAIR_RECORDS = [
    ('and', 'credit', 3, 1, 1, ('credit',)),
    ('and', 'credit default swaps', 3, 1, 1, ('credit default swaps',)),
    ('and', 'currency', 3, 1, 1, ('currency',)),
    ('and', 'foreign currency', 3, 1, 1, ('foreign currency',)),
    ('and', 'foreign currency forwards', 3, 1, 1, ('foreign currency forwards',)),
    ('and', 'interest rate', 3, 2, 2, ('interest rate',)),
    ('and', 'interest rate swaps', 3, 2, 2, ('interest rate swaps',)),
    ('credit', 'interest rate', 3, 1, 1, ('interest rate',)),
    ('credit', 'interest rate swaps', 3, 1, 1, ('interest rate swaps',)),
    ('currency', 'foreign currency', 3, 1, 1, ('foreign currency',)),
    ('currency', 'foreign currency forwards', 3, 1, 1, ('foreign currency forwards',)),
    ('currency', 'interest rate', 4, 1, 1, ('interest rate',)),
    ('currency', 'interest rate swaps', 3, 1, 1, ('interest rate swaps',)),
    ('default', 'credit', 3, 2, 2, ('credit',)),
    ('default', 'credit default swaps', 3, 2, 2, ('credit default swaps',)),
    ('default', 'interest rate', 4, 1, 1, ('interest rate',)),
    ('default', 'interest rate swaps', 3, 1, 1, ('interest rate swaps',)),
    ('designated', 'credit', 5, 1, 1, ('credit',)),
    ('designated', 'credit default swaps', 3, 1, 1, ('credit default swaps',)),
    ('foreign', 'currency', 3, 1, 1, ('currency',)),
    ('foreign', 'interest rate', 3, 1, 1, ('interest rate',)),
    ('foreign', 'interest rate swaps', 3, 1, 1, ('interest rate swaps',)),
    ('forwards', 'currency', 3, 1, 1, ('currency',)),
    ('forwards', 'foreign currency', 3, 1, 1, ('foreign currency',)),
    ('forwards', 'foreign currency forwards', 3, 1, 1, ('foreign currency forwards',)),
    ('forwards', 'interest rate', 5, 1, 1, ('interest rate',)),
    ('forwards', 'interest rate swaps', 4, 1, 1, ('interest rate swaps',)),
    ('hedges', 'credit', 8, 1, 1, ('credit',)),
    ('hedges', 'credit default swaps', 5, 1, 1, ('credit default swaps',)),
    ('interest', 'credit', 4, 1, 1, ('credit',)),
    ('interest', 'credit default swaps', 4, 1, 1, ('credit default swaps',)),
    ('interest', 'currency', 5, 1, 1, ('currency',)),
    ('interest', 'foreign currency', 4, 1, 1, ('foreign currency',)),
    ('interest', 'foreign currency forwards', 4, 1, 1, ('foreign currency forwards',)),
    ('not', 'credit', 4, 1, 1, ('credit',)),
    ('not', 'credit default swaps', 3, 1, 1, ('credit default swaps',)),
    ('rate', 'credit', 3, 1, 1, ('credit',)),
    ('rate', 'credit default swaps', 3, 1, 1, ('credit default swaps',)),
    ('rate', 'currency', 4, 1, 1, ('currency',)),
    ('rate', 'foreign currency', 3, 1, 1, ('foreign currency',)),
    ('rate', 'foreign currency forwards', 3, 1, 1, ('foreign currency forwards',)),
    ('rate', 'interest rate', 3, 2, 2, ('interest rate',)),
    ('rate', 'interest rate swaps', 3, 2, 2, ('interest rate swaps',)),
    ('risk', 'credit', 5, 1, 1, ('credit',)),
    ('risk', 'credit default swaps', 3, 1, 1, ('credit default swaps',)),
    ('risk', 'interest rate', 8, 1, 1, ('interest rate',)),
    ('risk', 'interest rate swaps', 8, 1, 1, ('interest rate swaps',)),
    ('swaps', 'credit', 3, 3, 2, ('credit',)),
    ('swaps', 'credit default swaps', 3, 3, 2, ('credit default swaps',)),
    ('swaps', 'currency', 3, 1, 1, ('currency',)),
    ('swaps', 'foreign currency', 3, 1, 1, ('foreign currency',)),
    ('swaps', 'foreign currency forwards', 3, 1, 1, ('foreign currency forwards',)),
    ('swaps', 'interest rate', 3, 2, 2, ('interest rate',)),
    ('swaps', 'interest rate', 5, 1, 1, ('interest rate',)),
    ('swaps', 'interest rate swaps', 3, 2, 2, ('interest rate swaps',)),
    ('swaps', 'interest rate swaps', 4, 1, 1, ('interest rate swaps',)),
    ('to', 'credit', 3, 1, 1, ('credit',)),
    ('to', 'credit default swaps', 3, 1, 1, ('credit default swaps',)),
    ('to', 'interest rate', 6, 1, 1, ('interest rate',)),
    ('to', 'interest rate swaps', 5, 1, 1, ('interest rate swaps',)),
    ('used', 'credit', 5, 1, 1, ('credit',)),
    ('used', 'credit default swaps', 5, 1, 1, ('credit default swaps',)),
    ('used', 'interest rate', 3, 1, 1, ('interest rate',)),
    ('used', 'interest rate swaps', 3, 1, 1, ('interest rate swaps',)),
]

# Derived: the mid fold yields are the full fold's first
# three yields, stated once above.
FOLD_MID_YIELDS = FOLD_FULL_YIELDS[:3]
FOLD_MID_FACE = {'anchors_folded': 3,
 'anchors_resumed': 0,
 'anchors_total': 124,
 'budget': 10,
 'budget_stopped': True,
 'pairs_folded': 9,
 'round': 'r3',
 'statistics_face': 'span'}
# Derived: the mid fold's records are the full fold's
# records for its three anchors, stated once above.
FOLD_MID_PAIR_RECORDS = [
    r for r in FOLD_FULL_PAIR_RECORDS
    if r[0] in ("currency", "designated", "foreign")]

FOLD_BUDGET_YIELDS = []
FOLD_BUDGET_FACE = {'anchors_folded': 0,
 'anchors_resumed': 0,
 'anchors_total': 124,
 'budget': 2,
 'budget_stopped': True,
 'pairs_folded': 0,
 'round': 'r2',
 'statistics_face': 'span'}
FOLD_BUDGET_PAIR_RECORDS = []

RESUME_FIRST_YIELD = {'anchor': 'currency', 'pairs': 4, 'total': 4}
RESUME_FACE = {'anchors_folded': 15,
 'anchors_resumed': 1,
 'anchors_total': 124,
 'budget': 500,
 'budget_stopped': False,
 'pairs_folded': 64,
 'round': 'r9',
 'statistics_face': 'frame'}
# Derived: the resume frontier keys are the full fold
# records' key fields, stated once above.
RESUME_FRONTIER_KEYS = sorted(
    {(r[0], r[1], r[2]) for r in FOLD_FULL_PAIR_RECORDS})
RESUME_FOLDS = [
    ('currency', 4), ('designated', 2), ('foreign', 3), ('forwards', 5),
    ('hedges', 2), ('not', 2), ('risk', 4), ('to', 4),
    ('used', 4), ('and', 7), ('credit', 2), ('default', 4),
    ('interest', 5), ('rate', 7), ('swaps', 9),
]


class _Recorder:
    """A writer proxy recording every append in order while
    delegating to the real writer."""

    def __init__(self, writer):
        self.writer = writer
        self.appends = []

    def append(self, name, node):
        self.appends.append((name, node))
        return self.writer.append(name, node)


def _run_fold(store, rows, budget, round_id):
    writer = Writer(store)
    recorder = _Recorder(writer)
    gen = pairs_mod.fold_round(recorder, store, rows, budget, round_id)
    yields = []
    face = None
    while True:
        try:
            yields.append(next(gen))
        except StopIteration as done:
            face = done.value
            break
    writer.close()
    return yields, face, recorder.appends


def _append_order(appends):
    out = []
    for name, node in appends:
        if name == "dispatch":
            out.append(("dispatch", node["anchor"], node["pairs"]))
        else:
            out.append(("frontier", node["anchor"], node["form"],
                        node["width"]))
    return out


def _pair_records(appends):
    recs = {}
    for name, node in appends:
        if name == "frontier":
            recs[node["pair_id"]] = (
                node["anchor"], node["form"], node["width"],
                node["hits"], node["spread"], tuple(node["variants"]))
    return recs


def _expected_order(yields, records):
    """The append order derived from the yields and the pair records:
    each anchor's dispatch entry, then its frontier keys in pair-id order."""
    out = []
    for y in yields:
        out.append(("dispatch", y["anchor"], y["pairs"]))
        keys = [(node_hash({"anchor": r[0], "form": r[1],
                            "width": r[2]}), r)
                for r in records if r[0] == y["anchor"]]
        for _pid, r in sorted(keys):
            out.append(("frontier", r[0], r[1], r[2]))
    return out


def _check_fold(store, rows, budget, round_id, yields, face,
                records):
    got_yields, got_face, appends = _run_fold(
        store, rows, budget, round_id)
    assert got_yields == yields
    assert got_face == face
    assert _append_order(appends) == _expected_order(yields, records)
    got = _pair_records(appends)
    assert sorted(got.values()) == records
    for pid, rec in got.items():
        assert pid == node_hash({"anchor": rec[0], "form": rec[1],
                                 "width": rec[2]})


def test_snap_reads_the_context_sorted_widths():
    from_set = patterns_mod.DecomposeContext(WIDTHS)
    assert from_set.sorted_widths == tuple(sorted(WIDTHS))
    assert [patterns_mod._snap(gap, from_set.sorted_widths)
            for gap in range(22)] == SNAPS_FROM_SET_WIDTHS
    from_list = patterns_mod.DecomposeContext([20, 3, 10, 5])
    assert [patterns_mod._snap(gap, from_list.sorted_widths)
            for gap in range(22)] == SNAPS_FROM_LIST_WIDTHS
    empty = patterns_mod.DecomposeContext([])
    assert patterns_mod._snap(0, empty.sorted_widths) == SNAP_EMPTY_WIDTHS
    exact = patterns_mod.DecomposeContext({5})
    assert patterns_mod._snap(5, exact.sorted_widths) == SNAP_EXACT_WIDTH


def test_slot_sortings_are_the_build_time_forms():
    assert patterns_mod.SLOT_VERBS_BY_LENGTH == tuple(
        sorted(patterns_mod.SLOT_VERBS, key=len, reverse=True))
    assert patterns_mod.SLOT_MODALITIES_BY_LENGTH == tuple(
        sorted(patterns_mod.SLOT_MODALITIES, key=len, reverse=True))


def test_fold_pending_releases_each_anchor_at_its_fold():
    # At every yield, pending keys are exactly the anchors served
    # and not yet folded.
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        writer = Writer(store)
        gen = pairs_mod.fold_round(writer, store, ROWS, 500, "r1")
        folded = set()
        while True:
            try:
                item = next(gen)
            except StopIteration:
                break
            pending = gen.gi_frame.f_locals["pending"]
            assert item["anchor"] not in pending
            assert not (set(pending) & folded)
            folded.add(item["anchor"])
        writer.close()

