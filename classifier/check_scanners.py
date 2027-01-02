"""Gate adapter for policy scanners registered in ALL_SCANNERS.

Ratchets grandfathered legacy debt while failing closed on new violations."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from classifier.scanners.base import SEVERITY_ERROR
from classifier.scanners.registry import ALL_SCANNERS

ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = Path("classifier/config/legacy_baseline.json")
LEDGER_PATH = Path("classifier/rounds/ledger.jsonl")

# Pinned SHA-256 of legacy_baseline.json: any edit to the baseline
# that does not update this pin in the same commit fails closed.
# Regenerating the baseline means recomputing the pin here.
BASELINE_PINNED_SHA256 = "75dcfe638d132c3c68ea128b1ef4d61eb7e68a26ab38031c0f68b8696f04a4b0"

FAILING = frozenset(
    {
        "denylist",
        "literal",
        "live_specifics",
        "tracking",
        "length",
        "path_discipline",
        "negation_semantics",
        "cross_class",
        "auditor_rules",
    }
)
FINDINGS = frozenset(
    {
        "living_dates",
        "portability",
        "prose_length",
        "restatement",
        "infra_paths",
        "typographic_separators",
    }
)

# Scanners whose grandfathered legacy debt may be ratcheted via legacy_baseline.json.
# Note: auditor_rules, denylist, and literal are NEVER ratcheted.
RATCHET_SCANNERS = frozenset({"live_specifics", "negation_semantics", "cross_class"})

_BY_NAME = {scanner.name: scanner for scanner in ALL_SCANNERS}


def _location(finding) -> str:
    if finding.line is None:
        return finding.path
    return f"{finding.path}:{finding.line}"


def finding_key(finding) -> str:
    """Stable SHA-256 ratchet key for a finding."""
    payload = f"{finding.scanner}|{finding.rule}|{finding.path}|{finding.message}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def _current_round(root: Path) -> int:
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


def _baseline_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _baseline_pin_problem(root: Path) -> list[str]:
    """Fail closed when the tree's own baseline differs from its pin.

    The pin binds only the real tree (root == ROOT); fixture roots
    in tests carry their own baselines as scaffolding."""
    if Path(root).resolve() != ROOT:
        return []
    path = root / BASELINE_PATH
    if not path.is_file():
        return ["legacy_baseline.json missing (fail-closed): the pinned baseline is part of the gate"]
    if _baseline_sha256(path) != BASELINE_PINNED_SHA256:
        return [
            "legacy_baseline.json hash differs from BASELINE_PINNED_SHA256 "
            "in check_scanners.py (fail-closed): a baseline edit must ride "
            "a pin update in the same commit"
        ]
    return []


def _load_baseline_state(root: Path, scanner_name: str) -> tuple[set[str], int | None, list[str]]:
    """Return (allowed_keys, baseline_count, baseline_problems)."""
    if scanner_name not in RATCHET_SCANNERS:
        return set(), None, []
    path = root / BASELINE_PATH
    if not path.is_file():
        return set(), None, _baseline_pin_problem(root)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return set(), None, [f"legacy_baseline.json invalid: {exc}"]
    if not isinstance(data, dict):
        return set(), None, ["legacy_baseline.json must be an object"]
    problems: list[str] = _baseline_pin_problem(root)
    cur_round = _current_round(root)
    exp = data.get("expires_at_round")
    if isinstance(exp, int) and cur_round > 0 and exp < cur_round:
        problems.append(
            f"legacy_baseline.json expired: expires_at_round={exp} < current_round={cur_round}"
        )
    buckets = data.get("scanner_keys", {}) if isinstance(data.get("scanner_keys"), dict) else {}
    raw = buckets.get(scanner_name, [])
    keys = set(raw) if isinstance(raw, list) else set()
    counts_map = data.get("scanner_counts", {}) if isinstance(data.get("scanner_counts"), dict) else {}
    meta = counts_map.get(scanner_name)
    base_count = meta.get("total") if isinstance(meta, dict) and isinstance(meta.get("total"), int) else None
    return keys, base_count, problems


def _run(name: str, root: Path = ROOT) -> list[str]:
    scanner = _BY_NAME[name]
    try:
        findings = scanner.run(root)
    except Exception as exc:
        return [f"policy scanner {name} cannot run: {exc}"]
    if name in FINDINGS:
        for finding in findings:
            label = "CONVICT" if finding.severity == SEVERITY_ERROR else "NOTICE"
            print(
                f"{label}    policy-{name}: {_location(finding)}"
                f" - [{finding.rule}] {finding.message}"
            )
        counts = Counter(f.rule for f in findings)
        detail = " ".join(f"{rule}={n}" for rule, n in sorted(counts.items()))
        print(f"DIAG       policy-{name}: total={len(findings)} {detail}".rstrip())
        return []
    baseline_keys, base_count, problems = _load_baseline_state(root, name)
    error_findings = [f for f in findings if f.severity == SEVERITY_ERROR]
    if base_count is not None and len(error_findings) > base_count:
        problems.append(
            f"policy-{name} violation count grew vs legacy_baseline.json "
            f"({len(error_findings)} > {base_count})"
        )
    grandfathered = 0
    for finding in findings:
        if finding.severity != SEVERITY_ERROR:
            print(
                f"NOTICE     policy-{name}: {_location(finding)}"
                f" - [{finding.rule}] {finding.message}"
            )
            continue
        if baseline_keys and finding_key(finding) in baseline_keys:
            grandfathered += 1
            continue
        problems.append(
            f"{_location(finding)}: [{finding.rule}] {finding.message}"
        )
    if grandfathered:
        print(
            f"DIAG       policy-{name}: grandfathered={grandfathered} "
            f"new={len(problems)}"
        )
    return problems


def _make_check(name: str):
    def check() -> list[str]:
        return _run(name)

    check.__name__ = f"check_policy_{name}"
    return check


def scanner_checks() -> list[tuple[str, int, object]]:
    """Auto-discovered (check_name, step, callable) list from ALL_SCANNERS."""
    out = []
    for scanner in ALL_SCANNERS:
        check_name = f"policy-{scanner.name.replace('_', '-')}"
        out.append((check_name, 6, _make_check(scanner.name)))
    return out


check_policy_denylist = _make_check("denylist")
check_policy_literal = _make_check("literal")
check_policy_living_dates = _make_check("living_dates")
check_policy_portability = _make_check("portability")
check_policy_prose_length = _make_check("prose_length")
check_policy_restatement = _make_check("restatement")
check_policy_tracking = _make_check("tracking")
check_policy_live_specifics = _make_check("live_specifics")
check_policy_infra_paths = _make_check("infra_paths")
check_policy_typographic_separators = _make_check("typographic_separators")
check_policy_path_discipline = _make_check("path_discipline")
check_policy_length = _make_check("length")
check_policy_negation_semantics = _make_check("negation_semantics")
check_policy_cross_class = _make_check("cross_class")
check_policy_auditor_rules = _make_check("auditor_rules")
