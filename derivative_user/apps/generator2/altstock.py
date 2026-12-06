"""The alt template stock, carried literally (plan step 6i).
`data/altstock.json` carries every pattern and slot list from the
source modules literally; expansion products are carried on their
constituents, accounted per group under `products` and `dropped`.
"""

from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass

from derivative_user.apps.generator2.paths import DATA_DIR

_DATA = DATA_DIR / "altstock.json"
_SLOTS = DATA_DIR / "slots.json"
_SLOT_RE = re.compile(r"\{([a-z_][a-z0-9_]*)\}")
_MAX_DEPTH = 8

# Name variants the union-namespace lookup tries for a slot, after
# the exact name: the source naming habits and gap-closure entries
# mapping dead-ending slots to the carried list that sources them.
_MANUAL = {
    "connector": "amount_connectors",
    "commodity": "commodities",
    "verb": "hedge_use_verbs",
    "industry": "industries",
    "major_currency": "currencies",
    "unit": "volume_units",
    "segment_names": "geographies",
    "city": "cities",
    "materiality": "materiality_levels",
    "agency": "rating_agencies",
    "agency2": "rating_agencies",
    "rating": "credit_ratings",
    "rating2": "credit_ratings",
    "outlook": "rating_outlooks",
    "metric": "hedge_metrics",
    "risk_item": "risk_items_derivative",
    "topic": "hedge_topics",
    "disclosure_topic": "hedge_topics",
    "topics": "forward_looking_topics",
    "bs_reason": "balance_sheet_reasons",
    "court_name": "courts",
    "lawsuit_allegation": "allegations",
    "adoption_method": "shared_adoption_methods",
    "policy_feature": "general_additional_features",
    "standard_purpose": "shared_purposes",
    "gain_loss": "gain_loss_indicators",
    "assess_verb": "assessment_verbs",
    "increase_decrease": "change_directions",
    "p_metric": "performance_metrics",
    "words": "forward_looking_words",
    "rating3": "credit_ratings",
    "disclosure_topic2": "hedge_topics",
    "currency2": "currencies",
    "method": "effectiveness_methods",
    "location": "balance_sheet_locations",
    "policy_description": "general_descriptions",
    "standard_description": "general_descriptions",
    "hedge_description": "hedging_descriptions",
    "transition_feature": "shared_transition_features",
    "regulatory_agencies": "regulators",
    "insurance_coverage_types": "coverage_types",
    "intangible_type_examples": "intangible_types",
    "tax_sources_examples": "tax_sources",
    "asset_reason": "other_asset_reasons",
    "currency3": "currencies",
    "agency3": "rating_agencies",
    "hedge_feature": "hedging_additional_features",
    "gen_swap": "swap_types",
}


@dataclass(frozen=True)
class AltGroup:
    """One source module's carried stock."""

    id: str
    source: str
    entries: dict
    pattern_entries: tuple[str, ...]
    products: tuple[dict, ...]
    dropped: tuple[dict, ...]
    entry_slots: dict


def _load() -> dict:
    return json.loads(_DATA.read_text(encoding="utf-8"))


def load_alt_groups() -> dict[str, AltGroup]:
    """The carried alt stock, one group per source module."""
    data = _load()
    groups: dict[str, AltGroup] = {}
    for record in data["groups"]:
        group = AltGroup(
            id=record["id"],
            source=record["source"],
            entries=record["entries"],
            pattern_entries=tuple(record["pattern_entries"]),
            products=tuple(record["products"]),
            dropped=tuple(record["dropped"]),
            entry_slots=record.get("entry_slots", {}),
        )
        if group.id in groups:
            raise ValueError(f"duplicate alt group {group.id!r}")
        groups[group.id] = group
    return groups


def load_alt_fragments() -> dict:
    """The builders in-code string stock, per source module.
    Some alt builders hold sentence patterns only as string constants
    inside the function body; the fragments are that stock, literal."""
    return _load()["fragments"]


