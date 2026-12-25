"""Fictional-fixture tests for the face compiler's validity modes
(production/face_compiler.py, CHECKLIST 11.R11): one fictional
invalid rule per consumed class, exercised under both modes."""

from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest import mock

from production import unpinned_fy_registry as registry
from production.efts_pure_scorer import (
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)
from production.face_compiler import (
    CompiledFace,
    InvalidFaceError,
    ValidityMode,
    compile_face,
    load_standing_face,
)
from production.unpinned_fy_registry import UnpinnedFyEntry

_FY = EToken("{fy}")
_CORE = EPhrase("interest rate swap")
_NEG = (EFTSQuery(legs=(EPhrase("no derivatives"),)),)


def _rule(rule_id, pos_legs, **kw):
    return EFTSRule(
        rule_id=rule_id,
        risk_class="fx",
        pos=EFTSQuery(legs=pos_legs),
        neg=kw.pop("neg", _NEG),
        **kw,
    )


VALID = _rule("fx_fictional_valid_001", (_CORE, _FY), min_hits=1)

INVALID_BY_CLASS = {
    "UNPINNED_FY": _rule("fx_fictional_unpinned_001", (_CORE,), min_hits=1),
    "CORELESS_RULE": _rule(
        "fx_fictional_coreless_001",
        (EPhrase("quarterly earnings report"), _FY),
        min_hits=1,
    ),
    "UNORDERED_BOW": _rule(
        "fx_fictional_bow_001",
        (EToken("swap"), _FY, EToken("maturity")),
        min_hits=1,
    ),
    "MH1_NQ0": _rule("fx_fictional_mh1_001", (_CORE, _FY), neg=(), min_hits=1),
    "EP_BEFORE_EN": _rule(
        "fx_fictional_ep_en_001",
        (_CORE, ENear("swap", "maturity", 5), _FY),
        min_hits=2,
    ),
    "FIRM_BRAND": _rule(
        "fx_fictional_brand_001",
        (_CORE, _FY, EToken("coinbase")),
        min_hits=1,
    ),
    "POS_GT3": _rule(
        "fx_fictional_posgt3_001",
        (EPhrase("interest rate swap agreements"), _FY),
        min_hits=1,
    ),
    "LONG_PHRASE": _rule(
        "fx_fictional_longphrase_001",
        (_CORE, _FY),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments outstanding today"),)),
        ),
        min_hits=1,
    ),
    "OR_SERIES_GT3": EFTSRule(
        rule_id="fx_fictional_orseries_001",
        risk_class="fx",
        pos=EFTSQuery(legs=(_CORE, _FY), or_series=("interest rate swap agreements",)),
        neg=_NEG,
        min_hits=1,
    ),
    "ENEAR_WIDTH_GT8": _rule(
        "fx_fictional_width_001",
        (_CORE, ENear("{fy}", "swap", 9)),
        min_hits=1,
    ),
    "sentence-level/sentence-scope": SimpleNamespace(
        rule_id="fx_fictional_sentscope_001",
        risk_class="fx",
        pos=EFTSQuery(legs=(_CORE, _FY)),
        neg=_NEG,
        local_neg=(),
        min_hits=1,
        scope="sent_fy2",
    ),
    "sentence-level/sentence-guard": SimpleNamespace(
        rule_id="fx_fictional_sentguard_001",
        risk_class="fx",
        pos=EFTSQuery(legs=(_CORE, _FY)),
        neg=_NEG,
        local_neg=(),
        min_hits=1,
        sent_neg=(EFTSQuery(legs=(EPhrase("no derivatives"),)),),
    ),
}


def _mixed_face():
    rules = [VALID, *INVALID_BY_CLASS.values()]
    return {"fx": tuple(rules)}


class TestValidityModes(unittest.TestCase):
    def test_each_invalid_fixture_carries_exactly_its_class(self):
        for cls, rule in INVALID_BY_CLASS.items():
            with self.subTest(invalidity_class=cls):
                with self.assertRaises(InvalidFaceError) as ctx:
                    compile_face({"fx": (rule,)})
                got = {v.invalidity_class for v in ctx.exception.violations}
                self.assertEqual(got, {cls})

    def test_fail_names_every_invalid_rule(self):
        with self.assertRaises(InvalidFaceError) as ctx:
            compile_face(_mixed_face(), ValidityMode.FAIL)
        violations = ctx.exception.violations
        named = {v.rule_id for v in violations}
        self.assertEqual(named, {r.rule_id for r in INVALID_BY_CLASS.values()})
        classes = {v.invalidity_class for v in violations}
        self.assertEqual(classes, set(INVALID_BY_CLASS))
        self.assertTrue(all(v.reason for v in violations))
        self.assertNotIn(VALID.rule_id, named)

    def test_no_mode_behaves_as_fail(self):
        with self.assertRaises(InvalidFaceError):
            compile_face(_mixed_face())

    def test_warn_override_excludes_and_records(self):
        face = compile_face(_mixed_face(), ValidityMode.WARN_OVERRIDE)
        self.assertIsInstance(face, CompiledFace)
        self.assertEqual(face.rule_ids(), {"fx": [VALID.rule_id]})
        excluded = {v.rule_id for v in face.exclusions}
        self.assertEqual(excluded, {r.rule_id for r in INVALID_BY_CLASS.values()})
        self.assertEqual(
            {v.invalidity_class for v in face.exclusions}, set(INVALID_BY_CLASS)
        )
        artifact = face.artifact()
        self.assertEqual(artifact["mode"], "warn-override")
        self.assertEqual(len(artifact["exclusions"]), len(face.exclusions))
        for entry in artifact["exclusions"]:
            self.assertEqual(
                set(entry),
                {"rule_id", "risk_class", "invalidity_class", "reason"},
            )

    def test_valid_face_identical_under_both_modes(self):
        valid_face = {"fx": (VALID,)}
        under_fail = compile_face(valid_face, ValidityMode.FAIL)
        under_override = compile_face(valid_face, ValidityMode.WARN_OVERRIDE)
        self.assertEqual(under_fail.face_dump(), under_override.face_dump())
        self.assertEqual(under_override.exclusions, ())
        self.assertEqual(under_override.artifact()["exclusions"], [])

    def test_standing_face_modes(self):
        # The standing face carries exactly one coordinator-owned
        # invalidity at this tip: fx_v615 (UNPINNED_FY).
        with self.assertRaises(InvalidFaceError) as ctx:
            load_standing_face(ValidityMode.FAIL)
        got = {(v.rule_id, v.invalidity_class) for v in ctx.exception.violations}
        self.assertEqual(got, {("fx_v615_rmbs_aud_curr_swap", "UNPINNED_FY")})
        face = load_standing_face(ValidityMode.WARN_OVERRIDE)
        total = sum(len(ids) for ids in face.rule_ids().values())
        self.assertEqual(total, 23)
        self.assertEqual(len(face.exclusions), 1)


