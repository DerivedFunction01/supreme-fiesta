"""Accounting-standards-update prose, per era (plan step 6k).

Every filer carries the "recently issued accounting
pronouncements" passage: a paragraph (or a short section) naming
a pronouncement the FASB or the SEC staff has lately put out,
stating when it was issued and when it takes effect, and taking
a stance toward it — adopted, with the effect stated or with no
material effect; not yet adopted, with the expected effect
stated or still under evaluation. The revival carried standards
*language* (the era registers' citation sets, the FAS 133
adoption specimen in `generator2.aoci`) but no family that
generates the update passage itself. This module is that family.

The stock is a catalog of real pronouncements, carried as data
(`generator2/data/standards_updates.json`): citation, title,
issuance month and year, the first fiscal year adoption is
required, and whether early adoption is permitted. The phrase
shapes the family renders — issuance verbs, adoption verbs,
effective-date and impact-result phrases — are the tagger's
standards vocabulary of record (`acct_std.py`, the census's
surviving standards carrier), and the specimens are mined from
the fixture stores' attested update passages, era by era.

Construction rules, all enforced before any prose renders:

- Era gating. A pronouncement serves only the era registers its
  record names. ASU-numbered forms begin with the 2009 numbering
  and serve only the fas161 and offsetting registers — an ASU can
  never appear in a pre2001 or fas133 specimen. SFAS forms serve
  the pre2001, fas133, and fas161 registers (the 2007-2008
  statements adopted in 2009 are fas161 update prose) and never
  the offsetting register, whose update prose cites ASUs.
- Date consistency. A pronouncement never serves a fiscal year
  before its issuance year — an update issued after the specimen's
  fiscal year is a construction error, refused. Nor does it serve
  a year long past its adoption window: the passage is a
  *recently issued / recently adopted* form, so the fiscal year
  must fall within the recency bound the record's dates set.
- Stance consistency. Before the required-adoption year the
  stance is one of the open forms — currently evaluating, not yet
  adopted with an expected-effect statement, or early adopted
  where the pronouncement permits it. From the required year on,
  the stance is an adopted form: with the effect stated, or with
  no material effect. A caller naming a stance the dates forbid
  is refused.

The family places no instruments and grounds no class. Where an
update's subject is derivatives (SFAS 133, ASU 2010-11, FSP FAS
133-1), the prose still grounds nothing by itself: the state
record carries `grounds_no_class` as an explicit truth and names
the derivative subject, so the distinction is proved from state,
not asserted from the prose.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from generator2.contracts import (
    Era,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
)
from generator2.eras import load_register, register_version
from generator2.generate import _Composer

_DATA = Path(__file__).parent / "data" / "standards_updates.json"

_MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

# Adoption stances, by the filer's relation to the pronouncement.
ADOPTED_EFFECT = "adopted_effect"  # adopted; the effect is stated
ADOPTED_NO_EFFECT = "adopted_no_effect"  # adopted; no material effect
EARLY_ADOPTED = "early_adopted"  # adopted ahead of the required year
NOT_YET_ADOPTED = "not_yet_adopted"  # pending; expected effect stated
EVALUATING = "evaluating"  # pending; the impact is under evaluation

_OPEN_STANCES = (EVALUATING, NOT_YET_ADOPTED)
_ADOPTED_STANCES = (ADOPTED_EFFECT, ADOPTED_NO_EFFECT)

_FORM_ISSUERS = {
    "sfas": "the Financial Accounting Standards Board (FASB)",
    "asu": "the Financial Accounting Standards Board (FASB)",
    "fsp": "the Financial Accounting Standards Board (FASB)",
    "eitf": "the Emerging Issues Task Force (EITF)",
    "sab": "the Securities and Exchange Commission staff",
    "dig": "the Derivatives Implementation Group (DIG)",
}


@dataclass(frozen=True)
class Pronouncement:
    """One pronouncement in the update catalog, as data."""

    id: str
    form: str  # sfas | asu | fsp | eitf | sab | dig
    number: str
    title: str
    subject: str
    issued_year: int
    issued_month: int
    effective_fiscal_year: int
    early_adoption_permitted: bool
    derivative_subject: bool
    eras: tuple[Era, ...]
    # Whether the pronouncement's own transition runs through a
    # cumulative-effect adjustment — the only transition form the
    # adopted-with-effect stance may state.
    cumulative_effect_transition: bool = False

    @property
    def citation(self) -> str:
        """The short citation a passage names the pronouncement by."""
        if self.form == "sfas":
            return f"SFAS No. {self.number}"
        if self.form == "asu":
            return f"ASU {self.number}"
        if self.form == "fsp":
            return f"FSP {self.number}"
        if self.form == "eitf":
            return f"EITF Issue No. {self.number}"
        if self.form == "sab":
            return f"SAB No. {self.number}"
        return f"DIG Issue {self.number}"

    @property
    def long_citation(self) -> str:
        """The spelled-out citation of the issuance sentence."""
        if self.form == "sfas":
            return (
                f"Statement of Financial Accounting Standards "
                f"No. {self.number}"
            )
        if self.form == "asu":
            return f"Accounting Standards Update No. {self.number}"
        if self.form == "fsp":
            return f"FASB Staff Position {self.number}"
        if self.form == "eitf":
            return f"EITF Issue No. {self.number}"
        if self.form == "sab":
            return f"Staff Accounting Bulletin No. {self.number}"
        return f"Statement 133 Implementation Issue No. {self.number}"

    def serves_year(self, fiscal_year: int) -> bool:
        """The recency bound: recently issued or adoption-current.

        A pronouncement serves a specimen whose fiscal year is no
        earlier than its issuance and no later than the later of
        one year past its required-adoption year and three years
        past its issuance — the window in which a filer carries it
        as an update passage at all.
        """
        if fiscal_year < self.issued_year:
            return False
        last = max(self.effective_fiscal_year + 1, self.issued_year + 3)
        return fiscal_year <= last


def _load_catalog() -> tuple[Pronouncement, ...]:
    data = json.loads(_DATA.read_text(encoding="utf-8"))
    records = []
    for record in data["pronouncements"]:
        entry = Pronouncement(
            id=record["id"],
            form=record["form"],
            number=record["number"],
            title=record["title"],
            subject=record["subject"],
            issued_year=int(record["issued_year"]),
            issued_month=int(record["issued_month"]),
            effective_fiscal_year=int(record["effective_fiscal_year"]),
            early_adoption_permitted=bool(record["early_adoption_permitted"]),
            derivative_subject=bool(record["derivative_subject"]),
            eras=tuple(Era(name) for name in record["eras"]),
            cumulative_effect_transition=bool(
                record.get("cumulative_effect_transition", False)
            ),
        )
        _validate(entry)
        records.append(entry)
    return tuple(records)


def _validate(entry: Pronouncement) -> None:
    """Load-time consistency: the catalog cannot state an era or
    date combination the construction rules would have to refuse."""
    if entry.effective_fiscal_year < entry.issued_year:
        raise ValueError(
            f"{entry.id}: effective fiscal year precedes issuance"
        )
    if not 1 <= entry.issued_month <= 12:
        raise ValueError(f"{entry.id}: issuance month out of range")
    if entry.form == "asu":
        if entry.issued_year < 2009:
            raise ValueError(
                f"{entry.id}: ASU numbering begins in 2009; the "
                "record predates it"
            )
        if Era.PRE2001 in entry.eras or Era.FAS133 in entry.eras:
            raise ValueError(
                f"{entry.id}: an ASU record may serve only the "
                "fas161 and offsetting registers"
            )
    if entry.form == "sfas" and Era.OFFSETTING_ASU in entry.eras:
        raise ValueError(
            f"{entry.id}: no SFAS record serves the offsetting "
            "register; its update prose cites ASUs"
        )


_CATALOG = _load_catalog()


def load_pronouncements() -> tuple[Pronouncement, ...]:
    """The full update catalog, in data-file order."""
    return _CATALOG


def pronouncements_for(era: Era, fiscal_year: int) -> tuple[Pronouncement, ...]:
    """The records an era register's specimen of a fiscal year may
    cite: era-gated, then date-gated by `serves_year`."""
    return tuple(
        entry
        for entry in _CATALOG
        if era in entry.eras and entry.serves_year(fiscal_year)
    )


def valid_stances(entry: Pronouncement, fiscal_year: int) -> tuple[str, ...]:
    """The stances the record's dates permit in a fiscal year."""
    if fiscal_year >= entry.effective_fiscal_year:
        if entry.cumulative_effect_transition:
            return _ADOPTED_STANCES
        return (ADOPTED_NO_EFFECT,)
    stances = list(_OPEN_STANCES)
    if entry.early_adoption_permitted:
        stances.append(EARLY_ADOPTED)
    return tuple(stances)


