"""The UNPINNED_FY exception registry (CHECKLIST 11.R11): a
pricing record, not an override — an entry admits an unpinned
rule only by carrying its leakage pricing, which consumers
validate from this one home; there is no second copy."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UnpinnedFyEntry:
    """One registered admission: the rule it names and the
    leakage pricing that admits its unpinned form."""

    rule_id: str
    frame: str
    leakage: str
    pricing_artifact: str


ENTRIES: tuple[UnpinnedFyEntry, ...] = ()


def entry_for(rule_id: str) -> UnpinnedFyEntry | None:
    """The entry naming this rule, or None."""
    for entry in ENTRIES:
        if entry.rule_id == rule_id:
            return entry
    return None


def entry_problems(entry: UnpinnedFyEntry) -> tuple[str, ...]:
    """Pricing-content validation: the ways this entry fails to
    carry pricing. An entry with any problem admits nothing; a
    bare name with no measurement behind it is not pricing."""
    problems: list[str] = []
    if not isinstance(entry, UnpinnedFyEntry):
        return ("entry is not an UnpinnedFyEntry record",)
    if not entry.rule_id.strip():
        problems.append("entry names no rule")
    if not entry.frame.strip():
        problems.append("no frame priced on")
    if not entry.leakage.strip():
        problems.append("no leakage measured or bounded")
    elif not any(ch.isdigit() for ch in entry.leakage):
        problems.append("leakage carries no measured or bounded value")
    if not entry.pricing_artifact.strip():
        problems.append("no pricing artifact of record")
    return tuple(problems)


def admission_for(rule_id: str) -> UnpinnedFyEntry | None:
    """The entry admitting this rule, or None: no entry names
    it, or its entry's pricing content does not validate."""
    entry = entry_for(rule_id)
    if entry is None or entry_problems(entry):
        return None
    return entry
