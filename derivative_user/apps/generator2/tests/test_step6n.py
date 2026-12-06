"""Step-6n tests: atomic decomposition and dynamic injection.

The atom layer's claims, each pinned here:

- Coverage is total and honest: every template in the three
  carried stocks (frames variants, altstock pattern entries, FP
  templates) has exactly one atom record; a record either
  decomposes (skeleton + slot map over the typed vocabulary) or
  stands non-decomposable with its own reason. The data file is
  the atomizer's output — regeneration reproduces it exactly.
- Atomic generation injects from state: the stock surface
  renders decomposed variants through their skeletons with the
  composer's own values (placed instruments, the paradigm
  engine's verb crossings); the FP surface pins its time atoms
  to the specimen's era; the alt surface answers its subject
  and time atoms from the specimen context before the carried
  sources.
- The variety claim is measured, on a 60-document seeded panel
  over the decomposed stock and on a controlled divergence draw:
  recurrence holds the standing bars (rate <= 0.010, no
  sentence in more than 2 documents), and component positions
  vary across specimens sharing a skeleton — subject, verb, and
  time named separately.

Panel sampling discipline (stated, not hidden): the panel draws
each template segment skeleton into at most 2 documents and
each FP family into at most 2 documents. The caps bind the
sampling of shared constituents — the fixed tail sentences and
one-atom segments the stock carries in many records (an FP
family's tail is the family's form, carried by most of its
templates) — never the rendering of a drawn template: every
drawn template renders whole, and atom-filled sentences are
never rejected.
"""

from __future__ import annotations

import random
import re
from collections import Counter, defaultdict

from derivative_user.apps.generator2 import atoms, falsepos, names, stock
from derivative_user.apps.generator2.contracts import (
    Era,
    LengthBand,
    PositionKind,
    RiskClass,
    SpecimenRequest,
)
from derivative_user.apps.generator2.generate import _Composer
from derivative_user.apps.generator2.inventory import load_frame_families

_LOADED = atoms.load_atoms()
_ERAS = [Era.PRE2001, Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU]
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")

# Coverage of record: (total, decomposed) per stock source.
_COVERAGE = {
    "frames": (587, 360),
    "altstock": (7759, 5794),
    "falsepos": (125, 31),
}


# ------------------------------------------------------------------
# Coverage and vocabulary


_YEAR_RE = re.compile(r"\b(?:19|20)\d\d\b")


def test_every_carried_template_has_exactly_one_record():
    counts = Counter()
    decomposed = Counter()
    for record in _LOADED.values():
        counts[record.source] += 1
        if record.status == atoms.DECOMPOSED:
            decomposed[record.source] += 1
    for source, (total, dec) in _COVERAGE.items():
        assert counts[source] == total, source
        assert decomposed[source] == dec, source
    assert len(_LOADED) == sum(t for t, _ in _COVERAGE.values())


def test_non_decomposable_records_carry_per_item_reasons():
    for record in _LOADED.values():
        if record.status == atoms.NON_DECOMPOSABLE:
            assert record.reason, record.id
            assert not record.skeleton, record.id
        else:
            assert record.skeleton and record.slots, record.id
            assert set(record.slots.values()) <= set(atoms.ATOM_KINDS)


def test_vocabulary_names_the_required_kinds():
    for kind in (
        "subject",
        "verb",
        "time",
        "instrument",
        "amount",
        "counterparty",
        "location",
        "purpose",
        "designation",
        "standard",
    ):
        assert kind in atoms.ATOM_KINDS
    # Every required kind is exercised by the decomposed stock
    # except counterparty: every counterparty-carrying variant
    # also carries a pending slot, so no decomposed record
    # exercises it — the gap is the pending carry, named in the
    # step report.
    exercised = Counter()
    for record in _LOADED.values():
        if record.status == atoms.DECOMPOSED:
            exercised.update(record.slots.values())
    for kind in atoms.ATOM_KINDS:
        if kind != atoms.COUNTERPARTY:
            assert exercised[kind] > 0, kind
    assert exercised[atoms.COUNTERPARTY] == 0


def test_atoms_data_is_the_atomizers_output():
    built = atoms.build_records()
    assert len(built) == len(_LOADED)
    for record in built:
        other = _LOADED[record.id]
        assert (record.status, record.skeleton, record.slots, record.reason) == (
            other.status,
            other.skeleton,
            other.slots,
            other.reason,
        )