def _services(seed: int, era: Era, fiscal_year: int | None) -> _Composer:
    """A composer borrowed for its services (subject, date, seeded
    draw), as the sibling family modules borrow it. Its document
    is never composed; the family assembles its own text and
    state. The request's fiscal year, when named, is the
    specimen's; otherwise the composer draws one in the era's
    range."""
    return _Composer(
        SpecimenRequest(
            seed=seed,
            era=era,
            positions={RiskClass.IR: PositionKind.NONUSE},
            fiscal_year=fiscal_year,
        )
    )


def _empty_state(seed: int, era: Era, scenario: dict) -> StateRecord:
    counts = {cls: 0 for cls in RiskClass}
    return StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario=scenario,
        instruments=(),
        exposure_counts=counts,
        exposure_map={cls: False for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={"derivatives": [], "stub": False},
    )


def _issuance_sentence(composer: _Composer, entry: Pronouncement) -> str:
    month = _MONTHS[entry.issued_month - 1]
    issuer = _FORM_ISSUERS[entry.form]
    if composer.rng.random() < 0.5:
        return (
            f"In {month} {entry.issued_year}, {issuer} issued "
            f"{entry.long_citation}, \u201c{entry.title},\u201d which "
            f"addresses {entry.subject}."
        )
    return (
        f"{entry.long_citation}, \u201c{entry.title},\u201d was issued "
        f"by {issuer} in {month} {entry.issued_year} and addresses "
        f"{entry.subject}."
    )


