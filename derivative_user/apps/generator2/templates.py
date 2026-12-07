"""Loader for template records (spec §4.1) — data/templates/** only.

Scope and family are derived from the folder path, never listed in
code: a family added under a scope needs no code change. A record
whose declared category disagrees with its folder does not load.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from generator2 import paths
from generator2.records import CategoryMismatch, Provenance, Refusal, load_json

SLOT_KINDS = frozenset(
    {"array", "entity", "paradigm", "state", "era", "derived", "list"}
)
# A `list` slot is the compounded-list form: filled by multiple
# instrument records with distributed prefixing, drawn under the
# conjunction pattern its source names (an intents/patterns id). Its
# proof obligation lives on the StateRecord (state.ListSlotProof).

# The composer-state schema: fields a `state` slot may name. State
# slots are how co-occurrence and consistency are proved, not drawn.
STATE_FIELDS = frozenset(
    {
        "subject_form",
        "persona_name",
        "ticker",
        "fiscal_year",
        "anchor_date",
        "position_form",
        "notional",
        "maturity_date",
        # The auxiliary forms of the bound subject, computed by
        # the composer where the subject is bound (the agreement
        # mechanism's state side): an auxiliary slot reads the
        # form its clause's subject takes, never a fixed word.
        "aux_have",
        "aux_be",
        "aux_be_past",
        "aux_do",
    }
)

# Values an `era` slot may draw from the era register.
ERA_FIELDS = frozenset(
    {
        "subject_forms",
        "standards_citable",
        "table_placement",
        "citation_forms",
        "effective_date_forms",
    }
)

# The standards phase axis: every standards record carries one.
PHASES = frozenset({"announcement", "pending", "adoption", "post"})

# Fixity discipline: a skeleton span is a SLOT or FIXED. A FIXED span
# requires a reason from this closed set plus a citation resolving
# to a checkable source (specimen id / pronouncement id / register
# rule id / mined record id / tagger list / grammar frame name).
FIXITY_REASONS = frozenset(
    {
        "SPECIMEN_LITERAL",
        "TERM_OF_ART",
        "ATTESTED_ONLY",
        "CAPTION",
        "GRAMMAR_FRAME",
    }
)

_SLOT_RE = re.compile(r"\{(\w+)\}")


def skeleton_segments(skeleton: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Split a skeleton into (slot names in order, fixed segments).
    Fixed segments are the literal text outside the placeholders,
    stripped; empty segments drop out."""
    slots: list[str] = []
    fixed: list[str] = []
    pos = 0
    for match in _SLOT_RE.finditer(skeleton):
        segment = skeleton[pos : match.start()].strip()
        if segment:
            fixed.append(segment)
        slots.append(match.group(1))
        pos = match.end()
    tail = skeleton[pos:].strip()
    if tail:
        fixed.append(tail)
    return tuple(slots), tuple(fixed)


