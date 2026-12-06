"""Verb paradigm inventory and the attested-crossing engine.

The paradigm data under `data/paradigms/` carries, per lexeme, the
attested inflections (the `VerbParadigm` shape from
`derivative_user.apps.generator2.contracts`). The engine crosses only those forms: a
crossing names a lexeme and a form slot, and the engine returns the
paradigm's form for that slot. Any attempt to place a form that is
not the paradigm's attested form for the slot raises
`UnattestedCrossing` at composition time — the rev2 bare-plural
crossing cure, generalized to every inflection slot.

Agreement is resolved mechanically by the engine, never by the
frame: a present-tense crossing takes `third_singular` for a
singular subject and `base` for a plural subject, and a negated
crossing takes `base` behind the agreeing do-support. That is the
seam where old2 manufactured its collapsed forms ("positions
requires", "document our hedging"); here the collapsed outputs are
unrepresentable, because the frame never writes a verb form itself.

Each paradigm file is one role of the role taxonomy (Intent 3):
accounting verbs state what the books do, position verbs state
what the firm does with instruments, risk verbs state what the
program does to exposures. A lexeme's role is its source file,
recorded by the loader; a crossing that names a role the lexeme
does not carry raises `UnattestedCrossing`, so an accounting verb
cannot silently fill a position slot.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from derivative_user.apps.generator2.contracts import VerbParadigm
from derivative_user.apps.generator2.paths import PARADIGMS_DIR

DATA_DIR = PARADIGMS_DIR

FORM_SLOTS = (
    "base",
    "third_singular",
    "past",
    "past_participle",
    "present_participle",
)

# The role taxonomy (Intent 3): each paradigm file is one role.
# A file with no registered role fails the role load — the
# taxonomy is closed, and a new paradigm file names its role
# here before its lexemes can be role-crossed.
ROLE_BY_FILE = {
    "accounting_verbs.json": "accounting",
    "position_verbs.json": "position",
    "risk_verbs.json": "risk_management",
}
ROLES = tuple(ROLE_BY_FILE.values())


class UnattestedCrossing(ValueError):
    """A crossing named a form the paradigm does not attest."""


@dataclass(frozen=True)
class Crossing:
    """One placed verb form, recorded for the state record."""

    lexeme: str
    slot: str
    form: str


def load_paradigms(data_dir: Path = DATA_DIR) -> dict[str, VerbParadigm]:
    """Load every paradigm record under `data_dir`, keyed by lexeme.

    A record missing a form or its attestation fails inside
    `VerbParadigm` construction; a duplicate lexeme fails here.
    """
    paradigms: dict[str, VerbParadigm] = {}
    for path in sorted(data_dir.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for record in payload["paradigms"]:
            paradigm = VerbParadigm(**record)
            if paradigm.lexeme in paradigms:
                raise ValueError(f"duplicate paradigm for {paradigm.lexeme!r}")
            paradigms[paradigm.lexeme] = paradigm
    if not paradigms:
        raise ValueError(f"no paradigm records under {data_dir}")
    return paradigms


def load_roles(data_dir: Path = DATA_DIR) -> dict[str, str]:
    """Every lexeme's role, keyed by lexeme (Intent 3).

    The role is the paradigm's source file under ROLE_BY_FILE;
    a paradigm file with no registered role raises, so the
    taxonomy cannot silently grow an unroled file.
    """
    roles: dict[str, str] = {}
    for path in sorted(data_dir.glob("*.json")):
        if path.name not in ROLE_BY_FILE:
            raise ValueError(
                f"paradigm file {path.name!r} carries no registered "
                f"role; the taxonomy is {ROLE_BY_FILE}"
            )
        payload = json.loads(path.read_text(encoding="utf-8"))
        for record in payload["paradigms"]:
            roles[record["lexeme"]] = ROLE_BY_FILE[path.name]
    return roles


class VerbEngine:
    """Crosses lexemes to attested forms and records every crossing."""

    def __init__(
        self,
        paradigms: dict[str, VerbParadigm],
        roles: dict[str, str] | None = None,
    ) -> None:
        self._paradigms = dict(paradigms)
        self._roles = dict(roles) if roles else {}
        self.crossings: list[Crossing] = []

    def role_of(self, lexeme: str) -> str | None:
        """The role a lexeme carries, or None on an unroled engine."""
        self.paradigm(lexeme)
        return self._roles.get(lexeme)

    def _require_role(self, lexeme: str, role: str | None) -> None:
        if role is None:
            return
        carried = self._roles.get(lexeme)
        if carried is not None and carried != role:
            raise UnattestedCrossing(
                f"crossing {lexeme!r} named role {role!r}; the "
                f"lexeme carries role {carried!r}"
            )

    def paradigm(self, lexeme: str) -> VerbParadigm:
        try:
            return self._paradigms[lexeme]
        except KeyError:
            raise UnattestedCrossing(f"no paradigm carries lexeme {lexeme!r}") from None

    def form(self, lexeme: str, slot: str) -> str:
        """The attested form for a slot, without placing a crossing."""
        if slot not in FORM_SLOTS:
            raise UnattestedCrossing(f"slot {slot!r} is not a paradigm slot")
        return self.paradigm(lexeme).form(slot)

    def validate_crossing(self, lexeme: str, slot: str, form: str) -> None:
        """Reject a produced form that is not the slot's attested form.

        This is the compile-time validator: frame composition calls
        it (through `inflect`) before any form reaches the prose, so
        an unattested crossing fails the generation, never the read.
        """
        attested = self.form(lexeme, slot)
        if form != attested:
            raise UnattestedCrossing(
                f"crossing {lexeme!r}/{slot} produced {form!r}; "
                f"the paradigm attests {attested!r}"
            )

    def place(self, lexeme: str, slot: str, *, role: str | None = None) -> str:
        """Place a single crossing in a named slot and return its form.

        Frames that build their own construction around the verb —
        passives, modal phrases — place the verb's form through here
        so the form is validated and recorded exactly as `inflect`
        crossings are. A named `role` the lexeme does not carry
        raises (Intent 3).
        """
        self._require_role(lexeme, role)
        token = self.form(lexeme, slot)
        self.validate_crossing(lexeme, slot, token)
        self.crossings.append(Crossing(lexeme=lexeme, slot=slot, form=token))
        return token

    def inflect(
        self,
        lexeme: str,
        *,
        tense: str,
        subject_plural: bool = False,
        negated: bool = False,
        role: str | None = None,
    ) -> str:
        """Place a crossing and return its surface string.

        `tense` is one of "present", "past", "present_perfect",
        "infinitive". The returned string includes any do-support or
        perfect auxiliary; the recorded crossing carries the verb's
        own form form_text and the slot it came from. A named `role`
        the lexeme does not carry raises (Intent 3).
        """
        self._require_role(lexeme, role)
        if tense == "present":
            if negated:
                slot, form_text = "base", self.form(lexeme, "base")
                surface = f"{'do' if subject_plural else 'does'} not {form_text}"
            else:
                slot = "base" if subject_plural else "third_singular"
                form_text = self.form(lexeme, slot)
                surface = form_text
        elif tense == "past":
            if negated:
                slot, form_text = "base", self.form(lexeme, "base")
                surface = f"did not {form_text}"
            else:
                slot, form_text = "past", self.form(lexeme, "past")
                surface = form_text
        elif tense == "present_perfect":
            slot, form_text = "past_participle", self.form(lexeme, "past_participle")
            auxiliary = "have" if subject_plural else "has"
            surface = f"{auxiliary} {'not ' if negated else ''}{form_text}"
        elif tense == "infinitive":
            slot, form_text = "base", self.form(lexeme, "base")
            surface = f"to {form_text}"
        else:
            raise ValueError(f"unknown tense {tense!r}")
        self.validate_crossing(lexeme, slot, form_text)
        self.crossings.append(Crossing(lexeme=lexeme, slot=slot, form=form_text))
        return surface