def _effective_clause(entry: Pronouncement) -> str:
    return (
        f"The guidance is effective for fiscal years beginning "
        f"after December 15, {entry.effective_fiscal_year - 1}, "
        f"and interim periods within those fiscal years"
    )


def _stance_sentence(
    composer: _Composer, entry: Pronouncement, stance: str
) -> str:
    subject = composer.subj()
    citation = entry.citation
    if stance == ADOPTED_NO_EFFECT:
        return composer.rng.choice(
            (
                f"{subject} adopted {citation} effective "
                f"January 1, {entry.effective_fiscal_year}; the "
                f"adoption did "
                f"not have a material effect on {composer.possessive(subject)} "
                f"financial position or results of operations.",
                f"The adoption of {citation} did not have a "
                f"material effect on {composer.possessive(subject)} "
                f"consolidated financial statements.",
            )
        )
    if stance == ADOPTED_EFFECT:
        amount = composer.rng.randint(1, 95)
        return composer.rng.choice(
            (
                f"Upon adoption of {citation} on January 1, "
                f"{entry.effective_fiscal_year}, {subject} recorded "
                f"a cumulative-effect adjustment of ${amount} "
                f"million, net of tax, to the opening balance of "
                f"retained earnings.",
                f"{subject} adopted {citation} effective January 1, "
                f"{entry.effective_fiscal_year}; the adoption "
                f"increased {composer.possessive(subject)} reported "
                f"net assets by ${amount} million through a "
                f"cumulative-effect adjustment.",
            )
        )
    if stance == EARLY_ADOPTED:
        return (
            f"{subject} elected to early adopt {citation} in "
            f"fiscal {composer.year}; the adoption did not have "
            f"a material effect on {composer.possessive(subject)} "
            f"financial position or results of operations."
        )
    if stance == NOT_YET_ADOPTED:
        expectation = composer.rng.choice(
            (
                f"is not expected to have a material effect on "
                f"{composer.possessive(subject)} financial position "
                f"or results of operations",
                f"is expected to expand the disclosures "
                f"{subject} provides about {entry.subject}",
            )
        )
        return (
            f"{subject} has not yet adopted {citation}; its "
            f"adoption {expectation}."
        )
    # EVALUATING
    return composer.rng.choice(
        (
            f"{subject} is currently evaluating the impact of "
            f"{citation} on {composer.possessive(subject)} financial "
            f"statements and has not yet determined the effect of "
            f"its adoption.",
            f"{subject} is currently evaluating the effect that "
            f"adoption of {citation} will have on "
            f"{composer.possessive(subject)} consolidated financial "
            f"position and results of operations.",
        )
    )


