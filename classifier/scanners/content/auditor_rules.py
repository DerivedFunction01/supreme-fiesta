"""Auditor rules and exceptions governance scanner.

Enforces auditor_rules.json and validates exceptions.json."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from classifier.scanners.base import Finding, Scanner
from classifier.scanners.files import rel

AUDITOR_RULES_PATH = Path("classifier/config/auditor_rules.json")
AUDITOR_LOCK_PATH = Path("classifier/config/auditor_rules_lock.json")
EXCEPTIONS_PATH = Path("classifier/config/exceptions.json")
ATTESTATIONS_PATH = Path("classifier/config/auditor_attestations.jsonl")
LEDGER_PATH = Path("classifier/rounds/ledger.jsonl")
FORMS_DIR = Path("classifier/forms")

# Initial empty-rules SHA-256 at baseline lock. A modification away
# from this hash requires an authorized attestation entry in
# auditor_attestations.jsonl; attestations never ride the rounds ledger.
INITIAL_EMPTY_RULES_SHA256 = (
    "1eab49590420b0c04066bb914d2922ffb44e926e88e8067df7281ca245e1dcd2"
)

ALLOWED_AUTHOR_ROLES = frozenset({"meta_audit", "auditor", "verifier", "manager"})
VALID_RULE_KINDS = frozenset(
    {
        "banned_phrase",
        "banned_regex",
        "cross_class_block",
        "form_ban",
        "exception_denial",
    }
)
REQUIRED_EXCEPTION_FIELDS = (
    "id",
    "rule_id",
    "form_id",
    "phrase_sha256",
    "scope",
    "reason",
    "cik_count_verified",
    "oos_impact_verified",
    "approved_at_utc",
    "producer_session_id",
    "verifier_session_id",
    "verifier_role",
    "expires_at_round",
)
MAX_ACTIVE_EXCEPTIONS = 25
MAX_EXPIRY_WINDOW_ROUNDS = 20


def _current_round(root: Path) -> int:
    """Infer current round number from ledger.jsonl tail (0 if absent)."""
    ledger = root / LEDGER_PATH
    if not ledger.is_file():
        return 0
    lines = [ln for ln in ledger.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return 0
    try:
        last = json.loads(lines[-1])
        m = re.search(r"(\d+)$", str(last.get("round_id", "")))
        if m:
            return int(m.group(1))
    except (json.JSONDecodeError, ValueError):
        pass
    return len(lines)


def _has_attestation(root: Path, rules_sha256: str) -> bool:
    """True if the attestation store holds an authorized attestation.

    Valid only with an allowed author role and a non-empty
    producer_session_id distinct from the verifier's."""
    store = root / ATTESTATIONS_PATH
    if not store.is_file():
        return False
    for line in store.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            att = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(att, dict):
            continue
        sha = str(att.get("auditor_rules_sha256", "")).strip()
        if sha != rules_sha256:
            continue
        role = str(att.get("author_role", "")).strip()
        ver = str(att.get("verifier_session_id", "")).strip()
        prod = str(att.get("producer_session_id", "")).strip()
        if role in ALLOWED_AUTHOR_ROLES and ver and prod and ver != prod:
            return True
    return False


def _extract_negation_phrases(data: dict) -> list[str]:
    leaf = (data.get("pattern") or {}).get("leaf") or {}
    negs = leaf.get("negations") or []
    out: list[str] = []
    for item in negs:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict):
            if isinstance(item.get("phrase"), str):
                out.append(item["phrase"])
            for leg in item.get("legs") or []:
                if isinstance(leg, dict):
                    if isinstance(leg.get("phrase"), str):
                        out.append(leg["phrase"])
                    for term in leg.get("or_series") or []:
                        if isinstance(term, str):
                            out.append(term)
    return out


def _matches_prefix(filename: str, prefixes: list[str] | None) -> bool:
    if not prefixes:
        return True
    return any(p == "*" or filename.startswith(p) for p in prefixes)