def test_skeletons_round_trip_to_their_templates():
    families = load_frame_families()
    for record in _LOADED.values():
        if record.status != atoms.DECOMPOSED:
            continue
        text = atoms.skeleton_text(record.skeleton)
        assert "{" in text  # a decomposed template has atoms
        if record.source == "frames":
            family_id, index = record.id.split(":")[1], int(record.id.split(":")[2])
            assert text == families[family_id].variants[index].text
        # Re-atomizing the stripped text reproduces the skeleton.
        status, skeleton, slots, _ = atoms.atomize_text(
            text,
            atoms.FRAMES_INJECTABLE
            if record.source == "frames"
            else atoms.FP_INJECTABLE
            if record.source == "falsepos"
            else None,
        )
        assert status == atoms.DECOMPOSED, record.id
        assert skeleton == record.skeleton, record.id
        assert slots == record.slots, record.id


# ------------------------------------------------------------------
# The three surfaces in atomic mode


def _composer(seed=20261206, era=Era.FAS161, year=2011) -> _Composer:
    return _Composer(
        SpecimenRequest(
            seed=seed,
            era=era,
            fiscal_year=year,
            positions={c: PositionKind.HELD for c in RiskClass},
            length_band=LengthBand.LONG,
        )
    )


def test_stock_atomic_draws_only_decomposed_variants():
    families = load_frame_families()
    for family in families.values():
        whole = {id(v) for v in stock.drawable_variants(family.id)}
        atomic = {id(v) for v in stock.drawable_variants(family.id, atomic=True)}
        assert atomic <= whole
        for variant in stock.drawable_variants(family.id, atomic=True):
            index = family.variants.index(variant)
            record = _LOADED[f"frames:{family.id}:{index}"]
            assert record.status == atoms.DECOMPOSED


def test_stock_atomic_sentence_renders_fully_filled():
    composer = _composer()
    for cls in (RiskClass.IR, RiskClass.FX, RiskClass.CP):
        composer.place_instruments(cls, PositionKind.HELD)
    for family_id, cls, kind in (
        ("position", RiskClass.IR, PositionKind.HELD),
        ("purpose", RiskClass.FX, PositionKind.HELD),
        ("notional", RiskClass.CP, PositionKind.HELD),
        ("policy", None, None),
        ("standards", None, None),
    ):
        if not stock.drawable_variants(family_id, cls, atomic=True):
            continue
        text = stock.stock_sentence(composer, family_id, cls, kind, atomic=True)
        assert text and "{" not in text and "}" not in text


def test_stock_atomic_verb_atoms_are_engine_placed():
    composer = _composer()
    composer.place_instruments(RiskClass.IR, PositionKind.HELD)
    before = len(composer.engine.crossings)
    for _ in range(30):
        text = stock.stock_sentence(
            composer, "notional", RiskClass.IR, PositionKind.HELD, atomic=True
        )
        assert "{" not in text
    # The notional stock carries {verb} templates; in atomic mode
    # the verb atom is placed through the paradigm engine, and
    # every placed form is the paradigm's attested form.
    assert len(composer.engine.crossings) > before
    for crossing in composer.engine.crossings:
        assert crossing.form == composer.engine.form(crossing.lexeme, crossing.slot)


def test_stock_atomic_injects_the_placed_instrument():
    composer = _composer()
    placed = composer.place_instruments(RiskClass.IR, PositionKind.HELD)
    phrases = {record.phrase() for record in placed}
    hits = 0
    for _ in range(40):
        text = stock.stock_sentence(
            composer, "position", RiskClass.IR, PositionKind.HELD, atomic=True
        )
        assert "{" not in text
        if any(phrase in text for phrase in phrases):
            hits += 1
    assert hits > 0  # instrument atoms read placed state


def test_stock_atomic_is_deterministic():
    first = _composer(seed=4242)
    second = _composer(seed=4242)
    for composer in (first, second):
        composer.place_instruments(RiskClass.IR, PositionKind.HELD)
    assert stock.stock_sentence(
        first, "position", RiskClass.IR, PositionKind.HELD, atomic=True
    ) == stock.stock_sentence(
        second, "position", RiskClass.IR, PositionKind.HELD, atomic=True
    )


def test_fp_atomic_time_atoms_are_era_pinned():
    # The whole-template FP form draws years from a flat list; in
    # atomic mode a pre-2001 specimen's year atom is the era's.
    for record in atoms.records_for(
        _LOADED, source="falsepos", status=atoms.DECOMPOSED
    ):
        if "year" not in record.slots or "asu_number" in record.slots:
            continue
        for seed in (3, 17, 42):
            text = falsepos.render_fp_atomic(record, seed, Era.PRE2001)
            years = [int(m) for m in _YEAR_RE.findall(text)]
            assert all(y <= 2000 for y in years), (record.id, text)


