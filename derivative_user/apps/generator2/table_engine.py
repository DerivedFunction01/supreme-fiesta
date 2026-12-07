"""The table-realization engine (spec §1.3 resolution, §4.6).

Its own module, per the resolution: it imports the tables kind
loader (tables.py) and renders through the one engine — the loader
imports nothing from here, and no function here is named
load_table. A table record names its header array and its row
family by reference; this engine builds the caption and header
lines from the record and the array data, renders the row-family
records through engine.render with the grouped_instruments
derivation bound to the specimen's placed positions of each class,
and returns the table as one RenderResult in the document stream.
"""

from __future__ import annotations

import random
import re
from dataclasses import replace

from generator2 import engine
from generator2.records import UnattestedCrossing, UnresolvedReference
from generator2.tables import TableRecord
from generator2.templates import TemplateRecord


def _row_family_records(
    record: TableRecord,
    index: dict[str, TemplateRecord],
    placed_classes: list[str],
    era: str,
) -> list[tuple[str, TemplateRecord, str]]:
    """The row-family records for a table record: a row_family with
    a scope path (contexts/statements) resolves directly; a bare
    family name resolves per placed class against that class's own
    family file (templates/<class>/tables.json). Only era-attested
    row records render — the engine refuses the rest, by design."""
    found: list[tuple[str, TemplateRecord, str]] = []
    if "/" in record.row_family:
        scope, _, family = record.row_family.partition("/")
        for key, candidate in index.items():
            if (
                candidate.scope == scope
                and candidate.family == family
                and era in candidate.eras
            ):
                found.append(
                    (key, candidate, placed_classes[0] if placed_classes else "")
                )
        return found
    for class_name in placed_classes:
        for key, candidate in index.items():
            if (
                candidate.scope == class_name
                and candidate.family == record.row_family
                and era in candidate.eras
            ):
                found.append((key, candidate, class_name))
    return found


def _caption_line(caption: str, header_line: str) -> str:
    """The composed caption line. Where the header's first entry
    repeats the caption's final word (a maturity caption ending
    "…by year" over a header opening "Year"), the two lines read
    as one doubled token across the join; the caption takes a
    colon — a title's natural terminator — so the seam does not
    read as a collapsed form. The caption fill itself carries the
    record's caption unchanged."""
    cap_words = re.findall(r"[A-Za-z]+", caption)
    head_words = re.findall(r"[A-Za-z]+", header_line)
    if cap_words and head_words and cap_words[-1].lower() == head_words[0].lower():
        return f"{caption}:"
    return caption


def _grouped_rows(ctx: engine.RenderContext, class_name: str) -> str:
    """The grouped_instruments derivation for one class: one line
    per placed position — surface form, notional, maturity — from
    the composer's per-position facts."""
    lines = []
    for pair_class, comp_id in ctx.placed:
        if pair_class != class_name:
            continue
        facts = ctx.position_facts.get((pair_class, comp_id))
        if facts is None:
            continue
        lines.append(f"{facts.surface_form} | {facts.notional} | {facts.maturity_year}")
    return "\n".join(lines)


def _names_position(record: TemplateRecord) -> bool:
    """Whether a row record's slots can name a placed position:
    the grouped_instruments derivation, an instrument entity
    slot, or the position-form state fill. A class whose whole
    row family names none (the CP family is the standing case —
    a stance enumeration and, until the fan-in removed it, a
    canned caption line) leaves its placed positions unnamed by
    every table it stands in."""
    return any(
        (s.kind == "derived" and s.source == "grouped_instruments")
        or (s.kind == "entity" and s.source == "instruments")
        or (s.kind == "state" and s.source == "position_form")
        for s in record.slots.values()
    )


def render_table(
    record: TableRecord,
    index: dict[str, TemplateRecord],
    ctx: engine.RenderContext,
    rng: random.Random,
) -> engine.RenderResult:
    """Render one table record into the document stream: caption,
    header line from the header array's entries, and the row-family
    renders for each placed class the record covers."""
    if ctx.era_id.value not in record.eras:
        raise UnattestedCrossing(
            f"table {record.id!r} is not attested in era {ctx.era_id.value}"
        )
    header = ctx.arrays.get(record.header_array)
    if header is None:
        raise UnresolvedReference(
            f"table {record.id!r} names header array "
            f"{record.header_array!r}, which does not exist"
        )
    header_line = " | ".join(
        entry.value for entry in header.entries if entry.value is not None
    )
    placed_classes = [
        class_name
        for class_name in record.classes
        if any(pair[0] == class_name for pair in ctx.placed)
    ]
    if not placed_classes and record.kind != "statements":
        raise UnattestedCrossing(
            f"table {record.id!r} covers none of the specimen's placed classes"
        )
    fills: list[engine.SlotFill] = [
        engine.SlotFill("caption", "table", record.id, record.caption, record.kind),
        engine.SlotFill("headers", "array", record.header_array, header_line, "header"),
    ]
    shapes: list[engine.LeafShape] = []
    parts = [_caption_line(record.caption, header_line), header_line]
    row_records = _row_family_records(record, index, placed_classes, ctx.era_id.value)
    # One row record per class: the family records are alternative
    # lead-ins over the same grouped rows, not a stack of tables.
    by_class: dict[str, list[tuple[str, TemplateRecord, str]]] = {}
    for item in row_records:
        by_class.setdefault(item[2], []).append(item)
    chosen = [rng.choice(items) for items in by_class.values()]
    for key, row_record, class_name in chosen:
        facts = None
        for pair in ctx.placed:
            if pair[0] == class_name:
                facts = ctx.position_facts.get(pair)
                break
        row_ctx = replace(
            ctx,
            grouped_rows=_grouped_rows(ctx, class_name),
            leg_facts=facts,
            leg_class=None,
            expected_realizes=None,
        )
        result = engine.render(row_record, key, row_ctx, rng)
        parts.append(result.text)
        fills.extend(result.fills)
        shapes.extend(result.leaf_shapes)
    for class_name in placed_classes:
        # A covered class whose positions no rendered row names —
        # its row family names no position (the CP stance
        # enumeration), or it has no era-attested row record at
        # all (CP in fas161+, where its only row records are
        # pre-fas161 forms) — gets its grouped rows from the
        # derivation itself: one row per placed position (the
        # step-6 M2 engine half: CP spreads, freight, and weather
        # positions included, where before the table named none
        # of them).
        if any(_names_position(item[1]) for item in by_class.get(class_name, [])):
            continue
        grouped = _grouped_rows(ctx, class_name)
        if grouped:
            parts.append(grouped)
    return engine.RenderResult(
        text="\n".join(parts),
        record_key=f"tables/{record.kind}:{record.id}",
        fills=tuple(fills),
        leaf_shapes=tuple(shapes),
    )
