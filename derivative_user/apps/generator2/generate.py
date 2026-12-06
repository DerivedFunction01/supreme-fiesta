"""Generation core: one category-section composer over the slots.

Persona-first (plan Design): what the firm HAS is specced first — the persona's
exposure profile across the five classes — and only then what the firm DOES, its
action plan. `generate(request)` derives the slot plan from the persona and its
actions when the request carries them: position semantics in the state record are
the action plan's projection, checked against the plan, never inferred from prose. A
request without a persona generates from its stated positions directly (the control
arms' form).

The composer is a single category-section path driven by class data and the plan —
the consolidation the census matrix prices for old2's five parallel per-category
narrative implementations. The originals' forms survive as frame families: typed
records (`derivative_user.apps.generator2.inventory.FrameFamily`)
carrying era availability, statement-location placement, and role
restrictions, checked before any family's builder runs.

Every verb form is placed through the paradigm engine
(`derivative_user.apps.generator2.paradigms`), so an unattested
inflection cannot reach the text. There is no cleanup pass anywhere in
this module: agreement and placeholder defects are prevented at composition, not
patched after it. Composition is combinatorial: each frame carries several
independent slots, so whole-sentence recurrence across a panel is priced by the
product of the slot counts, not by a pool size.

Determinism: all draws come from one `random.Random` seeded on the request's
canonical material, so the same seed and request produce a byte-identical specimen
and state record. The sentence builders live in
`derivative_user.apps.generator2.sentences`, the table engine in
`derivative_user.apps.generator2.tables`, and the recovered template
stock in `derivative_user.apps.generator2.stock`.
"""

from __future__ import annotations

import json
import random
from collections.abc import Iterable

from derivative_user.apps.generator2 import names, sentences, stock, tables
from derivative_user.apps.generator2.contracts import (
    ActionKind,
    Era,
    GenUse,
    InstrumentState,
    LengthBand,
    MagnitudeBand,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StatementLocation,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_for
from derivative_user.apps.generator2.eras import register_version as _register_version
from derivative_user.apps.generator2.inventory import (
    Composition,
    ExposureComposition,
    FrameFamily,
    compositions_for,
    load_compositions,
    load_exposure_compositions,
    load_frame_families,
    stance_for,
)
from derivative_user.apps.generator2.paradigms import (
    VerbEngine,
    load_paradigms,
    load_roles,
)
from derivative_user.apps.generator2.paths import DATA_DIR
from derivative_user.apps.generator2.tables import TableKind

_SLOTS = json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))
_PARADIGMS = load_paradigms()
_COMPOSITIONS = load_compositions()
_EXPOSURES = load_exposure_compositions()
_FAMILIES = load_frame_families()

_EXPOSURES_BY_CLASS: dict[RiskClass, list[ExposureComposition]] = {}
for _exposure in _EXPOSURES.values():
    _EXPOSURES_BY_CLASS.setdefault(_exposure.risk_class, []).append(_exposure)

_POSITION_KINDS = (
    PositionKind.HELD,
    PositionKind.DESIGNATED,
    PositionKind.EXITED,
)

_ERA_YEARS = {
    Era.PRE2001: (1996, 2000),
    Era.FAS133: (2001, 2008),
    Era.FAS161: (2009, 2012),
    Era.OFFSETTING_ASU: (2013, 2024),
}

# The action plan's projection onto position semantics (plan
# Design): what the plan's actions produce, by construction.
_PROJECTION = {
    ActionKind.INITIATE: PositionKind.HELD,
    ActionKind.HOLD: PositionKind.HELD,
    ActionKind.INCREASE: PositionKind.HELD,
    ActionKind.DEDESIGNATE: PositionKind.HELD,
    ActionKind.DISCONTINUE: PositionKind.HELD,
    ActionKind.EXIT: PositionKind.EXITED,
    ActionKind.NONUSE: PositionKind.NONUSE,
    ActionKind.MENTION: PositionKind.MENTION_ONLY,
}


