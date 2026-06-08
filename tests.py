from __future__ import annotations

import unittest

from grammar_transform import has_epsilon_production, has_unit_production, simplify_cfg
from parser import parse_cfg_input, parse_pda_input
from pda_to_cfg import convert_pda_to_cfg


CFG_SAMPLE = """
CFG
variables: S A B C D
terminals: a b c d
start: S
productions:
S -> a | bA | B | ccD
A -> abB | eps
B -> aA
C -> ddC
D -> ddd
"""


PDA_SAMPLE = """
PDA
states: q0 q1
input_symbols: a b
stack_symbols: B z0
start_state: q0
start_stack: z0
accept_states:
transitions:
q0 b z0 -> q0 Bz0
q0 b B -> q0 BB
q0 a B -> q1 eps
q1 a B -> q1 eps
q1 eps B -> q1 eps
q1 eps z0 -> q1 eps
"""


class TestCfgParserAndTransform(unittest.TestCase):
    def test_assignment_cfg_sample_is_simplified(self) -> None:
        cfg = parse_cfg_input(CFG_SAMPLE)
        simplified = simplify_cfg(cfg)

        self.assertEqual(simplified.start_symbol, "S")
        self.assertEqual(simplified.variables, {"S", "A", "B", "D"})
        self.assertEqual(simplified.terminals, {"a", "b", "c", "d"})
        self.assertFalse(has_epsilon_production(simplified, ignore_start=False))
        self.assertFalse(has_unit_production(simplified))
        self.assertNotIn("C", simplified.productions)

        self.assertEqual(
            simplified.productions["S"],
            {
                ("a",),
                ("a", "A"),
                ("b",),
                ("b", "A"),
                ("c", "c", "D"),
            },
        )
        self.assertEqual(simplified.productions["A"], {("a", "b", "B")})
        self.assertEqual(simplified.productions["B"], {("a",), ("a", "A")})
        self.assertEqual(simplified.productions["D"], {("d", "d", "d")})

    def test_nullable_start_language_keeps_start_epsilon(self) -> None:
        cfg = parse_cfg_input(
            """
            CFG
            variables: S A
            terminals: a
            start: S
            productions:
            S -> A
            A -> eps | a
            """
        )
        simplified = simplify_cfg(cfg)

        self.assertIn((), simplified.productions[simplified.start_symbol])
        self.assertFalse(has_epsilon_production(simplified, ignore_start=True))
        self.assertFalse(has_unit_production(simplified))

    def test_transitive_unit_productions_are_removed(self) -> None:
        cfg = parse_cfg_input(
            """
            CFG
            variables: S A B
            terminals: x
            start: S
            productions:
            S -> A
            A -> B
            B -> x
            """
        )
        simplified = simplify_cfg(cfg)

        self.assertFalse(has_unit_production(simplified))
        self.assertEqual(simplified.productions["S"], {("x",)})


class TestPdaToCfg(unittest.TestCase):
    def test_assignment_pda_text_parser(self) -> None:
        pda = parse_pda_input(PDA_SAMPLE)

        self.assertEqual(pda.states, {"q0", "q1"})
        self.assertEqual(pda.input_symbols, {"a", "b"})
        self.assertEqual(pda.stack_symbols, {"B", "z0"})
        self.assertEqual(pda.start_state, "q0")
        self.assertEqual(pda.start_stack_symbol, "z0")
        self.assertEqual(pda.transitions[0].push_symbols, ("B", "z0"))
        self.assertEqual(pda.transitions[-1].input_symbol, "eps")
        self.assertEqual(pda.transitions[-1].push_symbols, ())

    def test_assignment_pda_generates_expected_core_productions(self) -> None:
        pda = parse_pda_input(PDA_SAMPLE)
        cfg = convert_pda_to_cfg(pda)

        self.assertIn(("[q0,z0,q0]",), cfg.productions["S"])
        self.assertIn(("[q0,z0,q1]",), cfg.productions["S"])
        self.assertIn(("a",), cfg.productions["[q0,B,q1]"])
        self.assertIn((), cfg.productions["[q1,B,q1]"])
        self.assertIn((), cfg.productions["[q1,z0,q1]"])

    def test_pda_generated_cfg_can_be_simplified(self) -> None:
        pda = parse_pda_input(PDA_SAMPLE)
        cfg = convert_pda_to_cfg(pda)
        simplified = simplify_cfg(cfg)

        self.assertIn("S", simplified.variables)
        self.assertFalse(has_epsilon_production(simplified, ignore_start=False))
        self.assertFalse(has_unit_production(simplified))
        for lhs, alternatives in simplified.productions.items():
            self.assertIn(lhs, simplified.variables)
            for rhs in alternatives:
                self.assertTrue(set(rhs) <= simplified.variables | simplified.terminals)


if __name__ == "__main__":
    unittest.main()