def _validate_and_collect_rules(root: Path) -> tuple[list[dict], list[Finding]]:
    path = root / AUDITOR_RULES_PATH
    lock_path = root / AUDITOR_LOCK_PATH
    findings: list[Finding] = []
    if not path.is_file():
        findings.append(
            Finding(
                scanner="auditor_rules",
                rule="auditor/missing-rules",
                path=str(AUDITOR_RULES_PATH),
                line=None,
                message="auditor_rules.json is missing (fail-closed)",
            )
        )
        return [], findings
    if not lock_path.is_file():
        findings.append(
            Finding(
                scanner="auditor_rules",
                rule="auditor/missing-lock",
                path=str(AUDITOR_LOCK_PATH),
                line=None,
                message="auditor_rules_lock.json is missing (fail-closed)",
            )
        )
        return [], findings

    relpath = rel(root, path)
    raw_bytes = path.read_bytes()
    actual_sha = hashlib.sha256(raw_bytes).hexdigest()

    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
        expected_sha = str(lock.get("auditor_rules_sha256", "")).strip()
        if not expected_sha:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/invalid-lock",
                    path=rel(root, lock_path),
                    line=None,
                    message="auditor_rules_lock.json missing auditor_rules_sha256",
                )
            )
        elif actual_sha != expected_sha:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/lock-mismatch",
                    path=relpath,
                    line=None,
                    message="auditor_rules.json SHA-256 differs from auditor_rules_lock.json",
                )
            )
    except (OSError, json.JSONDecodeError) as exc:
        findings.append(
            Finding(
                scanner="auditor_rules",
                rule="auditor/invalid-lock",
                path=rel(root, lock_path),
                line=None,
                message=f"invalid auditor lock JSON: {exc}",
            )
        )

    # Dual-edit guard: any change from initial baseline requires attestation.
    if actual_sha != INITIAL_EMPTY_RULES_SHA256 and not _has_attestation(root, actual_sha):
        findings.append(
            Finding(
                scanner="auditor_rules",
                rule="auditor/lock-unattested",
                path=relpath,
                line=None,
                message="auditor_rules.json hash change has no authorized attestation in auditor_attestations.jsonl",
            )
        )

    try:
        data = json.loads(raw_bytes.decode("utf-8"))
    except json.JSONDecodeError as exc:
        findings.append(
            Finding(
                scanner="auditor_rules",
                rule="auditor/invalid-json",
                path=relpath,
                line=None,
                message=f"invalid auditor_rules.json: {exc}",
            )
        )
        return [], findings

    active: list[dict] = []
    for idx, rule in enumerate(data.get("rules", [])):
        if not isinstance(rule, dict):
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/invalid-rule",
                    path=relpath,
                    line=None,
                    message=f"rule[{idx}] must be an object",
                )
            )
            continue
        rid = str(rule.get("id", f"rule[{idx}]"))
        role = str(rule.get("author_role", "")).strip()
        if role not in ALLOWED_AUTHOR_ROLES:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/unauthorized-role",
                    path=relpath,
                    line=None,
                    message=f"{rid}: author_role {role!r} not in {sorted(ALLOWED_AUTHOR_ROLES)}",
                )
            )
            continue
        if rule.get("enabled") is not True:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/rule-disabled",
                    path=relpath,
                    line=None,
                    message=f"{rid}: auditor rule cannot be disabled by producers",
                )
            )
            continue
        ver = str(rule.get("verifier_session_id", "")).strip()
        prod = str(rule.get("producer_session_id", "")).strip()
        if not ver:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/missing-verifier",
                    path=relpath,
                    line=None,
                    message=f"{rid}: missing verifier_session_id",
                )
            )
            continue
        if not prod:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/missing-producer",
                    path=relpath,
                    line=None,
                    message=f"{rid}: missing producer_session_id",
                )
            )
            continue
        if prod == ver:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/self-approved",
                    path=relpath,
                    line=None,
                    message=f"{rid}: verifier_session_id must differ from producer_session_id",
                )
            )
            continue
        kind = str(rule.get("kind", "")).strip()
        if kind not in VALID_RULE_KINDS:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="auditor/invalid-kind",
                    path=relpath,
                    line=None,
                    message=f"{rid}: unknown kind {kind!r}",
                )
            )
            continue
        active.append(rule)
    return active, findings


