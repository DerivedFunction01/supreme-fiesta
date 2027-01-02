"""Step 5 lane three controls: tick snapshot, census snapshot, mine
intake forms, and fixture slicing. Parity expectations are literal
values recorded from the base implementation."""
import json
import pathlib
import tempfile

from classifier.tests.querytree_preload import _store, census_record
from classifier.querytree import census as census_mod
from classifier.querytree import derive as derive_mod
from classifier.querytree import driver as driver_mod
from classifier.querytree import mine as mine_mod
from classifier.querytree import dbstate


def test_slice_fixtures_dedups_by_set_membership():
    rows = [{"sentence": "alpha"}, {"body": "beta"},
            {"sentence": "alpha"}, {"sentence": ""},
            {"body": "beta"}, {"sentence": "gamma"}]
    assert derive_mod.slice_fixtures(rows) == ["alpha", "beta", "gamma"]


if __name__ == "__main__":
    test_slice_fixtures_dedups_by_set_membership()
