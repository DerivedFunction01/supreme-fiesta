"""Controls for the querytree screen lane of the one-pass matcher cure.

Every expected value below is a literal recorded from the
pre-cure implementation of classifier/querytree/screen.py at
the matcher core tip 1ca7c32d4850690e7fb0a0e22bd0925fb330d665,
by running the standing fire_legs, negation_outcomes, and
screen over these fixtures before the scan replacement. The
cure is proven when the cured functions reproduce the literals
exactly. Fixtures are fictional and minimal: each one is the
smallest case that decides the claim its test names.
"""
from classifier.querytree import screen as screen_mod

VOCAB = {"between": {10}, "near": set(), "governing": set()}
HARBOR = ("The harbor guild holds harbor lights and harbor "
          "lights guide the fleet.")
LOCAL = "harbor lights near storm warning today"
LEG_SPAN0 = [{"kind": "phrase", "outcome": "in-sentence",
              "firings": 1, "span": 0, "threshold_met": True}]


def test_phrase_leg_fires_once():
    node = {"legs": [{"kind": "phrase", "phrase": "harbor guild"}]}
    assert screen_mod.fire_legs(node, "The harbor guild meets at dawn.") == [
        {"kind": "phrase", "outcome": "in-sentence", "firings": 1,
         "span": 1, "threshold_met": True}]


def test_phrase_leg_overlapping_occurrences_count():
    # "ba ba" occurs at token starts 0 and 1 in "ba ba ba"; the
    # standing slice scan counts both, and min_firings 2 is met.
    node = {"legs": [{"kind": "phrase", "phrase": "ba ba",
                      "min_firings": 2}]}
    assert screen_mod.fire_legs(node, "ba ba ba") == [
        {"kind": "phrase", "outcome": "in-sentence", "firings": 2,
         "span": 0, "threshold_met": True}]


def test_phrase_leg_min_firings_unmet():
    node = {"legs": [{"kind": "phrase", "phrase": "ba ba",
                      "min_firings": 3}]}
    assert screen_mod.fire_legs(node, "ba ba ba") == [
        {"kind": "phrase", "outcome": "in-sentence", "firings": 2,
         "span": 0, "threshold_met": False}]


def test_phrase_leg_no_fire():
    node = {"legs": [{"kind": "phrase", "phrase": "harbor guild"}]}
    assert screen_mod.fire_legs(node, "The fleet sails at dawn.") == [
        {"kind": "phrase", "outcome": "no-fire", "firings": 0,
         "span": None, "threshold_met": False}]


def test_token_leg_count_and_first_span_met():
    node = {"legs": [{"kind": "token", "token": "harbor",
                      "min_firings": 3}]}
    assert screen_mod.fire_legs(node, HARBOR) == [
        {"kind": "token", "outcome": "in-sentence", "firings": 3,
         "span": 1, "threshold_met": True}]


def test_token_leg_min_firings_unmet():
    node = {"legs": [{"kind": "token", "token": "harbor",
                      "min_firings": 5}]}
    assert screen_mod.fire_legs(node, HARBOR) == [
        {"kind": "token", "outcome": "in-sentence", "firings": 3,
         "span": 1, "threshold_met": False}]


def test_token_leg_no_fire():
    node = {"legs": [{"kind": "token", "token": "lighthouse"}]}
    assert screen_mod.fire_legs(node, HARBOR) == [
        {"kind": "token", "outcome": "no-fire", "firings": 0,
         "span": None, "threshold_met": False}]


def test_between_leg_not_evaluated():
    node = {"legs": [{"kind": "between", "between": ["a", "b"],
                      "between_width": 10}]}
    assert screen_mod.fire_legs(node, HARBOR) == [
        {"kind": "between", "outcome": "not-evaluated"}]


