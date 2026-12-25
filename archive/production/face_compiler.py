"""Face compiler for the EFTS rule face (CHECKLIST 11.R11).
FAIL (default) refuses a face carrying any invalid rule, naming
every one; WARN_OVERRIDE excludes invalid rules onto the artifact.
Validity is consumed from its owning audits/scanners, not defined here."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from enum import StrEnum

from production.efts_pure_scorer import ENear, EPhrase, EToken


class ValidityMode(StrEnum):
    FAIL = "fail"
    WARN_OVERRIDE = "warn-override"


@dataclass(frozen=True, slots=True)
class RuleViolation:
    rule_id: str
    risk_class: str
    invalidity_class: str
    reason: str


class InvalidFaceError(Exception):
    """A face compiled under FAIL carrying at least one invalid
    rule; .violations is the full list, never the first hit."""

    def __init__(self, violations: tuple[RuleViolation, ...]) -> None:
        self.violations = violations
        lines = "\n".join(
            f"  {v.risk_class}:{v.rule_id} [{v.invalidity_class}] {v.reason}"
            for v in violations
        )
        super().__init__(f"invalid face: {len(violations)} violation(s)\n{lines}")


def _leg_dump(leg) -> list:
    if isinstance(leg, EToken):
        return ["token", leg.token]
    if isinstance(leg, EPhrase):
        return ["phrase", leg.text]
    if isinstance(leg, ENear):
        return ["near", leg.left, leg.right, leg.width, leg.ordered]
    raise TypeError(f"unrecognized leg type: {type(leg)!r}")


def _query_dump(query) -> dict:
    return {
        "legs": [_leg_dump(leg) for leg in query.legs],
        "or_series": list(query.or_series),
    }


def _rule_dump(rule) -> dict:
    return {
        "rule_id": rule.rule_id,
        "risk_class": rule.risk_class,
        "pos": _query_dump(rule.pos),
        "neg": [_query_dump(q) for q in rule.neg],
        "tier": rule.tier,
        "era_max": rule.era_max,
        "min_hits": rule.min_hits,
        "local_neg": [_query_dump(q) for q in rule.local_neg],
        "local_neg_win": rule.local_neg_win,
    }


@dataclass(frozen=True, slots=True)
class CompiledFace:
    """The compiled artifact: the face that stands, the mode it
    compiled under, the exclusion record, and the registry
    admissions: standing rules admitted on priced leakage (11.R11)."""

    rules_by_class: dict[str, tuple]
    mode: ValidityMode
    exclusions: tuple[RuleViolation, ...] = ()
    admissions: tuple[dict, ...] = ()

    def rule_ids(self) -> dict[str, list[str]]:
        return {
            rc: [r.rule_id for r in rules] for rc, rules in self.rules_by_class.items()
        }

    def face_dump(self) -> str:
        """Canonical serialization of the compiled face alone:
        byte-identical for the same face under either mode."""
        face = {
            rc: [_rule_dump(r) for r in rules]
            for rc, rules in self.rules_by_class.items()
        }
        return json.dumps(face, sort_keys=True, separators=(",", ":"))

    def artifact(self) -> dict:
        return {
            "mode": self.mode.value,
            "exclusions": [
                {
                    "rule_id": v.rule_id,
                    "risk_class": v.risk_class,
                    "invalidity_class": v.invalidity_class,
                    "reason": v.reason,
                }
                for v in self.exclusions
            ],
            "registry_admissions": [dict(a) for a in self.admissions],
            "classes": self.rule_ids(),
        }

    def artifact_json(self) -> str:
        return json.dumps(self.artifact(), indent=2, sort_keys=True)


def _hygiene_violations(rule) -> list[tuple[str, str]]:
    from tools.scanners.audits.audit_extended_hygiene import rule_violations

    return rule_violations(rule)


def _registry_admission(rule):
    from tools.scanners.audits.audit_extended_hygiene import (
        registry_admission,
    )

    return registry_admission(rule)


def _width_violations(rule) -> list[tuple[str, str]]:
    from tools.scanners.audits.audit_gate_violations import (
        enear_width_offenders,
    )

    return [
        (
            "ENEAR_WIDTH_GT8",
            f"ENear({leg.left!r}, {leg.right!r}, {leg.width}) exceeds "
            "the width ceiling 8 (§10.11 Form B)",
        )
        for leg in enear_width_offenders(rule)
    ]


def _sentence_violations(rule) -> list[tuple[str, str]]:
    from tools.scanners.mechanics.sentence_level import rule_violations

    return rule_violations(rule)


def default_validators() -> tuple:
    """The standing validity surface, resolved lazily so importing
    this module never imports the owners first. Each validator
    maps one rule to (class, reason) pairs under its owner."""
    return (_hygiene_violations, _width_violations, _sentence_violations)


def compile_face(
    rules_by_class,
    mode: ValidityMode = ValidityMode.FAIL,
    *,
    validators=None,
) -> CompiledFace:
    """Compile a candidate face (RULES_BY_CLASS shape) under a mode:
    FAIL raises naming every invalid rule; WARN_OVERRIDE excludes
    them onto the artifact's exclusion record."""
    mode = ValidityMode(mode)
    if validators is None:
        validators = default_validators()
    violations: list[RuleViolation] = []
    admissions: list[dict] = []
    kept: dict[str, tuple] = {}
    for rc, rules in rules_by_class.items():
        kept_rules = []
        for rule in rules:
            found = [
                RuleViolation(rule.rule_id, rc, cls, reason)
                for validate in validators
                for cls, reason in validate(rule)
            ]
            if found:
                violations.extend(found)
            else:
                kept_rules.append(rule)
                entry = _registry_admission(rule)
                if entry is not None:
                    admissions.append(
                        {
                            "rule_id": rule.rule_id,
                            "risk_class": rc,
                            "frame": entry.frame,
                            "leakage": entry.leakage,
                            "pricing_artifact": entry.pricing_artifact,
                        }
                    )
        kept[rc] = tuple(kept_rules)
    if violations and mode is ValidityMode.FAIL:
        raise InvalidFaceError(tuple(violations))
    return CompiledFace(
        rules_by_class=kept,
        mode=mode,
        exclusions=tuple(violations) if mode is ValidityMode.WARN_OVERRIDE else (),
        admissions=tuple(admissions),
    )


def load_standing_face(mode: ValidityMode = ValidityMode.FAIL) -> CompiledFace:
    """Compile the assembled standing face (production.efts_pure_rules
    .RULES_BY_CLASS) under a mode."""
    from production.efts_pure_rules import RULES_BY_CLASS

    return compile_face(RULES_BY_CLASS, mode)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mode",
        choices=[m.value for m in ValidityMode],
        default=ValidityMode.FAIL.value,
        help="validity mode (default: fail)",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="write the compiled artifact JSON to this path",
    )
    args = parser.parse_args(argv)
    try:
        face = load_standing_face(ValidityMode(args.mode))
    except InvalidFaceError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(face.artifact_json() + "\n")
        total = sum(len(v) for v in face.rule_ids().values())
        print(
            f"compiled {total} rule(s) under mode={face.mode.value}; "
            f"{len(face.exclusions)} exclusion(s); artifact at {args.out}"
        )
    else:
        print(face.artifact_json())
    return 0


if __name__ == "__main__":
    sys.exit(main())