_HEADINGS = {
    Era.PRE2001: "Recent Accounting Pronouncements",
    Era.FAS133: "Recent Accounting Pronouncements",
    Era.FAS161: "Recently Issued Accounting Pronouncements",
    Era.OFFSETTING_ASU: "Recently Issued Accounting Pronouncements",
}


def standards_update_specimen(
    seed: int,
    era: Era,
    fiscal_year: int | None = None,
    pronouncement: str | None = None,
    stance: str | None = None,
    headed: bool = False,
) -> Specimen:
    """One standards-update passage, proved from its state.

    The pronouncement is drawn from the era- and date-gated pool
    unless named by id; the stance is drawn from the stances the
    record's dates permit in the specimen's fiscal year unless
    named. A named pronouncement or stance the gates forbid raises
    ValueError — the construction errors (an update issued after
    the fiscal year, an ASU in a pre-codification register, an
    adopted stance before the required year) are refused, never
    rendered.
    """
    register = load_register(era)  # the register is the gating truth
    composer = _services(seed, era, fiscal_year)
    year = composer.year
    if pronouncement is not None:
        entry = next(
            (item for item in _CATALOG if item.id == pronouncement), None
        )
        if entry is None:
            raise ValueError(f"unknown pronouncement {pronouncement!r}")
        if era not in entry.eras:
            raise ValueError(
                f"{entry.citation} serves no {era.value} specimen; "
                f"its registers are "
                f"{', '.join(item.value for item in entry.eras)}"
            )
        if not entry.serves_year(year):
            raise ValueError(
                f"{entry.citation} was issued in "
                f"{entry.issued_year} and cannot serve a fiscal "
                f"{year} specimen"
            )
    else:
        pool = pronouncements_for(era, year)
        if not pool:
            raise ValueError(
                f"no pronouncement in the catalog serves a fiscal "
                f"{year} specimen under the {era.value} register"
            )
        entry = composer.rng.choice(pool)
    permitted = valid_stances(entry, year)
    if stance is not None:
        if stance not in permitted:
            raise ValueError(
                f"stance {stance!r} is not open for "
                f"{entry.citation} in fiscal {year}; the dates "
                f"permit {', '.join(permitted)}"
            )
        chosen = stance
    else:
        chosen = composer.rng.choice(permitted)
    sentences = [
        _issuance_sentence(composer, entry),
        _effective_clause(entry) + ".",
        _stance_sentence(composer, entry, chosen),
    ]
    text = " ".join(sentences)
    if headed:
        text = f"{_HEADINGS[era]}\n\n{text}"
    state = _empty_state(
        seed,
        era,
        {
            "family": "standards_update",
            "fiscal_year": year,
            "register_placements": [
                placement.value for placement in register.placements
            ],
            "pronouncement": {
                "id": entry.id,
                "form": entry.form,
                "citation": entry.citation,
                "title": entry.title,
                "issued_year": entry.issued_year,
                "issued_month": entry.issued_month,
                "effective_fiscal_year": entry.effective_fiscal_year,
                "early_adoption_permitted": entry.early_adoption_permitted,
                "derivative_subject": entry.derivative_subject,
            },
            "stance": chosen,
            # The passage is document prose: it places no
            # instrument and grounds no class, even where the
            # update's own subject is derivatives.
            "grounds_no_class": True,
        },
    )
    return Specimen(text=text, state=state)