def test_empty_phrase_leg_edge():
    # The phrase "!!!" tokenizes to nothing in the screen stream.
    # The standing slice scan matches the empty slice at every
    # position, so over the three-token sentence the leg fires
    # four times with first span 0. The Matcher refuses empty
    # patterns; fire_legs reproduces this edge itself.
    node = {"legs": [{"kind": "phrase", "phrase": "!!!"}]}
    assert screen_mod.fire_legs(node, "One two three.") == [
        {"kind": "phrase", "outcome": "in-sentence", "firings": 4,
         "span": 0, "threshold_met": True}]


def test_multi_leg_node_reports_each_leg_in_order():
    node = {"legs": [
        {"kind": "phrase", "phrase": "harbor lights"},
        {"kind": "token", "token": "harbor", "min_firings": 2},
        {"kind": "between", "between": ["a", "b"],
         "between_width": 10}]}
    assert screen_mod.fire_legs(node, HARBOR) == [
        {"kind": "phrase", "outcome": "in-sentence", "firings": 2,
         "span": 4, "threshold_met": True},
        {"kind": "token", "outcome": "in-sentence", "firings": 3,
         "span": 1, "threshold_met": True},
        {"kind": "between", "outcome": "not-evaluated"}]


def test_negation_sentence_scope_veto():
    node = {"negations": [{"legs": [{"kind": "phrase", "phrase": "harbor guild"}],
                           "or_series": [], "scope": "sentence"}]}
    assert screen_mod.negation_outcomes(
        node, "The harbor guild meets at dawn.", []) == [
        {"phrase": "harbor guild", "scope": "sentence",
         "veto": True, "basis": "presence in sentence"}]


def test_negation_sentence_scope_no_veto():
    node = {"negations": [{"legs": [{"kind": "phrase", "phrase": "storm warning"}],
                           "or_series": [], "scope": "sentence"}]}
    assert screen_mod.negation_outcomes(
        node, "The harbor guild meets at dawn.", []) == [
        {"phrase": "storm warning", "scope": "sentence",
         "veto": False, "basis": "presence in sentence"}]


def test_negation_local_window_veto_inside_width():
    # The negation starts at token 3 and the fired leg span is 0;
    # distance 3 is within width 3.
    node = {"negations": [{"legs": [{"kind": "phrase", "phrase": "storm warning"}],
                           "or_series": [], "scope": "local_window", "width": 3}]}
    assert screen_mod.negation_outcomes(node, LOCAL, LEG_SPAN0) == [
        {"phrase": "storm warning", "scope": "local_window",
         "veto": True,
         "basis": "presence within width of a fired span"}]


def test_negation_local_window_no_veto_outside_width():
    node = {"negations": [{"legs": [{"kind": "phrase", "phrase": "storm warning"}],
                           "or_series": [], "scope": "local_window", "width": 2}]}
    assert screen_mod.negation_outcomes(node, LOCAL, LEG_SPAN0) == [
        {"phrase": "storm warning", "scope": "local_window",
         "veto": False,
         "basis": "presence within width of a fired span"}]


def test_negation_section_scope_not_evaluated():
    node = {"negations": [{"legs": [{"kind": "phrase", "phrase": "harbor lights"}],
                           "or_series": [], "scope": "section"}]}
    assert screen_mod.negation_outcomes(node, LOCAL, LEG_SPAN0) == [
        {"phrase": "harbor lights", "scope": "section",
         "veto": False,
         "basis": "not-evaluated: no section structure"}]


def test_empty_negation_phrase_edge():
    # The phrase "!!!" tokenizes to nothing; the standing form
    # guards it to no starts, so it vetoes nothing.
    node = {"negations": [{"legs": [{"kind": "phrase", "phrase": "!!!"}],
                           "or_series": [], "scope": "sentence"}]}
    assert screen_mod.negation_outcomes(node, LOCAL, LEG_SPAN0) == [
        {"phrase": "!!!", "scope": "sentence", "veto": False,
         "basis": "presence in sentence"}]


def test_context_set_no_member_word_no_veto():
    node = {"context_set": "gen-context", "negations": []}
    assert screen_mod.negation_outcomes(
        node, "The harbor guild meets at dawn.", []) == [
        {"context_set": "gen-context", "veto": False,
         "basis": "no member word present"}]


