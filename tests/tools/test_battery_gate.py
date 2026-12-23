"""Battery gate leg proofs on fictional fixture records: each ported
validation-path scanner is proven on a record that trips it and on the
clean record it must allow; D never convicts on its own.
"""

from __future__ import annotations

import unittest

from tools.battery_gate import check, parse_expression

PATS = {
    "tok.interest": r"(?i)\binterest\b",
    "tok.rate": r"(?i)\brates?\b",
    "tok.swap": r"(?i)\bswaps?\b",
    "tok.cap": r"(?i)\bcaps?\b",
    "amt.notional": r"(?i)\bnotional\b",
}

CLEAN_EXPR = (
    "(tok.interest NEAR(1) tok.rate AND tok.rate NEAR(1) tok.swap) "
    "AND (tok.swap NEAR(6) amt.notional) AND (tok.cap NEAR(2) tok.rate)"
)


def record(**overrides):
    r = {
        "form_id": "T-F1",
        "kind": "proximal-pair",
        "expression": CLEAN_EXPR,
        "leaf_patterns": dict(PATS),
        "specimens": [{"record_id": "fixture:T1"}],
    }
    r.update(overrides)
    return r


def scanners(findings, fid="T-F1"):
    return {
        f.split(": ", 1)[1].split(" ", 1)[0]
        for f in findings
        if f.startswith(fid + ":")
    }


class BatteryGatePortTest(unittest.TestCase):
    def run_check(self, records, registries=None):
        return check(records, set() if registries is None else registries)

    def test_clean_record_passes(self) -> None:
        findings, flags = self.run_check([record()])
        self.assertEqual(findings, [])
        self.assertEqual(flags, [])

    def test_a_banned_near_operand(self) -> None:
        r = record(
            expression=CLEAN_EXPR + " AND (fv.value NEAR(4) tok.swap)",
            leaf_patterns={**PATS, "fv.value": r"(?i)\bvalue\b"},
        )
        findings, _ = self.run_check([r])
        self.assertIn("A", scanners(findings))
        # The banned leaf is also the only bridge to the claim's state/zero
        # element, so B's intersect form fires with it, as on the battery's A records.
        self.assertIn("B", scanners(findings))

    def test_b_disjoint_claim_elements(self) -> None:
        r = record(
            expression="(inst.ir NEAR(2) tok.rate) AND (verb.use NEAR(2) tok.hedge)",
            leaf_patterns={
                "inst.ir": r"(?i)\binterest\s+rate\s+swaps?\b",
                "tok.rate": PATS["tok.rate"],
                "verb.use": r"(?i)\buses?\b",
                "tok.hedge": r"(?i)\bhedges?\b",
            },
        )
        findings, _ = self.run_check([r])
        self.assertIn("B", scanners(findings))
        self.assertTrue(any("disjoint" in f for f in findings))

    def test_b_review_cleared_form(self) -> None:
        r = record(
            form_id="D2-F11",
            flags="review-cleared-b",
            expression="(inst.ir NEAR(2) tok.rate) AND (verb.use NEAR(2) tok.hedge)",
            leaf_patterns={
                "inst.ir": r"(?i)\binterest\s+rate\s+swaps?\b",
                "tok.rate": PATS["tok.rate"],
                "verb.use": r"(?i)\buses?\b",
                "tok.hedge": r"(?i)\bhedges?\b",
            },
        )
        findings, _ = self.run_check([r])
        self.assertNotIn("B", scanners(findings, "D2-F11"))

    def test_c_presence_carried_state(self) -> None:
        r = record(
            expression=CLEAN_EXPR + " AND verb.designate",
            leaf_patterns={**PATS, "verb.designate": r"(?i)\bdesignates?\b"},
        )
        findings, _ = self.run_check([r])
        self.assertIn("C", scanners(findings))

    def test_c_context_office_and_review_clears(self) -> None:
        expr = CLEAN_EXPR + " AND verb.designate"
        pats = {**PATS, "verb.designate": r"(?i)\bdesignates?\b"}
        for fid, flag in (
            ("D3-F20", "context-office"),
            ("D1-F17", "review-cleared-c"),
            ("D4-F14", "review-cleared-c"),
        ):
            findings, _ = self.run_check(
                [
                    record(
                        form_id=fid,
                        flags=flag,
                        expression=expr,
                        leaf_patterns=pats,
                    )
                ]
            )
            self.assertNotIn("C", scanners(findings, fid), fid)

    def test_d_single_instrument_scope_is_flag_only(self) -> None:
        r = record(
            expression=(
                "(tok.interest NEAR(1) tok.rate AND tok.rate NEAR(1) tok.swap) "
                "AND (tok.swap NEAR(6) amt.notional)"
            )
        )
        findings, flags = self.run_check([r])
        self.assertEqual(findings, [])
        self.assertIn("D", scanners(flags))

    def test_e_bag_of_words_and_r_no_positional_root(self) -> None:
        r = record(
            kind="proximal-pair",
            expression="tok.swap AND tok.rate AND amt.notional",
            leaf_patterns={
                "tok.swap": PATS["tok.swap"],
                "tok.rate": PATS["tok.rate"],
                "amt.notional": PATS["amt.notional"],
            },
        )
        findings, _ = self.run_check([r])
        self.assertIn("E", scanners(findings))
        self.assertIn("R", scanners(findings))

    def test_l_leaf_validity(self) -> None:
        undefined = record(expression=CLEAN_EXPR + " AND tok.mystery")
        findings, _ = self.run_check([undefined])
        self.assertIn("L", scanners(findings))
        self.assertTrue(any("undefined" in f for f in findings))
        broken = record(leaf_patterns={**PATS, "tok.cap": "["})
        findings, _ = self.run_check([broken])
        self.assertIn("L", scanners(findings))
        self.assertTrue(any("does not compile" in f for f in findings))

    def test_s_strict_core(self) -> None:
        r = record(
            kind="governed-product",
            expression="(tok.cap NEAR(2) tok.rate AND tok.rate NEAR(1) amt.notional)",
            leaf_patterns={
                "tok.cap": PATS["tok.cap"],
                "tok.rate": PATS["tok.rate"],
                "amt.notional": PATS["amt.notional"],
            },
        )
        findings, _ = self.run_check([r])
        self.assertIn("S", scanners(findings))
        swap = record(
            kind="governed-product",
            expression="(tok.swap NEAR(2) tok.rate AND tok.rate NEAR(1) amt.notional)",
            leaf_patterns={
                "tok.swap": PATS["tok.swap"],
                "tok.rate": PATS["tok.rate"],
                "amt.notional": PATS["amt.notional"],
            },
        )
        findings, _ = self.run_check([swap])
        self.assertNotIn("S", scanners(findings))

    def test_g_undefined_registry(self) -> None:
        r = record(source="specimen stands in WIDGET_SET")
        findings, _ = self.run_check([r])
        self.assertIn("G", scanners(findings))
        findings, _ = self.run_check([r], registries={"WIDGET_SET"})
        self.assertNotIn("G", scanners(findings))

    def test_parse_handles_slotref_form(self) -> None:
        edges, bare, leaves = parse_expression("SlotRef(tok.swap) NEAR(2) tok.rate")
        self.assertEqual(edges, [("tok.swap", "tok.rate", 2)])
        self.assertEqual(leaves, {"tok.swap", "tok.rate"})
        self.assertEqual(bare, [])


if __name__ == "__main__":
    unittest.main()
