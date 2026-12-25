"""Compile the standing form records into the form-set artifact.

The form records stand under classifier/forms/ in the form of
classifier/SCHEMA.md §3. Compilation (SCHEMA.md §3, §10) reads them
at load and produces one form-set artifact: its header carries the
form-set version every decision cites, each form's price record as
it stands, each form's compiled binding in canonical form, and the
per-class mention lexicons the index-side certification scans. The
artifact's version is the hash of its canonical form, as the index
record's content address is the hash of its own
(classifier/index_builder.py) — and because the binding stands in
the artifact, the version identifies the compiled set entire: an
edit to any part of a binding (a query leg, a sentence window, a
negation, a section scope) compiles to a different version, so a
decision's cited version names the set that produced it.

A form is bound when its pattern stands in the leaf form below —
the pattern form over the leaf classes that SCHEMA.md §3 names:
token and phrase operands, NEAR composition with its width,
sentence scope over the index's sentence ends, section scope over
its section spans, span-scoped negation bounded by sentence or
section scope. A record whose pattern stands in another source
form compiles unbound, with its disposition named on the artifact:
a regex source form does not execute (classifier/RULES.md rule
17 — the matcher form is the probing step's to price, never a
return to full-text regex), and a prose source form is a
construction description, not a leaf pattern, until the loop
authors its leaf form. An unbound form emits nothing and decides
nothing; the loop binds forms and prices them.

The mention lexicon of a class compiles from the machine-readable
vocabulary the records carry: the instrument tags of the class's
forms (each entry citing the forms that carry it) and the
prefix-less bare terms of the carriage table of
docs/STRATEGY-SPEC.md §1 in the certification direction (each
entry citing the carriage record). Warrant vocabulary stands in
no class's lexicon: the carriage table withholds warrants for
every class, and the boundary table gives compensation and
ownership warrant mentions no effect on a class's NON_MENTION.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from classifier.boilerplate import BOILERPLATE_CLASSES
from classifier.temporal import TEMPORAL_EXCLUSION_MODES
from classifier.index_builder import tokenize_alnum
from classifier.leaves import (
    ENear,
    EBetween,
    ENearChain,
    ENearPhrase,
    EPhrase,
    ESentenceQuery,
    EToken,
    EFTSQuery,
)

CLASSES = ("ir", "fx", "cp", "cr", "eq")
CELLS = CLASSES + ("gen",)

# The prefix-less carriage table of docs/STRATEGY-SPEC.md §1,
# certification direction: the classes a bare term's mention
# defeats NON_MENTION for. The credit direction stands on the
# carriage record (seed-nonuse-carriage-bare-term) and prices per
# class at the loop; it is not compiled here.
CARRIAGE_BARE_TERMS: dict[str, tuple[str, ...]] = {
    "swaps": CLASSES,
    "options": ("ir", "fx", "cp", "eq"),
    "forwards": ("ir", "fx", "cp", "eq"),
    "futures": ("ir", "fx", "cp", "eq"),
    "caps": ("ir", "fx", "cp"),
    "floors": ("ir", "fx", "cp"),
    "collars": ("ir", "fx", "cp", "eq"),
    "calls": ("eq", "ir", "fx", "cp"),
    "puts": ("eq", "ir", "fx", "cp"),
    "swaptions": ("ir",),
    "derivatives": ("gen",),
}

# The form record that carries the carriage table's credit
# direction; bare-term lexicon entries cite it as their source.
CARRIAGE_RECORD_ID = "seed-nonuse-carriage-bare-term"

# Withheld from every lexicon (see the module docstring).
_WITHHELD_LEXICON_TERMS = {"warrant", "warrants"}


@dataclass(frozen=True)
class NegationBinding:
    query: EFTSQuery
    scope: str  # "sentence" or "section"


@dataclass(frozen=True)
class BoundPattern:
    """A form's pattern in leaf form: a doc-level query or a
    sentence-scope query, its span-scoped negations, and its
    section scope (section keys of the index record it stands
    in, or None for no section restriction)."""

    query: EFTSQuery | None
    sentence_query: ESentenceQuery | None
    negations: tuple[NegationBinding, ...] = ()
    sections: tuple[str, ...] | None = None
    exclude_boilerplate: tuple[str, ...] = ()
    exclude_temporal: tuple[str, ...] = ()


@dataclass(frozen=True)
class CompiledForm:
    id: str
    cls: str
    era_branches: tuple[str, ...]
    state_claim: str
    tags: tuple[tuple[str, str], ...]
    price: dict
    status: str
    binding: BoundPattern | None
    disposition: str


@dataclass(frozen=True)
class LexiconEntry:
    tokens: tuple[str, ...]
    sources: tuple[str, ...]  # form ids, or the carriage record id
    bare: bool  # a prefix-less carriage term, subject to strict carriage


@dataclass
class FormSet:
    version: str
    forms: tuple[CompiledForm, ...]
    lexicons: dict[str, tuple[LexiconEntry, ...]]
    artifact: dict = field(repr=False)

    def lexicon_identity(self, cls: str) -> str:
        """The identity an index-certified absence cites for the
        class's lexicon (classifier/SCHEMA.md §6): the lexicon as
        compiled in this artifact, cited by the artifact's
        version."""
        return f"form-set {self.version}:{cls}"


def _leg(spec: dict):
    if "token" in spec:
        return EToken(str(spec["token"]))
    if "phrase" in spec:
        return EPhrase(str(spec["phrase"]))
    if "near" in spec:
        left, right, width = spec["near"]
        return ENear(str(left), str(right), int(width), bool(spec.get("ordered", False)))
    if "near_phrase" in spec:
        left, right, width = spec["near_phrase"]
        return ENearPhrase(
            str(left), str(right), int(width), bool(spec.get("ordered", False))
        )
    if "near_chain" in spec:
        ops = tuple(str(o) for o in spec["near_chain"])
        if len(ops) < 3:
            raise ValueError(f"near_chain requires >= 3 operands: {spec!r}")
        if "widths" in spec:
            ws = tuple(int(w) for w in spec["widths"])
        elif "width" in spec:
            ws = tuple([int(spec["width"])] * (len(ops) - 1))
        else:
            raise ValueError(f"near_chain requires widths or width: {spec!r}")
        if len(ws) != len(ops) - 1:
            raise ValueError(f"near_chain widths length must equal len(operands)-1: {spec!r}")
        return ENearChain(operands=ops, widths=ws, ordered=bool(spec.get("ordered", False)))
    if "between" in spec:
        start, target, end = spec["between"]
        mw = spec.get("max_width")
        return EBetween(
            start=str(start),
            target=str(target),
            end=str(end),
            max_width=int(mw) if mw is not None else None,
        )
    raise ValueError(f"a leaf leg names no leaf class: {spec!r}")


def _query(spec: dict) -> EFTSQuery:
    return EFTSQuery(
        legs=tuple(_leg(leg) for leg in spec.get("legs", ())),
        or_series=tuple(str(item) for item in spec.get("or_series", ())),
    )


def _bind_pattern(pattern: object) -> tuple[BoundPattern | None, str]:
    """Translate a record's pattern into a leaf binding, or name
    why it stands unbound."""
    if not isinstance(pattern, dict) or "leaf" not in pattern:
        content = ""
        if isinstance(pattern, dict):
            content = str(pattern.get("content", ""))
        if content.startswith("\\b") or "(?" in content:
            return None, (
                "unbound: the pattern stands in regex source form; it does "
                "not execute (RULES.md rule 17 — the matcher form is priced "
                "by probe, never a return to full-text regex)"
            )
        return None, (
            "unbound: the pattern stands in prose source form, a "
            "construction description rather than a leaf pattern; it binds "
            "when the loop authors its leaf form"
        )
    leaf = pattern["leaf"]
    negations = tuple(
        NegationBinding(query=_query(neg), scope=str(neg.get("scope", "sentence")))
        for neg in leaf.get("negations", ())
    )
    sections = leaf.get("sections")
    bound_sections = tuple(str(s) for s in sections) if sections else None
    raw_bp = leaf.get("exclude_boilerplate") or ()
    bound_bp = tuple(str(label) for label in raw_bp)
    unknown_bp = [label for label in bound_bp if label not in BOILERPLATE_CLASSES]
    if unknown_bp:
        raise ValueError(f"unknown boilerplate class(es): {unknown_bp!r}")
    raw_tp = leaf.get("exclude_temporal") or ()
    bound_tp = tuple(str(mode) for mode in raw_tp)
    unknown_tp = [mode for mode in bound_tp if mode not in TEMPORAL_EXCLUSION_MODES]
    if unknown_tp:
        raise ValueError(f"unknown temporal exclusion mode(s): {unknown_tp!r}")
    sentence = leaf.get("sentence")
    if sentence is not None:
        fy_window = sentence.get("fy_window") if isinstance(sentence, dict) else None
        query = _query(leaf)
        return BoundPattern(
            query=None,
            sentence_query=ESentenceQuery(
                legs=query.legs,
                or_series=query.or_series,
                fy_window=fy_window,
            ),
            negations=negations,
            sections=bound_sections,
            exclude_boilerplate=bound_bp,
            exclude_temporal=bound_tp,
        ), "bound"
    return BoundPattern(
        query=_query(leaf),
        sentence_query=None,
        negations=negations,
        sections=bound_sections,
        exclude_boilerplate=bound_bp,
        exclude_temporal=bound_tp,
    ), "bound"


def _leg_form(leg) -> dict:
    """The canonical artifact form of one compiled leaf leg: the
    inverse of _leg, naming the leg in the leaf spec form it was
    compiled from."""
    if isinstance(leg, EToken):
        return {"token": leg.token}
    if isinstance(leg, EPhrase):
        return {"phrase": leg.text}
    if isinstance(leg, ENear):
        return {"near": [leg.left, leg.right, leg.width], "ordered": leg.ordered}
    if isinstance(leg, ENearPhrase):
        return {
            "near_phrase": [leg.left, leg.right, leg.width],
            "ordered": leg.ordered,
        }
    if isinstance(leg, ENearChain):
        return {
            "near_chain": list(leg.operands),
            "widths": list(leg.widths),
            "ordered": leg.ordered,
        }
    if isinstance(leg, EBetween):
        out = {"between": [leg.start, leg.target, leg.end]}
        if leg.max_width is not None:
            out["max_width"] = leg.max_width
        return out
    raise ValueError(f"a compiled leg names no leaf class: {leg!r}")


def _query_form(legs, or_series) -> dict:
    return {
        "legs": [_leg_form(leg) for leg in legs],
        "or_series": [str(item) for item in or_series],
    }


def _binding_form(binding: BoundPattern | None) -> dict | None:
    """The canonical artifact form of a form's compiled binding:
    its query or sentence query entire (legs, or_series, and the
    sentence query's fiscal-year window), its span-scoped
    negations with their scopes, and its section scope. The
    version hashes the artifact, so the binding stands in it —
    a version that omitted the binding would not identify the
    set that produced a decision."""
    if binding is None:
        return None
    form: dict = {
        "negations": [
            {
                "query": _query_form(neg.query.legs, neg.query.or_series),
                "scope": neg.scope,
            }
            for neg in binding.negations
        ],
        "sections": (
            [str(s) for s in binding.sections]
            if binding.sections is not None
            else None
        ),
    }
    if binding.exclude_boilerplate:
        form["exclude_boilerplate"] = [str(label) for label in binding.exclude_boilerplate]
    if binding.exclude_temporal:
        form["exclude_temporal"] = [str(mode) for mode in binding.exclude_temporal]
    if binding.sentence_query is not None:
        sentence = binding.sentence_query
        form["sentence_query"] = {
            **_query_form(sentence.legs, sentence.or_series),
            "fy_window": sentence.fy_window,
        }
    else:
        form["query"] = _query_form(binding.query.legs, binding.query.or_series)
    return form


def _compile_lexicons(forms: list[CompiledForm]) -> dict[str, tuple[LexiconEntry, ...]]:
    # (tokens, cls) -> [sources, bare]
    merged: dict[tuple[tuple[str, ...], str], list] = {}

    def add(tokens: tuple[str, ...], cls: str, source: str, bare: bool) -> None:
        if not tokens or any(t in _WITHHELD_LEXICON_TERMS for t in tokens):
            return
        slot = merged.setdefault((tokens, cls), [[], False])
        if source not in slot[0]:
            slot[0].append(source)
        slot[1] = slot[1] or bare

    for form in forms:
        for kind, value in form.tags:
            if kind != "instrument":
                continue
            tokens = tuple(tokenize_alnum(value))
            if len(tokens) == 1 and tokens[0] in {
                t for term in CARRIAGE_BARE_TERMS for t in (term, term.rstrip("s"))
            }:
                # A single-token instrument entry naming a carriage
                # base is the bare term itself, under strict carriage.
                add(tokens, form.cls, form.id, True)
            else:
                add(tokens, form.cls, form.id, False)
    for term, classes in CARRIAGE_BARE_TERMS.items():
        tokens = (term,)
        for cls in classes:
            add(tokens, cls, CARRIAGE_RECORD_ID, True)
        singular = term.rstrip("s")
        if singular != term:
            for cls in classes:
                add((singular,), cls, CARRIAGE_RECORD_ID, True)
    lexicons: dict[str, tuple[LexiconEntry, ...]] = {}
    for cls in CELLS:
        entries = [
            LexiconEntry(tokens=tokens, sources=tuple(slot[0]), bare=slot[1])
            for (tokens, entry_cls), slot in merged.items()
            if entry_cls == cls
        ]
        entries.sort(key=lambda e: (e.tokens, e.sources))
        lexicons[cls] = tuple(entries)
    return lexicons


def compile_form_set(records: list[dict]) -> FormSet:
    """Compile form records (their §3 dict form) into the form-set
    artifact. This is the compile every set is built by: the
    standing set reads its records from its directory
    (load_form_set), and a composed set — a baseline with a
    candidate batch frozen over it — compiles from the records in
    hand by the same path, so a composed set's version is read on
    the same terms as a standing set's."""
    forms: list[CompiledForm] = []
    for record in records:
        binding, disposition = _bind_pattern(record.get("pattern"))
        forms.append(
            CompiledForm(
                id=str(record["id"]),
                cls=str(record["class"]),
                era_branches=tuple(str(b) for b in record["era_branches"]),
                state_claim=str(record["state_claim"]),
                tags=tuple(
                    (str(t["kind"]), str(t["value"])) for t in record.get("tags", ())
                ),
                price=dict(record.get("price") or {}),
                status=str(record.get("status", "")),
                binding=binding,
                disposition=disposition,
            )
        )
    forms.sort(key=lambda f: f.id)
    lexicons = _compile_lexicons(forms)
    artifact = {
        "forms": [
            {
                "id": f.id,
                "class": f.cls,
                "era_branches": list(f.era_branches),
                "state_claim": f.state_claim,
                "tags": [list(t) for t in f.tags],
                "price": f.price,
                "status": f.status,
                "disposition": f.disposition,
                "binding": _binding_form(f.binding),
            }
            for f in forms
        ],
        "lexicons": {
            cls: [
                {"tokens": list(e.tokens), "sources": list(e.sources), "bare": e.bare}
                for e in entries
            ]
            for cls, entries in lexicons.items()
        },
    }
    canonical = json.dumps(artifact, sort_keys=True, separators=(",", ":"))
    version = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    artifact = {"version": version, **artifact}
    return FormSet(
        version=version,
        forms=tuple(forms),
        lexicons=lexicons,
        artifact=artifact,
    )


def load_form_set(forms_dir: Path) -> FormSet:
    """Compile the form records under forms_dir into the form-set
    artifact. Census files (the census reconciliation and its
    exclusions) stand beside the records and are not forms."""
    records = []
    for path in sorted(forms_dir.glob("*.json")):
        if path.name == "census.json" or path.name.startswith("census-exclusions"):
            continue
        records.append(json.loads(path.read_text(encoding="utf-8")))
    return compile_form_set(records)