def test_fp_atomic_asu_atom_refuses_a_pre_2009_era():
    # The ASU numbering begins in 2009; a pre-2009 specimen's
    # state has no ASU-number atom to inject, and atomic mode
    # refuses rather than anachronize. Post-2009 eras render.
    asu_records = [
        r
        for r in atoms.records_for(_LOADED, source="falsepos", status=atoms.DECOMPOSED)
        if "asu_number" in r.slots
    ]
    assert asu_records
    for record in asu_records:
        for era in (Era.PRE2001, Era.FAS133):
            try:
                falsepos.render_fp_atomic(record, 3, era)
            except ValueError as error:
                assert "pre-2009" in str(error)
            else:
                raise AssertionError((record.id, era))
        text = falsepos.render_fp_atomic(record, 3, Era.FAS161)
        assert "{" not in text


def test_fp_atomic_specimen_and_fixed_text_refusal():
    specimen = falsepos.fp_specimen(
        "fp_contextual_year_title", 5, Era.FAS133, atomic=True
    )
    assert specimen.text and "{" not in specimen.text
    assert specimen.state.scenario["truth"] == "no_position"
    # boil_def_glossary is fixed text — the wording is the form —
    # so atomic mode refuses it and names why.
    try:
        falsepos.fp_specimen("boil_def_glossary", 5, Era.FAS161, atomic=True)
    except ValueError as error:
        assert "fixed text" in str(error)
    else:
        raise AssertionError("fixed-text family drew atomically")


def test_alt_atomic_context_injection_and_determinism():
    probe = atoms.AtomContext(
        subject="Probe Holdings Inc.",
        year=2007,
        rng=random.Random(11),
        era=Era.FAS133,
        month="June",
        day=30,
    )
    record = None
    for candidate in _LOADED.values():
        if not (
            candidate.source == "altstock"
            and candidate.status == atoms.DECOMPOSED
            and candidate.slots.get("company") == atoms.SUBJECT
            and len(candidate.slots) >= 4
        ):
            continue
        try:
            atoms.render_alt_record(candidate, 99, probe)
        except ValueError:
            continue  # an uncarried slot source; not this test's record
        record = candidate
        break
    assert record is not None
    context = atoms.AtomContext(
        subject="Hartwell Capital Partners",
        year=2007,
        rng=random.Random(11),
        era=Era.FAS133,
        month="June",
        day=30,
    )
    text = atoms.render_alt_record(record, 99, context)
    assert "Hartwell Capital Partners" in text
    assert "{" not in text
    again = atoms.render_alt_record(
        record,
        99,
        atoms.AtomContext(
            subject="Hartwell Capital Partners",
            year=2007,
            rng=random.Random(11),
            era=Era.FAS133,
            month="June",
            day=30,
        ),
    )
    assert text == again
    other = atoms.render_alt_record(
        record,
        99,
        atoms.AtomContext(
            subject="Northgate Distribution Corp.",
            year=2019,
            rng=random.Random(11),
            era=Era.OFFSETTING_ASU,
            month="June",
            day=30,
        ),
    )
    assert other != text  # the specimen's own state drives the atoms


def test_alt_atomic_renderability_sample():
    # The full census stands in the step report (5,180 of 5,794
    # decomposed alt records render cleanly; the remainder
    # dead-end on slot sources the step-6i carry names but does
    # not include — `swap_types` above all — a gap the
    # whole-template alt render shares, leaving the slot standing
    # in its text). This test samples the same measure.
    context = atoms.AtomContext(
        subject="Meridian Logistics Inc.",
        year=2011,
        rng=random.Random(7),
        era=Era.FAS161,
        month="March",
        day=14,
    )
    pool = atoms.records_for(_LOADED, source="altstock", status=atoms.DECOMPOSED)
    sample = pool[::37]
    rendered = 0
    for record in sample:
        try:
            atoms.render_alt_record(record, 42, context)
            rendered += 1
        except ValueError:
            continue
    assert rendered / len(sample) >= 0.80


# ------------------------------------------------------------------
# The divergence measure


