"""CLI helper for authorized auditor/meta_audit/manager rule management.

Usage: python3 -m classifier.tools.auditor_rules {list,add,verify}."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from classifier.scanners.content.auditor_rules import (
    ALLOWED_AUTHOR_ROLES,
    ATTESTATIONS_PATH,
    AUDITOR_LOCK_PATH,
    AUDITOR_RULES_PATH,
    VALID_RULE_KINDS,
    scan,
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cmd_list(root: Path) -> int:
    path = root / AUDITOR_RULES_PATH
    if not path.is_file():
        print("auditor_rules.json missing")
        return 1
    data = json.loads(path.read_text(encoding="utf-8"))
    for rule in data.get("rules", []):
        print(f"{rule.get('id')} [{rule.get('kind')}] role={rule.get('author_role')} pattern={rule.get('pattern')!r}")
    print(f"total={len(data.get('rules', []))}")
    return 0


def cmd_add(root: Path, args: argparse.Namespace) -> int:
    if args.author_role not in ALLOWED_AUTHOR_ROLES:
        print(f"ERROR: author_role must be in {sorted(ALLOWED_AUTHOR_ROLES)}")
        return 1
    if not args.producer_session_id:
        print("ERROR: producer_session_id must be non-empty")
        return 1
    if not args.verifier_session_id or args.verifier_session_id == args.producer_session_id:
        print("ERROR: verifier_session_id must be non-empty and != producer_session_id")
        return 1
    if args.kind not in VALID_RULE_KINDS:
        print(f"ERROR: kind must be in {sorted(VALID_RULE_KINDS)}")
        return 1

    rules_path = root / AUDITOR_RULES_PATH
    data = json.loads(rules_path.read_text(encoding="utf-8"))
    rule = {
        "id": args.id,
        "kind": args.kind,
        "pattern": args.pattern,
        "target_prefixes": [p.strip() for p in args.target_prefixes.split(",") if p.strip()],
        "severity": "error",
        "enabled": True,
        "reason": args.reason,
        "author_role": args.author_role,
        "verifier_session_id": args.verifier_session_id,
        "producer_session_id": args.producer_session_id,
        "added_at_round": args.round,
    }
    if args.target_rule_id:
        rule["target_rule_id"] = args.target_rule_id
    data.setdefault("rules", []).append(rule)
    rules_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    new_sha = _sha256(rules_path)
    lock_path = root / AUDITOR_LOCK_PATH
    lock = {
        "schema_version": "1.0.0",
        "auditor_rules_sha256": new_sha,
        "locked_at_round": args.round,
    }
    lock_path.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.record_attestation:
        # Attestations live in the dedicated store, never in the
        # rounds ledger: a partial row appended there corrupts the
        # ledger schema the gate enforces.
        store_path = root / ATTESTATIONS_PATH
        store_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "auditor_rules_sha256": new_sha,
            "author_role": args.author_role,
            "verifier_session_id": args.verifier_session_id,
            "producer_session_id": args.producer_session_id,
            "rule_id": args.id,
        }
        with store_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, sort_keys=True) + "\n")
    print(f"added {args.id} sha256={new_sha}")
    return 0


def cmd_verify(root: Path) -> int:
    findings = scan(root)
    for f in findings:
        print(f"FAIL [{f.rule}] {f.path}: {f.message}")
    print(f"auditor_rules verify: {'PASS' if not findings else 'FAIL'} findings={len(findings)}")
    return 0 if not findings else 1


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path("."))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("verify")
    pa = sub.add_parser("add")
    pa.add_argument("--id", required=True)
    pa.add_argument("--kind", required=True, choices=sorted(VALID_RULE_KINDS))
    pa.add_argument("--pattern", required=True)
    pa.add_argument("--target-prefixes", default="*")
    pa.add_argument("--target-rule-id", default="")
    pa.add_argument("--reason", required=True)
    pa.add_argument("--author-role", required=True)
    pa.add_argument("--verifier-session-id", required=True)
    pa.add_argument("--producer-session-id", required=True)
    pa.add_argument("--round", type=int, default=200)
    pa.add_argument("--record-attestation", action="store_true")
    args = p.parse_args()
    if args.cmd == "list":
        return cmd_list(args.root)
    if args.cmd == "verify":
        return cmd_verify(args.root)
    return cmd_add(args.root, args)


if __name__ == "__main__":
    raise SystemExit(main())