def tile_fixed_spans(
    segments: tuple[str, ...], declared_texts: tuple[str, ...]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Tile fixed segments with declared fixed spans, in order.

    A segment may be tiled by several consecutive declared spans
    (a TERM_OF_ART span followed by its GRAMMAR_FRAME terminator
    is the standing case); a declared span may not cross a slot
    boundary. Tiling compares whitespace-squashed text: coverage
    decides which characters are fixed, not their spacing.
    Returns (segments no tiling covers, declared spans left over).
    """

    def squash(text: str) -> str:
        return re.sub(r"\s+", "", text)

    undeclared: list[str] = []
    idx = 0
    for segment in segments:
        target = squash(segment)
        acc = ""
        while len(acc) < len(target) and idx < len(declared_texts):
            acc += squash(declared_texts[idx])
            idx += 1
        if acc != target:
            undeclared.append(segment)
    return tuple(undeclared), tuple(declared_texts[idx:])


@dataclass(frozen=True)
class FixedSpan:
    """One declared fixed span of a skeleton: its text, its fixity
    reason, and its citation."""

    text: str
    reason: str
    citation: str

    @classmethod
    def from_dict(cls, raw: dict) -> FixedSpan:
        reason = str(raw.get("reason", ""))
        if reason not in FIXITY_REASONS:
            raise Refusal(f"fixity reason {reason!r} is not in the closed set")
        citation = str(raw.get("citation", ""))
        if ":" not in citation:
            raise Refusal(
                "a fixed span's citation names its checkable source as <kind>:<id>"
            )
        return cls(
            text=str(raw.get("text", "")).strip(),
            reason=reason,
            citation=citation,
        )


# Named derivations a `derived` slot may name (engine implements).
DERIVATIONS = frozenset({"ticker_from_name", "grouped_instruments"})


@dataclass(frozen=True)
class SlotSpec:
    kind: str
    source: str
    required: bool = True
    filters: dict | None = None

    @classmethod
    def from_dict(cls, raw: dict) -> SlotSpec:
        kind = str(raw.get("kind", ""))
        if kind not in SLOT_KINDS:
            raise Refusal(f"slot kind {kind!r} is not a slot kind")
        return cls(
            kind=kind,
            source=str(raw.get("source", "")),
            required=bool(raw.get("required", True)),
            filters=raw.get("filters"),
        )


@dataclass(frozen=True)
class TemplateRecord:
    id: str
    skeleton: str
    slots: dict[str, SlotSpec]
    classes: tuple[str, ...]
    eras: tuple[str, ...]
    realizes: tuple[str, ...]
    grounds: str
    category: str
    provenance: Provenance
    scope: str = ""
    family: str = ""
    # Standards records carry a phase (announcement / pending /
    # adoption / post); other scopes leave it None.
    phase: str | None = None
    fixed_spans: tuple[FixedSpan, ...] = ()
    # The compositions a record's fixed prose is attested for,
    # where its prose describes one instrument's mechanics or one
    # side's frame (the step-6 fan-in M6/M3 form): a record
    # declaring it is a candidate only for a leg placing one of
    # those compositions — never for a leg placing another, and
    # never for a leg placing none. Records whose prose names its
    # instrument through a slot leave it None.
    attested_instruments: tuple[str, ...] | None = None

    @classmethod
    def from_dict(cls, raw: dict, *, scope: str, family: str) -> TemplateRecord:
        slots = {
            name: SlotSpec.from_dict(spec)
            for name, spec in raw.get("slots", {}).items()
        }
        phase = raw.get("phase")
        if phase is not None and phase not in PHASES:
            raise Refusal(
                f"template {raw.get('id')!r}: phase {phase!r} is not a standards phase"
            )
        fixed_spans = tuple(FixedSpan.from_dict(s) for s in raw.get("fixed_spans", []))
        _, segments = skeleton_segments(str(raw.get("skeleton", "")))
        unreasoned, orphans = tile_fixed_spans(
            segments, tuple(s.text for s in fixed_spans)
        )
        if unreasoned:
            raise Refusal(
                f"template {raw.get('id')!r}: fixed span(s) {list(unreasoned)} "
                "carry no fixity declaration — a span is a slot or a "
                "reasoned, cited fixed span"
            )
        if orphans:
            raise Refusal(
                f"template {raw.get('id')!r}: declared fixed span(s) "
                f"{sorted(orphans)} do not appear in the skeleton"
            )
        for name in slots:
            if f"{{{name}}}" not in str(raw.get("skeleton", "")):
                raise Refusal(
                    f"template {raw.get('id')!r}: slot {name!r} is "
                    "declared but absent from the skeleton"
                )
        return cls(
            id=str(raw["id"]),
            skeleton=str(raw["skeleton"]),
            slots=slots,
            classes=tuple(raw.get("classes", ())),
            eras=tuple(raw.get("eras", ())),
            realizes=tuple(raw.get("realizes", ())),
            grounds=str(raw.get("grounds", "")),
            category=str(raw.get("category", "")),
            provenance=Provenance.from_dict(raw.get("provenance", {})),
            scope=scope,
            family=family,
            phase=phase,
            fixed_spans=fixed_spans,
            attested_instruments=(
                tuple(str(i) for i in raw["attested_instruments"])
                if raw.get("attested_instruments")
                else None
            ),
        )


def category_for_scope(scope: str) -> str:
    """A record's category is its scope's first path segment: the
    class scopes declare themselves, the rest declare their tree."""
    return scope.split("/")[0]


def load_templates(root: Path | None = None) -> dict[str, TemplateRecord]:
    """All template records, indexed by family-qualified id
    ('<scope>/<family>:<record id>'), sorted by id at load."""
    base = root if root is not None else paths.TEMPLATES_DIR
    index: dict[str, TemplateRecord] = {}
    for path in paths.json_files(base):
        scope = path.parent.relative_to(base).as_posix()
        family = path.stem
        data = load_json(path)
        for raw in data.get("records", []):
            record = TemplateRecord.from_dict(raw, scope=scope, family=family)
            if record.category != category_for_scope(scope):
                raise CategoryMismatch(
                    f"{record.id}: declared category {record.category!r} "
                    f"disagrees with folder scope {scope!r}"
                )
            key = f"{scope}/{family}:{record.id}"
            if key in index:
                raise Refusal(f"duplicate template record {key}")
            index[key] = record
    return dict(sorted(index.items()))