class _Resolver:
    def __init__(self, data: dict, fill: dict, rng: random.Random):
        self.data = data
        self.fill = fill
        self.rng = rng
        self.groups = {g["id"]: g for g in data["groups"]}
        # The union namespace: every group's entries by name, then
        # the slots.json closed lists (common.py's home).
        self.index: dict[str, object] = {}
        for group in data["groups"]:
            for name, value in group["entries"].items():
                self.index.setdefault(name, value)
        slots = json.loads(_SLOTS.read_text(encoding="utf-8"))
        for name, value in slots.items():
            if isinstance(value, list):
                self.index.setdefault(name, value)

    def draw_value(self, value, group_id: str, entry: str, depth: int) -> str:
        if isinstance(value, str):
            return self.substitute(value, group_id, entry, depth)
        if isinstance(value, list):
            return self.draw_value(self.rng.choice(value), group_id, entry, depth)
        if isinstance(value, dict):
            key = self.rng.choice(sorted(value))
            return self.draw_value(value[key], group_id, entry, depth)
        return str(value)

    def draw_entry(self, name: str, group_id: str, depth: int) -> str | None:
        value = self.index.get(name)
        if value is None:
            return None
        return self.draw_value(value, group_id, name, depth)

    def placeholder_values(self, group_id: str, slot: str) -> list | None:
        key = "{" + slot + "}"
        group = self.groups[group_id]
        local = group["entries"].get("placeholder_map")
        if isinstance(local, dict) and key in local:
            return local[key]
        named = self.data["placeholder_maps"].get(group_id, {}).get(key)
        if named is not None:
            value = self.index.get(named)
            return value if isinstance(value, list) else None
        return None

    def resolve(self, slot: str, group_id: str, entry: str, depth: int) -> str | None:
        if slot in self.fill:
            return self.fill[slot]
        entry_slots = self.groups[group_id].get("entry_slots", {}).get(entry, {})
        if slot in entry_slots:
            return self.draw_source(entry_slots[slot], group_id, depth)
        values = self.placeholder_values(group_id, slot)
        if values:
            return self.draw_value(self.rng.choice(values), group_id, entry, depth)
        for name in (slot, _MANUAL.get(slot), slot + "_templates", slot + "s"):
            if name and name in self.index:
                return self.draw_entry(name, group_id, depth)
        return None

    def draw_source(self, source, group_id: str, depth: int) -> str | None:
        if isinstance(source, str) and source.startswith("inline:"):
            fn, _, list_name = source[len("inline:") :].rpartition(".")
            lists = self.data["inline_phrases"].get(fn, {})
            if list_name in lists:
                return self.draw_value(
                    self.rng.choice(lists[list_name]), group_id, "", depth
                )
            return None
        if isinstance(source, str):
            return self.draw_entry(source, group_id, depth)
        if isinstance(source, list):  # union: draw an entry, then a value
            return self.draw_entry(self.rng.choice(source), group_id, depth)
        if isinstance(source, dict) and "join" in source:  # "{a} {b}" form
            parts = [self.draw_entry(name, group_id, depth) for name in source["join"]]
            if any(part is None for part in parts):
                return None
            return " ".join(parts)
        return None

    def substitute(self, text: str, group_id: str, entry: str, depth: int) -> str:
        if depth > _MAX_DEPTH or "{" not in text:
            return text

        def repl(match: re.Match) -> str:
            resolved = self.resolve(match.group(1), group_id, entry, depth + 1)
            return resolved if resolved is not None else match.group(0)

        return _SLOT_RE.sub(repl, text)


def render(
    group_id: str,
    entry: str,
    seed: int,
    fill: dict | None = None,
) -> str:
    """Draw one rendered template from a carried pattern entry.
    Deterministic in the seed. `fill` supplies composer slots; other
    slots resolve recursively from the carried stock where sourced."""
    data = _load()
    groups = {g["id"]: g for g in data["groups"]}
    if group_id not in groups:
        raise ValueError(
            f"unknown alt group {group_id!r}; the inventory is {sorted(groups)}"
        )
    group = groups[group_id]
    if entry not in group["entries"]:
        raise ValueError(f"alt group {group_id!r} carries no entry {entry!r}")
    resolver = _Resolver(data, fill or {}, random.Random(seed))
    return resolver.draw_value(group["entries"][entry], group_id, entry, 0)