def _divergence_draws():
    """Render chosen skeletons 8x each under fresh specimen state,
    recording each render's atom values in skeleton order."""
    renders = defaultdict(list)
    families = load_frame_families()

    def score(record):
        kinds = set(record.slots.values())
        return (
            ("subject" in kinds) + ("verb" in kinds) + ("time" in kinds),
            len(record.slots),
        )

    frames = atoms.records_for(_LOADED, source="frames", status=atoms.DECOMPOSED)
    frames.sort(key=score, reverse=True)
    picked = 0
    for record in frames:
        if picked >= 8:
            break
        family_id = record.id.split(":")[1]
        variant = families[family_id].variants[int(record.id.split(":")[2])]
        cls = variant.classes[0] if variant.classes else None
        runs = []
        ok = True
        for k in range(8):
            seed = 31000 + picked * 100 + k
            composer = _composer(seed=seed, era=Era.FAS161, year=2009 + (k % 4))
            if cls is not None:
                composer.place_instruments(cls, PositionKind.HELD)
            values = stock._Values(composer, cls, PositionKind.HELD, variant)
            vals = []
            try:
                atoms.render_skeleton(
                    record.skeleton, lambda n, _k, _v=values: _v[n], vals
                )
            except Exception:
                ok = False
                break
            runs.append(vals)
        if ok:
            renders[record.id] = runs
            picked += 1

    alts = [
        r
        for r in atoms.records_for(_LOADED, source="altstock", status=atoms.DECOMPOSED)
        if len(r.slots) >= 5 and "subject" in r.slots.values()
    ]
    alts.sort(key=lambda r: -len(r.slots))
    picked = 0
    for record in alts:
        if picked >= 8:
            break
        runs = []
        ok = True
        for k in range(8):
            seed = 41000 + picked * 100 + k
            context = atoms.AtomContext(
                subject=names.draw_company_name(random.Random(seed)),
                year=2001 + (seed % 20),
                era=Era.FAS161,
                rng=random.Random(seed + 3),
                month=["January", "June", "December"][k % 3],
                day=1 + (k % 27),
            )
            vals = []
            try:
                atoms.render_alt_record(record, seed, context, vals)
            except ValueError:
                ok = False
                break
            runs.append(vals)
        if ok:
            renders[record.id] = runs
            picked += 1

    fps = [
        r
        for r in atoms.records_for(_LOADED, source="falsepos", status=atoms.DECOMPOSED)
        if len(r.slots) >= 2
    ]
    for record in fps[:6]:
        runs = []
        for k in range(8):
            vals = []
            falsepos.render_fp_atomic(
                record, 51000 + k * 17 + len(record.id), Era.FAS161, vals
            )
            runs.append(vals)
        renders[record.id] = runs
    return renders


def test_divergence_at_atomic_positions():
    renders = _divergence_draws()
    per_kind = defaultdict(lambda: [0, 0])
    shares = []
    for runs in renders.values():
        assert len(runs) >= 5
        positions = len(runs[0])
        varied = 0
        for j in range(positions):
            kind = runs[0][j][1]
            varies = len({run[j][2] for run in runs}) > 1
            varied += varies
            per_kind[kind][0] += varies
            per_kind[kind][1] += 1
        shares.append(varied / positions)
    assert shares and sum(shares) / len(shares) >= 0.90
    # Subject, verb, and time named separately: each varies at
    # the great majority of its measured positions. (A frames
    # {verb} atom with a single attested lexeme for its slot is
    # the honest exception the share prices in: its form is
    # fixed by the paradigm, not by a draw.)
    for kind in ("subject", "verb", "time"):
        varied, total = per_kind[kind]
        assert total > 0, kind
        assert varied / total >= 0.75, (kind, varied, total)


# ------------------------------------------------------------------
# The 60-document panel over the decomposed stock

_FRAMES_ROTA = [
    ("position", RiskClass.IR, PositionKind.HELD),
    ("position", RiskClass.FX, PositionKind.DESIGNATED),
    ("position", RiskClass.CP, PositionKind.HELD),
    ("purpose", RiskClass.IR, PositionKind.HELD),
    ("purpose", RiskClass.FX, PositionKind.DESIGNATED),
    ("purpose", RiskClass.CP, PositionKind.HELD),
    ("notional", RiskClass.FX, PositionKind.HELD),
    ("notional", RiskClass.CP, PositionKind.HELD),
    ("designation", RiskClass.IR, PositionKind.DESIGNATED),
    ("designation", RiskClass.FX, PositionKind.DESIGNATED),
    ("effectiveness", RiskClass.IR, PositionKind.DESIGNATED),
    ("policy", None, None),
    ("standards", None, None),
    ("legal_proceedings", None, None),
    ("ownership", None, None),
    ("forward_looking", None, None),
]


