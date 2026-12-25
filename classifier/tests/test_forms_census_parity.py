"""The census-parity test: the Step-3 check built, and its legs
over the standing census exercised one by one.

Fictional in construction where it builds its own census; over
the standing census it asserts the reconciliation legs that
hold — records total, counts by class and by source, the
exclusion naming in both directions, and the id join — by
calling the check's own helpers, never by restating its counts.
"""

import importlib.util
import json
from pathlib import Path

ENTRY = Path(__file__).resolve().parents[1] / "check.py"
FORMS = Path(__file__).resolve().parents[1] / "forms"


def _load_entry():
    spec = importlib.util.spec_from_file_location("classifier_check", ENTRY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_census_parity_registered_and_built():
    entry = _load_entry()
    built = {name: fn for name, step, fn in entry.CHECKS if step == 3}
    assert built.get("forms-census-parity") is entry.check_forms_census_parity


def test_source_buckets_resolve_and_classify():
    entry = _load_entry()
    census = json.loads((FORMS / "census.json").read_text(encoding="utf-8"))
    roles = entry._census_source_buckets(census)
    assert roles is not None
    assert entry._census_source_bucket("battery/ir.json x", roles) == roles["battery"]
    assert entry._census_source_bucket("defs/verb_core.py x", roles) == roles["defs"]
    assert (
        entry._census_source_bucket("the register's read evidence: x", roles)
        == roles["nonuse"]
    )
    assert (
        entry._census_source_bucket("generator2 6m mined constructions", roles)
        == roles["mined"]
    )
    assert (
        entry._census_source_bucket("generator2 prose-type F-J", roles)
        == roles["prose"]
    )
    assert (
        entry._census_source_bucket("generator2 family F1", roles)
        == roles["families"]
    )
    assert (
        entry._census_source_bucket(
            "production face rule inventory: archive/production/rules/x", roles
        )
        == roles["production"]
    )
    assert entry._census_source_bucket("an unheard-of source", roles) is None


def test_parity_problems_name_only_the_claim_leg():
    entry = _load_entry()
    problems = entry.check_forms_census_parity()
    for problem in problems:
        assert "records_by_claim" in problem, problem
