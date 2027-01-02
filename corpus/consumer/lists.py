"""The compiled word lists as the consumer reads them: data, under a
set manifest, with the set hash as the list-set identity. Each file
the manifest names is verified against its per-file sha256 before it
is read; a mismatch is refused by name."""

from __future__ import annotations

import hashlib
import json
import pathlib
import re

from corpus.producer import tokenize as tokenize_mod


def default_lists_dir():
    """The standing compiled set's directory: the lists package
    data inside classifier/querytree, derived from that package's
    own module home, not from a root climb."""
    from classifier.querytree import trie as trie_mod

    return pathlib.Path(trie_mod.__file__).resolve().parent / "lists"


def entry_tokens(text):
    """One list entry's text rendered to the corpus token form:
    lowercased word forms, numbers kept whole, currency signs as their
    own tokens. Corpus text is never tokenized here."""
    return tuple(tokenize_mod.tokens_of(text))


class Entry:
    """One matchable list entry: its identity, its category, its
    declared form, its token tuple (plain and template entries) or
    its compiled regex (regex entries), and its slot assignments."""

    __slots__ = ("entry_id", "category", "form", "text", "tokens",
                 "pattern", "slot_assignments")

    def __init__(self, entry_id, category, form, text, tokens=None,
                 pattern=None, slot_assignments=()):
        self.entry_id = entry_id
        self.category = category
        self.form = form
        self.text = text
        self.tokens = tokens
        self.pattern = pattern
        self.slot_assignments = tuple(slot_assignments)


class ListSet:
    """The compiled list set under its identity: the matchable
    entries in deterministic order, and the counts of each form."""

    def __init__(self, identity, entries, skipped_empty):
        self.identity = identity
        self.entries = tuple(entries)
        self.skipped_empty = skipped_empty

    def counts(self):
        out = {"plain": 0, "regex": 0, "template": 0}
        for entry in self.entries:
            out[entry.form] = out.get(entry.form, 0) + 1
        out["total"] = len(self.entries)
        out["skipped_empty"] = self.skipped_empty
        return out

    def trie_patterns(self):
        """Pattern id to token tuple for the trie matcher: the
        plain and template entries. Distinct entries may share one
        token tuple; each keeps its own identity and hit."""
        return {
            entry.entry_id: entry.tokens
            for entry in self.entries
            if entry.tokens
        }

    def regex_entries(self):
        return tuple(
            entry for entry in self.entries if entry.pattern is not None
        )

    def by_id(self):
        return {entry.entry_id: entry for entry in self.entries}


def _slot_assignments(files_data):
    """(category, entry text) to slot names, from the slot
    declarations that carry a filler list."""
    assignments = {}
    for data in files_data:
        if data.get("category") != "slots":
            continue
        for slot in data.get("slots", ()):
            fillers = slot.get("fillers") or ()
            if not fillers:
                continue
            category = slot["filler_set"].split(" (")[0]
            for filler in fillers:
                assignments.setdefault((category, filler), []).append(
                    slot["name"]
                )
    return assignments


def load_list_set(lists_dir=None):
    """Load and verify the compiled list set at lists_dir (the
    branch's standing set by default) and return its ListSet."""
    lists_dir = pathlib.Path(lists_dir or default_lists_dir())
    manifest = json.loads((lists_dir / "manifest.json").read_text())
    identity = manifest.get("set_hash")
    if not identity:
        raise ValueError("list set manifest carries no set_hash")
    files_data = []
    for name in sorted(manifest["files"]):
        data_bytes = (lists_dir / name).read_bytes()
        digest = hashlib.sha256(data_bytes).hexdigest()
        if digest != manifest["files"][name]:
            raise ValueError("list file sha256 mismatch: " + name)
        files_data.append(json.loads(data_bytes))
    assignments = _slot_assignments(files_data)
    entries = []
    skipped_empty = 0
    for data in files_data:
        category = data.get("category")
        for index, raw in enumerate(data.get("entries", ())):
            text = raw["entry"]
            entry_id = f"{category}:{index:04d}"
            slots = assignments.get((category, text), ())
            if raw["form"] == "regex":
                entries.append(Entry(
                    entry_id, category, "regex", text,
                    pattern=re.compile(text),
                    slot_assignments=slots,
                ))
                continue
            tokens = entry_tokens(text)
            if not tokens:
                skipped_empty += 1
                continue
            entries.append(Entry(
                entry_id, category, "plain", text, tokens=tokens,
                slot_assignments=slots,
            ))
        for template in data.get("templates", ()):
            slots = tuple(
                slot["type"] for slot in template.get("slots") or ()
            )
            phrases = [
                leg["phrase"]
                for leg in (template.get("leaf") or {}).get("legs", ())
                if leg.get("phrase")
            ]
            for leg_index, phrase in enumerate(phrases):
                tokens = entry_tokens(phrase)
                if not tokens:
                    skipped_empty += 1
                    continue
                entry_id = template["id"]
                if len(phrases) > 1:
                    entry_id = f"{template['id']}#{leg_index}"
                entries.append(Entry(
                    entry_id, "templates", "template", phrase,
                    tokens=tokens, slot_assignments=slots,
                ))
    return ListSet(identity, entries, skipped_empty)