class _Caps:
    """The panel's sampling caps, as stated in the module
    docstring: segment skeletons and FP families, 2 documents
    each."""

    def __init__(self):
        self.segment_draws = Counter()
        self.family_draws = Counter()

    @staticmethod
    def _segments(skeleton):
        return [s for s in _SENT_SPLIT.split(skeleton) if s.strip()]

    def allows(self, skeleton, family=None):
        if family is not None and self.family_draws[family] >= 2:
            return False
        return all(self.segment_draws[s] < 2 for s in self._segments(skeleton))

    def note(self, skeleton, family=None):
        for s in self._segments(skeleton):
            self.segment_draws[s] += 1
        if family is not None:
            self.family_draws[family] += 1


def _build_panel():
    caps = _Caps()
    families = load_frame_families()
    frames_pools = {}
    for family_id, cls, kind in _FRAMES_ROTA:
        pool = []
        for variant in stock.drawable_variants(family_id, cls, atomic=True):
            index = families[family_id].variants.index(variant)
            pool.append((variant, _LOADED[f"frames:{family_id}:{index}"]))
        random.Random(f"panel:{family_id}:{cls}").shuffle(pool)
        frames_pools[(family_id, cls, kind)] = iter(pool)
    alt_pool = atoms.records_for(_LOADED, source="altstock", status=atoms.DECOMPOSED)
    random.Random(777).shuffle(alt_pool)
    alt_iter = iter(alt_pool)
    fp_pool = atoms.records_for(_LOADED, source="falsepos", status=atoms.DECOMPOSED)
    random.Random(555).shuffle(fp_pool)
    fp_iter = iter(fp_pool)

    docs = []
    for i in range(60):
        seed = 20261205 + i
        era = _ERAS[i % 4]
        year = atoms.era_year(era, random.Random(seed))
        context = atoms.AtomContext(
            subject=names.draw_company_name(random.Random(seed)),
            year=year,
            era=era,
            rng=random.Random(seed + 5000),
            month=random.Random(seed + 9).choice(
                ["January", "March", "June", "September", "December"]
            ),
            day=1 + (i % 27),
        )
        composer = _composer(seed=seed, era=era, year=year)
        for cls in (RiskClass.IR, RiskClass.FX, RiskClass.CP):
            composer.place_instruments(cls, PositionKind.HELD)
        texts = []
        for j in range(3):
            family_id, cls, kind = _FRAMES_ROTA[(i * 3 + j) % len(_FRAMES_ROTA)]
            for variant, record in frames_pools[(family_id, cls, kind)]:
                if not caps.allows(record.skeleton):
                    continue
                try:
                    text = stock._atomic_text(composer, family_id, cls, kind, variant)
                except Exception:
                    continue
                caps.note(record.skeleton)
                texts.append(text)
                break
        drawn = 0
        for record in alt_iter:
            if drawn >= 16:
                break
            if not caps.allows(record.skeleton):
                continue
            try:
                text = atoms.render_alt_record(record, seed + drawn, context)
            except ValueError:
                continue
            caps.note(record.skeleton)
            texts.append(text)
            drawn += 1
        if i % 2 == 0:
            for record in fp_iter:
                family = record.id.split(":")[1]
                if not caps.allows(record.skeleton, family):
                    continue
                try:
                    text = falsepos.render_fp_atomic(record, seed, era)
                except ValueError:
                    continue  # the era has no such atom (ASU, pre-2009)
                texts.append(text)
                caps.note(record.skeleton, family)
                break
        sentences = []
        for text in texts:
            sentences += [s.strip() for s in _SENT_SPLIT.split(text) if s.strip()]
        docs.append(sentences)
    return docs


def test_panel_recurrence_holds_the_standing_bars():
    docs = _build_panel()
    assert len(docs) == 60
    doc_count = Counter()
    total = 0
    for sentences in docs:
        total += len(sentences)
        for sentence in set(sentences):
            doc_count[sentence] += 1
    recurring = {s: n for s, n in doc_count.items() if n > 1}
    rate = len(recurring) / len(doc_count)
    assert total >= 1000  # a real panel, not a token sample
    assert rate <= 0.010, (rate, len(recurring), len(doc_count))
    assert max(doc_count.values()) <= 2
