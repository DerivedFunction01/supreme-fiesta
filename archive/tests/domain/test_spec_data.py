"""Spec data proofs: loaders, era resolution, render agreement,
and the llm prompt assembly consuming the rules register."""

from __future__ import annotations

import unittest

from derivative_user.domain.spec.data import (
    era_for_year,
    load_eras,
    load_flags,
    load_rules,
    load_states,
)
from derivative_user.domain.spec.render import agreement_errors, render_spec
from derivative_user.engine.llm.prompts import assemble


class SpecDataTest(unittest.TestCase):
    def test_states_and_flags_load(self) -> None:
        states = load_states()
        self.assertTrue(states)
        terminal = [s for s in states if s.terminal]
        self.assertEqual([s.id for s in terminal], ["done"])
        flags = {f.id for f in load_flags()}
        self.assertIn("dedesignated", flags)

    def test_era_resolution(self) -> None:
        params = {"boundary_year": 2001}
        self.assertEqual(era_for_year(1999, params).id, "early")
        self.assertEqual(era_for_year(2001, params).id, "late")
        self.assertEqual(len(load_eras()), 2)

    def test_render_agreement(self) -> None:
        self.assertEqual(agreement_errors(), [])
        self.assertIn("## States", render_spec())

    def test_prompt_assembly_consumes_rules_register(self) -> None:
        rules = load_rules()
        self.assertIn("Rules version:", rules)
        prompt = assemble(rules, ("A span of text.",), anchor="December 31")
        self.assertTrue(prompt.assembly_version.startswith("rules-"))
        again = assemble(rules, ("A span of text.",), anchor="December 31")
        self.assertEqual(prompt.assembly_version, again.assembly_version)


if __name__ == "__main__":
    unittest.main()