class _Composer:
    """Composes one specimen; one instance per generate() call."""

    def __init__(self, request: SpecimenRequest) -> None:
        self.request = request
        material = self._seed_material(request)
        self.rng = random.Random(material)
        # Side streams: the stock and evidence-fact draws run on
        # their own seeded streams, never shifting the main one.
        self.stock_rng = random.Random(f"{material}|stock")
        self.fact_rng = random.Random(f"{material}|facts")
        self.engine = VerbEngine(_PARADIGMS, roles=load_roles())
        self.persona = request.persona
        self.actions = {a.risk_class: a.kind for a in request.actions}
        self.plan = self._derive_plan(request)
        self.company = (
            self.persona.name
            if self.persona is not None
            else names.draw_company_name(self.rng)
        )
        # The subject draw is era-scoped (M13): the draw ranges
        # only over subjects serving the request's era.
        subject = self.rng.choice(
            [s for s in _SLOTS["subjects"] if request.era.value in s["eras"]]
        )
        self.subject = subject["text"]
        self.plural = bool(subject["plural"])
        if self.persona is not None:
            self.year = self.persona.fiscal_year
        else:
            low, high = _ERA_YEARS[request.era]
            self.year = request.fiscal_year or self.rng.randint(low, high)
        month = self.rng.choice(_SLOTS["months"])
        self.date = f"{month} {self.rng.randint(1, 28)}, {self.year}"
        self.instruments: list[InstrumentState] = []
        self.tables: list[tables.TableState] = []
        self._placed: dict[RiskClass, list[Composition]] = {}
        self._ccirs_placed = False

    # -- plan derivation ----------------------------------------------

    def _derive_plan(self, request: SpecimenRequest) -> dict[RiskClass, PositionKind]:
        """Position semantics as the action plan's projection.

        Without a persona, the request's stated positions are the
        plan. With one, each class's semantics project from its
        planned action; a class with no planned action projects
        from its exposure magnitude.
        """
        if self.persona is None:
            plan = dict(request.positions)
        else:
            plan = {}
            for cls in RiskClass:
                action = self.actions.get(cls)
                if action is None:
                    magnitude = self.persona.exposures[cls].magnitude
                    if magnitude is MagnitudeBand.NONE:
                        plan[cls] = PositionKind.ABSENT
                    elif magnitude is MagnitudeBand.IMMATERIAL:
                        plan[cls] = PositionKind.MENTION_ONLY
                    elif self.persona.hedge_accounting:
                        plan[cls] = PositionKind.DESIGNATED
                    else:
                        plan[cls] = PositionKind.HELD
                    continue
                kind = _PROJECTION[action]
                if (
                    kind is PositionKind.HELD
                    and action
                    in (ActionKind.INITIATE, ActionKind.HOLD, ActionKind.INCREASE)
                    and self.persona.hedge_accounting
                ):
                    kind = PositionKind.DESIGNATED
                plan[cls] = kind
        if request.ccirs is not None:
            # The double-grounding projection overlays the plan
            # (Intent 18): grounded classes take the swap's
            # position; a defeated class takes the non-use leg.
            for cls in request.ccirs.grounded_classes():
                plan[cls] = request.positions.get(cls, plan.get(cls, PositionKind.HELD))
            defeated = request.ccirs.defeated_class()
            if defeated is not None:
                plan[defeated] = PositionKind.NONUSE
        return plan

    @staticmethod
    def _seed_material(request: SpecimenRequest) -> str:
        positions = ",".join(
            f"{cls.value}={request.positions[cls].value}"
            for cls in RiskClass
            if cls in request.positions
        )
        locations = ",".join(loc.value for loc in request.locations)
        persona = ""
        if request.persona is not None:
            p = request.persona
            exposures = ",".join(
                f"{cls.value}={p.exposures[cls].magnitude.value}"
                f":{p.exposures[cls].composition}"
                for cls in RiskClass
            )
            actions = ",".join(
                f"{a.risk_class.value}={a.kind.value}" for a in request.actions
            )
            persona = "|".join([p.name, p.industry, exposures, actions])
        material = "|".join(
            [
                str(request.seed),
                request.era.value,
                positions,
                request.length_band.value,
                locations,
                str(request.fiscal_year or ""),
                persona,
            ]
        )
        if request.ccirs is not None:
            # Appended only when a swap is specified, so requests
            # without one keep their established seed material.
            material += (
                f"|ccirs={request.ccirs.form.value}"
                f":{int(request.ccirs.rate_framing)}"
                f":{int(request.ccirs.no_ir_swaps_statement)}"
            )
        if request.gen_use:
            material += "|gen"
        return material

    # -- frame family enforcement ---------------------------------------

    def allowed(self, family_id, location, role, cls=None) -> bool:
        return _FAMILIES[family_id].allows(
            era=self.request.era, location=location, role=role, cls=cls
        )

    def run_family(self, family_id, location, role, cls, builder) -> str:
        """Run a family's builder only where its record allows."""
        family: FrameFamily = _FAMILIES[family_id]
        if not family.allows(
            era=self.request.era, location=location, role=role, cls=cls
        ):
            raise ValueError(
                f"frame family {family_id!r} does not allow era "
                f"{self.request.era.value}, location {location.value}, "
                f"role {role}"
            )
        return builder()

    # -- slot helpers -------------------------------------------------

    def subj(self) -> str:
        return self.company if self.rng.random() < 0.22 else self.subject

    def subj_plural(self, subject: str) -> bool:
        return subject == "We"

    def possessive(self, subject: str) -> str:
        if subject == "We":
            return "our"
        if subject == "Management":
            return "the Company's"
        return f"{subject}'s"

    def verb(
        self,
        lexeme: str,
        tense: str,
        subject: str,
        *,
        negated: bool = False,
        role: str | None = None,
    ):
        return self.engine.inflect(
            lexeme,
            tense=tense,
            subject_plural=self.subj_plural(subject),
            negated=negated,
            role=role,
        )

    def opener(self) -> str:
        return self.rng.choice(_SLOTS["openers"]).format(date=self.date)

    def class_data(self, cls: RiskClass) -> dict:
        return _SLOTS["classes"][cls.value]

    def place_instruments(
        self, cls: RiskClass, kind: PositionKind
    ) -> list[Composition]:
        if self.request.ccirs is not None and cls in (
            RiskClass.FX,
            RiskClass.IR,
        ):
            return self._place_ccirs(cls)
        if cls in self._placed:
            return self._placed[cls]
        # The count draw: persona magnitude first, else position
        # kind; the draw sequence is unchanged by the table form.
        if self.persona is not None:
            magnitude = self.persona.exposures[cls].magnitude
            count = {
                MagnitudeBand.DOMINANT: (2, 3),
                MagnitudeBand.MATERIAL: (1, 2),
            }.get(magnitude, (1, 1))
        elif kind is PositionKind.HELD:
            count = (1, 3)
        elif kind is PositionKind.DESIGNATED:
            count = (1, 2)
        else:
            count = (1, 1)
        count = self.rng.randint(*count) if count != (1, 1) else 1
        pool = compositions_for(_COMPOSITIONS, cls, self.request.era)
        chosen = self.rng.sample(pool, min(count, len(pool)))
        action = self.actions.get(cls)
        for composition in chosen:
            state = InstrumentState(
                risk_class=cls,
                composition=composition.key,
                position=kind,
                stance=stance_for(composition, len(self.instruments)),
                designated=kind is PositionKind.DESIGNATED,
                dedesignated=(
                    action is ActionKind.DEDESIGNATE
                    or action is ActionKind.DISCONTINUE
                    or (kind is PositionKind.EXITED and self.rng.random() < 0.5)
                ),
                # Evidence facts and the crypto flag project onto
                # state at placement (Intents 13/15, M7).
                crypto=composition.crypto,
                notional_amount=self.fact_rng.randint(5, 950),
                bs_location=self.fact_rng.choice(tables.row_locations()),
                valuation_context=self.fact_rng.choice(_SLOTS["valuation_contexts"]),
            )
            self.instruments.append(state)
        self._placed[cls] = chosen
        return chosen

    def _place_ccirs(self, cls: RiskClass) -> list[Composition]:
        """Place the cross-currency swap's projected rows, once.

        The double-grounding projection (Intent 18): one
        instrument, one row per grounded class, the rows sharing
        the link identity and each carrying the ccirs flag — plus,
        for the plain configuration, the defeated class's row in
        non-use form, the defeating evidence in state (R-B1 v2).
        """
        spec = self.request.ccirs
        assert spec is not None
        composition = _COMPOSITIONS["cross_currency_swap"]
        if not self._ccirs_placed:
            entry_year = self.year - self.rng.randint(0, 3)
            maturity_year = self.year + self.rng.randint(2, 10)
            for grounded in spec.grounded_classes():
                kind = self.plan[grounded]
                self.instruments.append(
                    InstrumentState(
                        risk_class=grounded,
                        composition=composition.key,
                        position=kind,
                        designated=kind is PositionKind.DESIGNATED,
                        link_id="ccirs",
                        ccirs=True,
                        entry_year=entry_year,
                        maturity_year=maturity_year,
                    )
                )
                self._placed[grounded] = [composition]
            defeated = spec.defeated_class()
            if defeated is not None:
                self.instruments.append(
                    InstrumentState(
                        risk_class=defeated,
                        composition=composition.key,
                        position=PositionKind.NONUSE,
                        link_id="ccirs",
                        ccirs=True,
                    )
                )
                self._placed[defeated] = []
            self._ccirs_placed = True
        return self._placed.get(cls, [])

    def exposure_phrase(self, cls: RiskClass, kind: PositionKind) -> str:
        """The hedged-item phrase for a class, from exposure records.

        A persona's stated composition key pins the phrase; the
        record must pair with the projected role.
        """
        if self.persona is not None:
            key = self.persona.exposures[cls].composition
            if key:
                record = _EXPOSURES[key]
                if record.risk_class is not cls or not record.pairs_with(kind):
                    raise ValueError(
                        f"persona exposure composition {key!r} does not "
                        f"pair with class {cls.value} in role {kind.value}"
                    )
                return record.phrase
        pairing = [
            record for record in _EXPOSURES_BY_CLASS[cls] if record.pairs_with(kind)
        ]
        return self.rng.choice(pairing or _EXPOSURES_BY_CLASS[cls]).phrase

    # -- the one category-section composer ------------------------------

    def class_section(self, cls: RiskClass, location: StatementLocation) -> list[str]:
        """One composer path for every class, driven by class data
        and the plan — no per-class implementations."""
        kind = self.plan.get(cls, PositionKind.ABSENT)
        if kind is PositionKind.ABSENT:
            return []
        band = self.request.length_band
        action = self.actions.get(cls)
        section: list[str] = []
        role = kind.value

        def emit(family_id, builder, *, role_override=None, required=False):
            check_role = role_override or role
            if self.allowed(family_id, location, check_role, cls):
                section.append(
                    self.run_family(family_id, location, check_role, cls, builder)
                )
            elif required:
                raise ValueError(
                    f"frame family {family_id!r} required for class "
                    f"{cls.value} in role {check_role} but not allowed at "
                    f"{location.value}"
                )

        if location is StatementLocation.NOTES:
            # The notes branch is a dispatch table: the action, then
            # the position kind, select the (family, builder) steps
            # in order; every step still passes through `emit`'s
            # allowance check, so the table changes no behavior.
            steps: list = []
            if action is ActionKind.INITIATE:
                steps.append(
                    ("initiate", lambda: sentences.initiate_sentence(self, cls, kind))
                )
            elif action in (ActionKind.INCREASE, ActionKind.DECREASE):
                steps += [
                    ("change", lambda: sentences.change_sentence(self, cls, action)),
                    ("position", lambda: sentences.position_sentence(self, cls, kind)),
                ]
            elif action in (ActionKind.DEDESIGNATE, ActionKind.DISCONTINUE):
                event = {
                    ActionKind.DEDESIGNATE: sentences.dedesignate_sentence,
                    ActionKind.DISCONTINUE: sentences.discontinue_sentence,
                }[action]
                steps += [
                    (action.value, lambda: event(self, cls)),
                    ("position", lambda: sentences.position_sentence(self, cls, kind)),
                ]
            elif kind in (PositionKind.HELD, PositionKind.DESIGNATED):
                if self.request.ccirs is not None and cls is RiskClass.FX:
                    # The swap is the fx position; its realization
                    # is the ccirs family, not the generic position
                    # frame (Intent 18).
                    steps.append(("ccirs", lambda: sentences.ccirs_sentence(self)))
                else:
                    steps.append(
                        (
                            "position",
                            lambda: sentences.position_sentence(self, cls, kind),
                        )
                    )
            if kind is PositionKind.HELD:
                steps.append(("purpose", lambda: sentences.purpose_sentence(self, cls)))
            if kind is PositionKind.DESIGNATED:
                steps.append(
                    ("designation", lambda: sentences.designation_sentence(self, cls))
                )
                if band is not LengthBand.SHORT:
                    steps.append(
                        (
                            "effectiveness",
                            lambda: sentences.effectiveness_sentence(self, cls),
                        )
                    )
            if kind in _POSITION_KINDS:
                if cls is RiskClass.EQ and any(
                    c.key == "warrant" for c in self._placed.get(cls, [])
                ):
                    steps.append(
                        ("warrant", lambda: sentences.warrant_sentence(self, cls))
                    )
                steps.append(
                    ("notional", lambda: sentences.notional_sentence(self, cls))
                )
            if kind is PositionKind.EXITED:
                steps.append(("exit", lambda: sentences.exit_sentence(self, cls)))
            if kind is PositionKind.MENTION_ONLY:
                steps.append(("mention", lambda: sentences.mention_sentence(self, cls)))
            if kind is PositionKind.NONUSE:
                steps.append(("nonuse", lambda: sentences.nonuse_sentence(self, cls)))
                if band is LengthBand.LONG:
                    steps.append(
                        ("nonuse", lambda: sentences.nonuse_sentence(self, cls))
                    )
            step = stock.class_stock_step(self, cls, kind, band)
            if step is not None:
                steps.append(step)
            for family_id, builder in steps:
                emit(family_id, builder)
        elif location is StatementLocation.MDNA:
            if kind in (PositionKind.HELD, PositionKind.DESIGNATED):
                emit("summary", lambda: sentences.summary_sentence(self, cls, kind))
            elif kind is PositionKind.EXITED:
                emit("exit", lambda: sentences.exit_sentence(self, cls))
            elif kind is PositionKind.MENTION_ONLY:
                emit("mention", lambda: sentences.mention_sentence(self, cls))
            elif kind is PositionKind.NONUSE:
                emit("nonuse", lambda: sentences.nonuse_sentence(self, cls))
        elif location is StatementLocation.RISK_FACTORS:
            if kind is PositionKind.NONUSE:
                emit("nonuse", lambda: sentences.nonuse_sentence(self, cls))
            else:
                emit(
                    "mention",
                    lambda: sentences.mention_sentence(self, cls),
                    role_override=PositionKind.MENTION_ONLY.value,
                )
            if kind in _POSITION_KINDS and band is LengthBand.LONG:
                emit("sensitivity", lambda: sentences.sensitivity_sentence(self, cls))
        elif location is StatementLocation.FINANCIAL_STATEMENTS:
            # Position kinds are realized by the table family at the
            # section level; this path carries the non-position legs.
            if kind is PositionKind.NONUSE:
                emit("nonuse", lambda: sentences.nonuse_sentence(self, cls))
            elif kind is PositionKind.MENTION_ONLY:
                emit("mention", lambda: sentences.mention_sentence(self, cls))
        return section

    def compose(self) -> Specimen:
        request = self.request
        table_placement = register_for(request.era).table_placement
        sections: list[str] = []
        for index, location in enumerate(request.locations):
            heading = _SLOTS["headings"][location.value]
            body: list[str] = []
            if index == 0:
                # The document families of the first section, each
                # gated on its own condition and the family record.
                doc_families = (
                    ("identity", sentences.identity_sentence, self.persona is not None),
                    ("standards", sentences.standards_sentence, True),
                    ("generic_use", sentences.generic_use_sentence, request.gen_use),
                    (
                        "forward_looking",
                        lambda c: stock.stock_sentence(c, "forward_looking"),
                        request.length_band is not LengthBand.SHORT,
                    ),
                )
                for family_id, builder, wanted in doc_families:
                    if wanted and self.allowed(family_id, location, "document"):
                        body.append(
                            self.run_family(
                                family_id,
                                location,
                                "document",
                                None,
                                lambda b=builder: b(self),
                            )
                        )
            has_positions = any(kind in _POSITION_KINDS for kind in self.plan.values())
            if location is table_placement and has_positions:
                # The table family rides at the register's placement (6c; F25).
                if location is not StatementLocation.FINANCIAL_STATEMENTS:
                    for cls in RiskClass:
                        body.extend(self.class_section(cls, location))
                table_role = next(
                    kind.value for kind in self.plan.values() if kind in _POSITION_KINDS
                )
                body.append(
                    self.run_family(
                        "table",
                        location,
                        table_role,
                        None,
                        lambda: tables.table_block(self, TableKind.FAIR_VALUE_GRID)[0],
                    )
                )
            else:
                for cls in RiskClass:
                    body.extend(self.class_section(cls, location))
            if index == 0 and request.length_band is not LengthBand.SHORT:
                coverage = (
                    self.persona.policy_coverage if self.persona is not None else "full"
                )
                tail_families = (
                    ("embedded", sentences.embedded_sentence, has_positions),
                    ("policy", sentences.policy_sentence, coverage != "none"),
                    (
                        "counterparty",
                        sentences.counterparty_sentence,
                        coverage == "full",
                    ),
                    (
                        "legal_proceedings",
                        lambda c: stock.stock_sentence(c, "legal_proceedings"),
                        request.length_band is LengthBand.LONG,
                    ),
                    (
                        "ownership",
                        lambda c: stock.stock_sentence(c, "ownership"),
                        request.length_band is LengthBand.LONG,
                    ),
                )
                for family_id, builder, wanted in tail_families:
                    if wanted and self.allowed(family_id, location, "document"):
                        body.append(
                            self.run_family(
                                family_id,
                                location,
                                "document",
                                None,
                                lambda b=builder: b(self),
                            )
                        )
            sections.append(heading + "\n" + " ".join(body))
        text = "\n\n".join(sections)
        counts: dict[RiskClass, int] = {}
        exposure_map: dict[RiskClass, bool] = {}
        for cls in self.plan:
            # Counts derive from position instruments only: a row
            # carrying no position (the defeated class's defeating-
            # evidence row, Intent 18) is state, not exposure —
            # counting it would repeat the D5 miscount in new form.
            placed = [
                i
                for i in self.instruments
                if i.risk_class is cls and is_position_instrument(i)
            ]
            counts[cls] = len(placed)
            exposure_map[cls] = bool(placed)
        scenario_extra: dict = {}
        if request.ccirs is not None:
            scenario_extra["ccirs"] = {
                "form": request.ccirs.form.value,
                "rate_framing": request.ccirs.rate_framing,
                "grounded": [cls.value for cls in request.ccirs.grounded_classes()],
            }
        if request.gen_use:
            scenario_extra["gen_use"] = True
        state = StateRecord(
            seed=request.seed,
            era=request.era,
            era_register_version=_register_version(request.era),
            scenario={
                "positions": {
                    cls.value: kind.value for cls, kind in request.positions.items()
                },
                "projection": {
                    cls.value: kind.value for cls, kind in self.plan.items()
                },
                "actions": [
                    {"class": a.risk_class.value, "kind": a.kind.value}
                    for a in request.actions
                ],
                "persona": (
                    {
                        "name": self.persona.name,
                        "industry": self.persona.industry,
                    }
                    if self.persona is not None
                    else None
                ),
                "length_band": request.length_band.value,
                "locations": [loc.value for loc in request.locations],
                "fiscal_year": self.year,
                "subject": self.subject,
                "company": self.company,
                "crossings": [
                    {"lexeme": c.lexeme, "slot": c.slot, "form": c.form}
                    for c in self.engine.crossings
                ],
                "tables": [t.as_scenario() for t in self.tables],
                **scenario_extra,
            },
            instruments=tuple(self.instruments),
            exposure_counts=counts,
            exposure_map=exposure_map,
            realized_near_pairs=(),
            gen_use=GenUse() if request.gen_use else None,
            json_summary={
                "derivatives": [
                    {
                        "class": i.risk_class.value,
                        "composition": i.composition,
                        "position": i.position.value,
                    }
                    for i in self.instruments
                ],
                "tables": [t.kind.value for t in self.tables],
                "stub": False,
            },
        )
        return Specimen(text=text, state=state)


def generate(request: SpecimenRequest) -> Specimen:
    """Generate one specimen from a request, deterministically.

    Near-pair realization is the co-occurrence step's surface; a
    request naming near pairs is refused here.
    """
    if request.cooccurrence.near_pairs:
        raise ValueError(
            "near-pair realization belongs to the co-occurrence step; "
            "generate() realizes position and non-use patterns only"
        )
    return _Composer(request).compose()


def generate_panel(requests: Iterable[SpecimenRequest]) -> list[Specimen]:
    """The batch form: the on-demand API iterated over a request
    list, each specimen seeded by its own request. Output goes
    only to the caller: no files, no dataset writer.
    """
    return [generate(request) for request in requests]