def _validate_exceptions(root: Path, rules: list[dict]) -> list[Finding]:
    path = root / EXCEPTIONS_PATH
    if not path.is_file():
        return []
    relpath = rel(root, path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [
            Finding(
                scanner="auditor_rules",
                rule="exceptions/invalid-json",
                path=relpath,
                line=None,
                message=f"invalid exceptions.json: {exc}",
            )
        ]
    items = data.get("exceptions", []) if isinstance(data, dict) else []
    findings: list[Finding] = []
    if len(items) > MAX_ACTIVE_EXCEPTIONS:
        findings.append(
            Finding(
                scanner="auditor_rules",
                rule="exceptions/cap-exceeded",
                path=relpath,
                line=None,
                message=f"exceptions count {len(items)} exceeds cap {MAX_ACTIVE_EXCEPTIONS}",
            )
        )
    denials = [r for r in rules if r.get("kind") == "exception_denial"]
    cur_round = _current_round(root)
    for idx, exc in enumerate(items):
        if not isinstance(exc, dict):
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="exceptions/invalid-entry",
                    path=relpath,
                    line=None,
                    message=f"exc[{idx}]: exception entry must be an object",
                )
            )
            continue
        eid = str(exc.get("id", f"exc[{idx}]"))
        missing = [f for f in REQUIRED_EXCEPTION_FIELDS if exc.get(f) in (None, "")]
        if missing:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="exceptions/missing-metadata",
                    path=relpath,
                    line=None,
                    message=f"{eid}: missing required metadata fields {missing}",
                )
            )
        prod = str(exc.get("producer_session_id", "")).strip()
        ver = str(exc.get("verifier_session_id", "")).strip()
        role = str(exc.get("verifier_role", exc.get("author_role", ""))).strip()
        if not ver or not prod or ver == prod:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="exceptions/self-approved",
                    path=relpath,
                    line=None,
                    message=f"{eid}: verifier and producer session ids must be non-empty and distinct",
                )
            )
        if role not in ALLOWED_AUTHOR_ROLES:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="exceptions/unauthorized-role",
                    path=relpath,
                    line=None,
                    message=f"{eid}: verifier_role {role!r} not in {sorted(ALLOWED_AUTHOR_ROLES)}",
                )
            )
        exp = exc.get("expires_at_round")
        if not isinstance(exp, int):
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="exceptions/missing-expiry",
                    path=relpath,
                    line=None,
                    message=f"{eid}: expires_at_round integer is mandatory",
                )
            )
        elif cur_round > 0 and exp < cur_round:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="exceptions/expired",
                    path=relpath,
                    line=None,
                    message=f"{eid}: expires_at_round={exp} < current_round={cur_round}",
                )
            )
        elif cur_round > 0 and exp > cur_round + MAX_EXPIRY_WINDOW_ROUNDS:
            findings.append(
                Finding(
                    scanner="auditor_rules",
                    rule="exceptions/expiry-too-far",
                    path=relpath,
                    line=None,
                    message=f"{eid}: expires_at_round={exp} exceeds current_round+20 ({cur_round + 20})",
                )
            )
        rid = str(exc.get("rule_id", "")).strip()
        ph = str(exc.get("phrase_sha256", "")).strip().lower()
        for d in denials:
            trid = str(d.get("target_rule_id", "")).strip()
            tpat = str(d.get("pattern", "")).strip().lower()
            if (not trid or trid == rid) and (not tpat or tpat == ph):
                findings.append(
                    Finding(
                        scanner="auditor_rules",
                        rule="exceptions/denied-by-auditor",
                        path=relpath,
                        line=None,
                        message=f"{eid}: blocked by auditor exception_denial {d.get('id')}",
                    )
                )
    return findings


def _apply_rules_to_forms(root: Path, rules: list[dict]) -> list[Finding]:
    forms_dir = root / FORMS_DIR
    if not forms_dir.is_dir() or not rules:
        return []
    content_rules = [r for r in rules if r.get("kind") != "exception_denial"]
    if not content_rules:
        return []
    findings: list[Finding] = []
    for path in sorted(forms_dir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        relpath = rel(root, path)
        phrases = _extract_negation_phrases(data)
        for rule in content_rules:
            rid = str(rule.get("id", "auditor-rule"))
            kind = str(rule.get("kind", ""))
            pattern = str(rule.get("pattern", ""))
            prefixes = rule.get("target_prefixes")
            if not _matches_prefix(path.name, prefixes):
                continue
            if kind == "form_ban":
                if pattern and pattern in path.name and phrases:
                    findings.append(
                        Finding(
                            scanner="auditor_rules",
                            rule=f"auditor/{rid}",
                            path=relpath,
                            line=None,
                            message=f"form banned by auditor rule {rid}: {rule.get('reason', '')}",
                        )
                    )
                continue
            for phrase in phrases:
                low = " ".join(phrase.lower().split())
                if kind in ("banned_phrase", "cross_class_block"):
                    if pattern and pattern.lower() in low:
                        findings.append(
                            Finding(
                                scanner="auditor_rules",
                                rule=f"auditor/{rid}",
                                path=relpath,
                                line=None,
                                message=f"blocked by auditor rule {rid}: {phrase!r}",
                            )
                        )
                elif kind == "banned_regex":
                    try:
                        if pattern and re.search(pattern, phrase, re.I):
                            findings.append(
                                Finding(
                                    scanner="auditor_rules",
                                    rule=f"auditor/{rid}",
                                    path=relpath,
                                    line=None,
                                    message=f"blocked by auditor regex {rid}: {phrase!r}",
                                )
                            )
                    except re.error as exc:
                        findings.append(
                            Finding(
                                scanner="auditor_rules",
                                rule="auditor/invalid-regex",
                                path=str(AUDITOR_RULES_PATH),
                                line=None,
                                message=f"{rid}: invalid regex {pattern!r}: {exc}",
                            )
                        )
    return findings


def scan(root: Path) -> list[Finding]:
    rules, findings = _validate_and_collect_rules(root)
    findings.extend(_validate_exceptions(root, rules))
    findings.extend(_apply_rules_to_forms(root, rules))
    return findings


SCANNER = Scanner(
    name="auditor_rules",
    description="enforce auditor/meta_audit/manager rules and exceptions governance",
    run=scan,
)