class TestRegistryAdmissions(unittest.TestCase):
    """The UNPINNED_FY pricing registry (11.R11): priced entries
    admit, missing or unpriced entries convict, nothing is exempted."""

    REGISTERED = _rule("fx_fictional_registered_001", (_CORE,), min_hits=1)
    PRICED_ENTRY = UnpinnedFyEntry(
        rule_id="fx_fictional_registered_001",
        frame="fictional frame: 40-doc drawn sample, pinned-form comparison",
        leakage="0 extra claims over 40 docs (bound: 0)",
        pricing_artifact="gw-stage/fictional-pricing-registered-001.json",
    )
    UNPRICED = _rule("fx_fictional_unpriced_001", (_CORE,), min_hits=1)
    UNPRICED_ENTRY = UnpinnedFyEntry(
        rule_id="fx_fictional_unpriced_001",
        frame="",
        leakage="",
        pricing_artifact="",
    )
    REGISTERED_DEFECTIVE = _rule(
        "fx_fictional_regdef_001",
        (EPhrase("quarterly earnings report"),),
        min_hits=1,
    )
    REGDEF_ENTRY = UnpinnedFyEntry(
        rule_id="fx_fictional_regdef_001",
        frame="fictional frame: 40-doc drawn sample, pinned-form comparison",
        leakage="1 extra claim over 40 docs (bound: 1)",
        pricing_artifact="gw-stage/fictional-pricing-regdef-001.json",
    )

    def test_registered_unpinned_compiles_and_records_admission(self):
        with mock.patch.object(registry, "ENTRIES", (self.PRICED_ENTRY,)):
            face = compile_face({"fx": (self.REGISTERED,)}, ValidityMode.FAIL)
        self.assertEqual(face.rule_ids(), {"fx": [self.REGISTERED.rule_id]})
        self.assertEqual(face.exclusions, ())
        admissions = face.artifact()["registry_admissions"]
        self.assertEqual(len(admissions), 1)
        self.assertEqual(
            admissions[0],
            {
                "rule_id": self.REGISTERED.rule_id,
                "risk_class": "fx",
                "frame": self.PRICED_ENTRY.frame,
                "leakage": self.PRICED_ENTRY.leakage,
                "pricing_artifact": self.PRICED_ENTRY.pricing_artifact,
            },
        )

    def test_unregistered_unpinned_named_under_fail(self):
        with mock.patch.object(registry, "ENTRIES", ()):
            with self.assertRaises(InvalidFaceError) as ctx:
                compile_face({"fx": (self.REGISTERED,)}, ValidityMode.FAIL)
            got = {v.invalidity_class for v in ctx.exception.violations}
            self.assertEqual(got, {"UNPINNED_FY"})
            face = compile_face({"fx": (self.REGISTERED,)}, ValidityMode.WARN_OVERRIDE)
        self.assertEqual(face.rule_ids(), {"fx": []})
        self.assertEqual(face.artifact()["registry_admissions"], [])

    def test_entry_without_pricing_named_under_fail(self):
        with mock.patch.object(registry, "ENTRIES", (self.UNPRICED_ENTRY,)):
            with self.assertRaises(InvalidFaceError) as ctx:
                compile_face({"fx": (self.UNPRICED,)}, ValidityMode.FAIL)
        violations = ctx.exception.violations
        self.assertEqual({v.invalidity_class for v in violations}, {"UNPINNED_FY"})
        self.assertIn("no valid pricing", violations[0].reason)

    def test_registered_rule_still_convicts_other_classes(self):
        with mock.patch.object(registry, "ENTRIES", (self.REGDEF_ENTRY,)):
            with self.assertRaises(InvalidFaceError) as ctx:
                compile_face({"fx": (self.REGISTERED_DEFECTIVE,)}, ValidityMode.FAIL)
        got = {v.invalidity_class for v in ctx.exception.violations}
        self.assertEqual(got, {"CORELESS_RULE"})


if __name__ == "__main__":
    unittest.main()
