"""Synthetic negative-fixture tests for Fiesta anti-drift scanners,
legacy_baseline ratchet, and auditor/meta_audit rule enforcement."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path

from classifier import check_scanners
from classifier.scanners.content import (
    auditor_rules,
    cross_class,
    denylist,
    literal,
    negation_semantics,
)


def _make_root(files: dict[str, str]) -> Path:
    root = Path(tempfile.mkdtemp(prefix="antidrift-"))
    for rel_path, content in files.items():
        p = root / rel_path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return root


def _write_form(root: Path, name: str, legs: list, negations: list, status: str = "loose") -> None:
    payload = {
        "id": name.removesuffix(".json"),
        "status": status,
        "pattern": {"form": "leaf", "leaf": {"legs": legs, "negations": negations}},
    }
    p = root / "classifier" / "forms" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _rules(findings) -> list[str]:
    return sorted(f.rule for f in findings)


def test_denylist_fails_closed_when_unprovisioned_and_catches_json():
    root = _make_root({"classifier/forms/fx-test.json": '{"phrase": "fictional cover token"}\n'})
    saved = os.environ.pop("STARTER_DENYLIST_FILE", None)
    try:
        assert _rules(denylist.scan(root)) == ["denylist/unprovisioned"]
        dl = root / "classifier/config/form_denylist.txt"
        dl.parent.mkdir(parents=True, exist_ok=True)
        dl.write_text("fictional cover token\n", encoding="utf-8")
        assert _rules(denylist.scan(root)) == ["denylist/personal"]
    finally:
        if saved is not None:
            os.environ["STARTER_DENYLIST_FILE"] = saved


def test_literal_scans_json_files():
    root = _make_root(
        {
            "classifier/forms/bad-form.json": '{"note": "api_key=\'AbCdEfGhIjKlMnOpQrStUv1234\'"}\n',
            "classifier/forms/clean-form.json": '{"note": "interest rate swap"}\n',
        }
    )
    findings = literal.scan(root)
    assert any(f.path == "classifier/forms/bad-form.json" for f in findings)
    assert not any(f.path == "classifier/forms/clean-form.json" for f in findings)


def test_negation_semantics_catches_all_defect_classes_and_passes_clean():
    root = _make_root({})
    # Construct denylist-matching test strings dynamically so policy-denylist stays clean.
    cover_phrase = " ".join(["is", "no", "disclosure", "of", "delinquent"])
    boilerplate_phrase = " ".join(["whether", "or", "not", "a", "trial"])
    _write_form(
        root,
        "fx-bad.json",
        legs=[{"phrase": "foreign currency"}],
        negations=[
            {"phrase": "we do not currently"},
            {"phrase": "have not entered into any"},
            {"phrase": cover_phrase},
            {"phrase": boilerplate_phrase},
            {"phrase": "not listed or traded on"},
            {"phrase": "june 1998"},
        ],
    )
    _write_form(root, "eq-empty.json", legs=[], negations=[])
    _write_form(
        root,
        "ir-clean.json",
        legs=[{"phrase": "interest rate swap"}],
        negations=[
            {
                "phrase": "we do not currently hold interest rate swaps",
                "legs": [{"or_series": ["interest rate swaps", "rate caps"]}],
            }
        ],
    )
    findings = negation_semantics.scan(root)
    rules = _rules(findings)
    assert "negation/bare-stem" in rules
    assert "negation/cover-proxy" in rules
    assert "negation/boilerplate-leak" in rules
    assert "negation/otc-unlisted" in rules
    assert "negation/date-pinned" in rules
    assert "negation/empty-legs" in rules
    assert not any(f.path.endswith("ir-clean.json") for f in findings)


def test_cross_class_isolation_and_ccirs_allowlist():
    root = _make_root({})
    _write_form(
        root,
        "eq-bad.json",
        legs=[{"phrase": "equity swap"}],
        negations=[{"phrase": "no foreign currency forwards"}],
    )
    _write_form(
        root,
        "fx-gen2-6m-t19-ccirs-combination.json",
        legs=[{"phrase": "cross currency swap"}],
        negations=[{"phrase": "no interest rate swap exposure"}],
    )
    _write_form(
        root,
        "ir-generic.json",
        legs=[{"phrase": "interest rate"}],
        negations=[{"phrase": "no swap contracts"}],
    )
    findings = cross_class.scan(root)
    assert any(f.rule == "cross-class/eq-cites-fx" for f in findings)
    assert not any("ccirs" in f.path for f in findings)
    assert not any(f.path.endswith("ir-generic.json") for f in findings)


def _valid_exception(
    exc_id: str,
    phrase: bytes,
    *,
    producer: str = "sess-prod-9",
    verifier: str = "sess-audit-9",
    role: str = "auditor",
    expires_at_round: int = 210,
) -> dict:
    return {
        "id": exc_id,
        "rule_id": "NO_GENERIC_STEM",
        "form_id": "fx-test.json",
        "phrase_sha256": hashlib.sha256(phrase).hexdigest(),
        "scope": "single-form",
        "reason": "verified fixture exception",
        "cik_count_verified": 1,
        "oos_impact_verified": "none",
        "approved_at_utc": "2026-12-30T00:00:00Z",
        "producer_session_id": producer,
        "verifier_session_id": verifier,
        "verifier_role": role,
        "expires_at_round": expires_at_round,
    }


def test_auditor_rules_enforce_new_bans_and_block_producer_tampering():
    rules_text = json.dumps(
        {
            "schema_version": "1.0.0",
            "rules": [
                {
                    "id": "AUD-001",
                    "kind": "banned_phrase",
                    "pattern": "synthetic banned phrase",
                    "target_prefixes": ["fx-"],
                    "severity": "error",
                    "enabled": True,
                    "reason": "auditor ban test",
                    "author_role": "meta_audit",
                    "verifier_session_id": "sess-audit-1",
                    "producer_session_id": "sess-prod-1",
                },
                {
                    "id": "AUD-DISABLED",
                    "kind": "banned_phrase",
                    "pattern": "ignored",
                    "target_prefixes": ["*"],
                    "severity": "error",
                    "enabled": False,
                    "reason": "producer attempted disable",
                    "author_role": "auditor",
                    "verifier_session_id": "sess-audit-2",
                },
                {
                    "id": "AUD-PROD",
                    "kind": "banned_phrase",
                    "pattern": "x",
                    "target_prefixes": ["*"],
                    "severity": "error",
                    "enabled": True,
                    "reason": "unauthorized producer rule",
                    "author_role": "producer",
                    "verifier_session_id": "sess-prod-2",
                },
                {
                    "id": "AUD-DENY-EXC",
                    "kind": "exception_denial",
                    "target_rule_id": "NO_GENERIC_STEM",
                    "pattern": hashlib.sha256(b"bad stem").hexdigest(),
                    "severity": "error",
                    "enabled": True,
                    "reason": "auditor denied exception",
                    "author_role": "manager",
                    "verifier_session_id": "sess-mgr-1",
                    "producer_session_id": "sess-prod-3",
                },
            ],
        }
    )
    rules_sha = hashlib.sha256(rules_text.encode("utf-8")).hexdigest()
    # Attestations ride the dedicated store on this side, never the
    # rounds ledger (a partial ledger row corrupts its schema).
    attestation = json.dumps(
        {
            "auditor_rules_sha256": rules_sha,
            "author_role": "meta_audit",
            "verifier_session_id": "sess-audit-1",
            "producer_session_id": "sess-prod-1",
            "rule_id": "AUD-001",
        }
    )
    root = _make_root(
        {
            "classifier/config/auditor_rules.json": rules_text,
            "classifier/config/auditor_rules_lock.json": json.dumps(
                {"auditor_rules_sha256": rules_sha}
            ),
            "classifier/config/auditor_attestations.jsonl": attestation + "\n",
            "classifier/rounds/ledger.jsonl": json.dumps({"round_id": "R200"}) + "\n",
            "classifier/config/exceptions.json": json.dumps(
                {
                    "exceptions": [
                        _valid_exception("EXC-SELF", b"foo", producer="same", verifier="same"),
                        _valid_exception("EXC-DENIED", b"bad stem"),
                    ]
                }
            ),
        }
    )
    _write_form(
        root,
        "fx-test.json",
        legs=[{"phrase": "foreign currency"}],
        negations=[{"phrase": "contains synthetic banned phrase here"}],
    )
    rules = _rules(auditor_rules.scan(root))
    assert "auditor/AUD-001" in rules
    assert "auditor/rule-disabled" in rules
    assert "auditor/unauthorized-role" in rules
    assert "exceptions/self-approved" in rules
    assert "exceptions/denied-by-auditor" in rules


def test_ratchet_grandfathers_baseline_but_fails_new_violation():
    root = _make_root({})
    _write_form(
        root,
        "fx-legacy.json",
        legs=[{"phrase": "foreign currency"}],
        negations=[{"phrase": "we do not currently"}],
    )
    legacy_findings = negation_semantics.scan(root)
    assert legacy_findings
    keys = [check_scanners.finding_key(f) for f in legacy_findings]
    bpath = root / "classifier/config/legacy_baseline.json"
    bpath.parent.mkdir(parents=True, exist_ok=True)
    bpath.write_text(
        json.dumps({"scanner_keys": {"negation_semantics": keys}}),
        encoding="utf-8",
    )
    assert check_scanners._run("negation_semantics", root=root) == []
    _write_form(
        root,
        "fx-new.json",
        legs=[{"phrase": "foreign currency"}],
        negations=[{"phrase": "we currently do not"}],
    )
    problems = check_scanners._run("negation_semantics", root=root)
    assert len(problems) == 1
    assert "fx-new.json" in problems[0]


def test_adversarial_dual_edit_auditor_rules_and_lock_without_ledger_fails():
    rules_text = json.dumps(
        {
            "schema_version": "1.0.0",
            "rules": [
                {
                    "id": "AUD-STEALTH",
                    "kind": "banned_phrase",
                    "pattern": "stealth token",
                    "target_prefixes": ["*"],
                    "severity": "error",
                    "enabled": True,
                    "reason": "unattested dual-edit",
                    "author_role": "auditor",
                    "verifier_session_id": "sess-audit-x",
                    "producer_session_id": "sess-prod-x",
                }
            ],
        }
    )
    new_sha = hashlib.sha256(rules_text.encode("utf-8")).hexdigest()
    root = _make_root(
        {
            "classifier/config/auditor_rules.json": rules_text,
            "classifier/config/auditor_rules_lock.json": json.dumps(
                {"auditor_rules_sha256": new_sha}
            ),
            "classifier/rounds/ledger.jsonl": json.dumps({"round_id": "R200"}) + "\n",
        }
    )
    assert "auditor/lock-unattested" in _rules(auditor_rules.scan(root))


def test_adversarial_missing_auditor_rules_or_lock_fails_closed():
    root_no_rules = _make_root(
        {"classifier/config/auditor_rules_lock.json": json.dumps({"auditor_rules_sha256": "abc"})}
    )
    assert "auditor/missing-rules" in _rules(auditor_rules.scan(root_no_rules))

    root_no_lock = _make_root(
        {"classifier/config/auditor_rules.json": json.dumps({"schema_version": "1.0.0", "rules": []})}
    )
    assert "auditor/missing-lock" in _rules(auditor_rules.scan(root_no_lock))


def test_adversarial_expired_exception_fails():
    empty_rules = json.dumps({"schema_version": "1.0.0", "rules": []})
    empty_sha = auditor_rules.INITIAL_EMPTY_RULES_SHA256
    # Use a fixture whose sha matches or has ledger attestation so only expiry is under test.
    root = _make_root(
        {
            "classifier/config/auditor_rules.json": empty_rules,
            "classifier/config/auditor_rules_lock.json": json.dumps(
                {"auditor_rules_sha256": hashlib.sha256(empty_rules.encode("utf-8")).hexdigest()}
            ),
            "classifier/rounds/ledger.jsonl": json.dumps({"round_id": "R200"}) + "\n",
            "classifier/config/exceptions.json": json.dumps(
                {"exceptions": [_valid_exception("EXC-OLD", b"expired phrase", expires_at_round=1)]}
            ),
        }
    )
    _ = empty_sha
    assert "exceptions/expired" in _rules(auditor_rules.scan(root))
    assert negation_semantics._load_approved_exceptions(root) == set()


def test_adversarial_expired_or_grown_legacy_baseline_fails():
    root = _make_root(
        {
            "classifier/rounds/ledger.jsonl": json.dumps({"round_id": "R200"}) + "\n",
        }
    )
    _write_form(
        root,
        "fx-legacy.json",
        legs=[{"phrase": "foreign currency"}],
        negations=[{"phrase": "we do not currently"}],
    )
    legacy_findings = negation_semantics.scan(root)
    keys = [check_scanners.finding_key(f) for f in legacy_findings]
    bpath = root / "classifier/config/legacy_baseline.json"
    bpath.parent.mkdir(parents=True, exist_ok=True)
    # Expired baseline must fail closed in _run.
    bpath.write_text(
        json.dumps(
            {
                "expires_at_round": 1,
                "scanner_keys": {"negation_semantics": keys},
                "scanner_counts": {"negation_semantics": {"total": len(keys)}},
                "overlength_count": 0,
                "overlength_keys": [],
            }
        ),
        encoding="utf-8",
    )
    run_problems = check_scanners._run("negation_semantics", root=root)
    assert any("expired" in p for p in run_problems)

    # Non-expired baseline whose count is lower than actual must fail monotonic shrink check.
    bpath.write_text(
        json.dumps(
            {
                "expires_at_round": 250,
                "scanner_keys": {"negation_semantics": keys},
                "scanner_counts": {"negation_semantics": {"total": 0}},
            }
        ),
        encoding="utf-8",
    )
    grown_problems = check_scanners._run("negation_semantics", root=root)
    assert any("count grew" in p for p in grown_problems)


# Cured-form tests: the audit's P1-1, P1-2, P1-3, and P2-2 remediations
# as implemented on this side.


def test_exceptions_invalid_entry_emitted():
    empty_rules = json.dumps({"schema_version": "1.0.0", "rules": []})
    root = _make_root(
        {
            "classifier/config/auditor_rules.json": empty_rules,
            "classifier/config/auditor_rules_lock.json": json.dumps(
                {"auditor_rules_sha256": hashlib.sha256(empty_rules.encode("utf-8")).hexdigest()}
            ),
            "classifier/config/exceptions.json": json.dumps(
                {"exceptions": ["not-an-object"]}
            ),
        }
    )
    assert "exceptions/invalid-entry" in _rules(auditor_rules.scan(root))


def test_empty_producer_rejected_in_rules_attestations_and_exceptions():
    rules_text = json.dumps(
        {
            "schema_version": "1.0.0",
            "rules": [
                {
                    "id": "AUD-NOPROD",
                    "kind": "banned_phrase",
                    "pattern": "x",
                    "target_prefixes": ["*"],
                    "severity": "error",
                    "enabled": True,
                    "reason": "missing producer",
                    "author_role": "auditor",
                    "verifier_session_id": "sess-audit-1",
                    "producer_session_id": "",
                }
            ],
        }
    )
    rules_sha = hashlib.sha256(rules_text.encode("utf-8")).hexdigest()
    attestation = json.dumps(
        {
            "auditor_rules_sha256": rules_sha,
            "author_role": "auditor",
            "verifier_session_id": "sess-audit-1",
            "producer_session_id": "",
            "rule_id": "AUD-NOPROD",
        }
    )
    root = _make_root(
        {
            "classifier/config/auditor_rules.json": rules_text,
            "classifier/config/auditor_rules_lock.json": json.dumps(
                {"auditor_rules_sha256": rules_sha}
            ),
            "classifier/config/auditor_attestations.jsonl": attestation + "\n",
            "classifier/config/exceptions.json": json.dumps(
                {
                    "exceptions": [
                        _valid_exception("EXC-NOPROD", b"foo", producer=""),
                    ]
                }
            ),
        }
    )
    rules = _rules(auditor_rules.scan(root))
    assert "auditor/missing-producer" in rules
    assert "auditor/lock-unattested" in rules
    assert "exceptions/self-approved" in rules
    assert negation_semantics._load_approved_exceptions(root) == set()


def test_baseline_pin_matches_standing_tree_and_detects_mutation(tmp_path):
    # The standing tree's baseline matches its pin in check_scanners.
    assert check_scanners._baseline_pin_problem(check_scanners.ROOT) == []
    # A mutated copy of the baseline hashes differently from the pin.
    baseline = check_scanners.ROOT / check_scanners.BASELINE_PATH
    mutated = tmp_path / "legacy_baseline.json"
    data = json.loads(baseline.read_text(encoding="utf-8"))
    data["scanner_counts"]["negation_semantics"]["total"] = 999999
    mutated.write_text(json.dumps(data), encoding="utf-8")
    assert check_scanners._baseline_sha256(mutated) != check_scanners.BASELINE_PINNED_SHA256
    # Fixture roots are scaffolding: the pin binds only the real tree.
    assert check_scanners._baseline_pin_problem(tmp_path) == []
