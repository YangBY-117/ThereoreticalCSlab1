from __future__ import annotations

import json
import unittest
from pathlib import Path

from epsilon import epsilon_closure
from model import DFA
from output import format_output
from parser import parse_input
from subset_construction import construct_dfa


class TestEpsilonClosure(unittest.TestCase):
    def test_epsilon_closure_without_cycle(self) -> None:
        transitions = {
            "A": {"eps": {"B"}},
            "B": {"eps": {"C"}},
            "C": {},
        }
        result = epsilon_closure({"A"}, transitions, "eps")
        self.assertEqual(result, {"A", "B", "C"})

    def test_epsilon_closure_with_cycle(self) -> None:
        transitions = {
            "A": {"eps": {"B"}},
            "B": {"eps": {"A", "C"}},
            "C": {},
        }
        result = epsilon_closure({"A"}, transitions, "eps")
        self.assertEqual(result, {"A", "B", "C"})


class TestSubsetConstructionSkeleton(unittest.TestCase):
    def test_nfa_without_epsilon_transition(self) -> None:
        nfa = parse_input(
            {
                "nfa_states": ["S", "T"],
                "alphabet": ["0"],
                "start_state": "S",
                "accept_states": ["T"],
                "transitions": {"S": {"0": {"T"}}, "T": {}},
            }
        )
        dfa = construct_dfa(nfa)
        self.assertEqual(dfa.start_state, "q0")
        self.assertIn("q1", dfa.dfa_states)

    def test_epsilon_no_cycle(self) -> None:
        nfa = parse_input(
            {
                "nfa_states": ["A", "B", "C"],
                "alphabet": ["x", "eps"],
                "start_state": "A",
                "accept_states": ["C"],
                "transitions": {
                    "A": {"eps": {"B"}},
                    "B": {"x": {"C"}},
                    "C": {},
                },
            }
        )
        dfa = construct_dfa(nfa)
        self.assertEqual(dfa.dfa_transitions["q0"]["x"], "q1")

    def test_dead_state_is_omitted_when_move_empty(self) -> None:
        nfa = parse_input(
            {
                "nfa_states": ["S"],
                "alphabet": ["0"],
                "start_state": "S",
                "accept_states": ["S"],
                "transitions": {"S": {}},
            }
        )
        dfa = construct_dfa(nfa)
        self.assertEqual(dfa.dfa_transitions.get("q0", {}), {})
        self.assertEqual(dfa.dfa_states, {"q0"})

    def test_accept_state_detection(self) -> None:
        nfa = parse_input(
            {
                "nfa_states": ["S", "A"],
                "alphabet": ["1"],
                "start_state": "S",
                "accept_states": ["A"],
                "transitions": {"S": {"1": {"A"}}, "A": {}},
            }
        )
        dfa = construct_dfa(nfa)
        self.assertIn("q1", dfa.accept_states)

    def test_bfs_numbering_stable(self) -> None:
        nfa = parse_input(
            {
                "nfa_states": ["S", "A", "B"],
                "alphabet": ["0", "1"],
                "start_state": "S",
                "accept_states": ["B"],
                "transitions": {
                    "S": {"0": {"A"}, "1": {"B"}},
                    "A": {},
                    "B": {},
                },
            }
        )
        dfa = construct_dfa(nfa)
        # Deterministic symbol iteration makes first discovered subsets stable.
        self.assertEqual(dfa.dfa_transitions["q0"]["0"], "q1")
        self.assertEqual(dfa.dfa_transitions["q0"]["1"], "q2")


class TestParser(unittest.TestCase):
    def setUp(self) -> None:
        self.valid_payload = {
            "nfa_states": ["S", "A"],
            "alphabet": ["0", "eps"],
            "start_state": "S",
            "accept_states": ["A"],
            "transitions": {"S": {"0": ["A"]}, "A": {}},
        }

    def test_parse_from_json_string(self) -> None:
        nfa = parse_input(json.dumps(self.valid_payload))
        self.assertEqual(nfa.start_state, "S")
        self.assertEqual(nfa.transitions["S"]["0"], {"A"})

    def test_parse_from_json_file(self) -> None:
        file_path = Path(__file__).resolve().parent / "samples" / "parser_payload.json"
        nfa = parse_input(file_path)
        self.assertEqual(nfa.accept_states, {"A"})

    def test_parse_missing_required_key_raises(self) -> None:
        payload = dict(self.valid_payload)
        del payload["start_state"]

        with self.assertRaises(ValueError):
            parse_input(payload)

    def test_parse_rejects_unknown_transition_state(self) -> None:
        payload = dict(self.valid_payload)
        payload["transitions"] = {"S": {"0": ["X"]}, "A": {}}

        with self.assertRaises(ValueError):
            parse_input(payload)


class TestOutput(unittest.TestCase):
    def test_output_matches_assignment_sample(self) -> None:
        raw_input = "\n".join(
            [
                "2 2 4",
                "a b",
                "q0",
                "1 q0",
                "q0 a q0",
                "q0 a q1",
                "q0 b q1",
                "q1 b q0",
            ]
        )
        nfa = parse_input(raw_input)
        dfa = construct_dfa(nfa)

        output_text = format_output(dfa)
        expected = "\n".join(
            [
                "3",
                "q0",
                "2 q0 q1",
                "q0 a q1",
                "q0 b q2",
                "q1 a q1",
                "q1 b q1",
                "q2 b q0",
            ]
        )

        self.assertEqual(output_text, expected)

    def test_output_accept_state_sort_is_numeric(self) -> None:
        dfa = DFA(
            dfa_states={"q0", "q1", "q2", "q10"},
            alphabet={"a"},
            start_state="q0",
            accept_states={"q10", "q2", "q1"},
            dfa_transitions={"q0": {"a": "q1"}},
        )

        output_text = format_output(dfa)
        accept_line = output_text.splitlines()[2]
        self.assertEqual(accept_line, "3 q1 q2 q10")

    def test_output_omits_dead_state_transitions(self) -> None:
        raw_input = "\n".join(
            [
                "2 2 1",
                "a b",
                "q0",
                "1 q1",
                "q0 a q1",
            ]
        )
        nfa = parse_input(raw_input)
        dfa = construct_dfa(nfa)

        output_text = format_output(dfa)
        self.assertEqual(
            output_text,
            "\n".join(
                [
                    "2",
                    "q0",
                    "1 q1",
                    "q0 a q1",
                ]
            ),
        )


class TestTextInputFormat(unittest.TestCase):
    def test_text_input_parses_n_m_t_and_transitions(self) -> None:
        raw_input = "\n".join(
            [
                "3 3 3",
                "a b eps",
                "q0",
                "1 q2",
                "q0 eps q1",
                "q1 a q2",
                "q2 b q2",
            ]
        )
        nfa = parse_input(raw_input)

        self.assertEqual(nfa.nfa_states, {"q0", "q1", "q2"})
        self.assertEqual(nfa.alphabet, {"a", "b", "eps"})
        self.assertEqual(nfa.start_state, "q0")
        self.assertEqual(nfa.accept_states, {"q2"})
        self.assertEqual(nfa.transitions["q0"]["eps"], {"q1"})
        self.assertEqual(nfa.transitions["q1"]["a"], {"q2"})
        self.assertEqual(nfa.transitions["q2"]["b"], {"q2"})

    def test_text_input_rejects_wrong_transition_count(self) -> None:
        raw_input = "\n".join(
            [
                "2 2 2",
                "a b",
                "q0",
                "1 q1",
                "q0 a q1",
            ]
        )

        with self.assertRaises(ValueError):
            parse_input(raw_input)


if __name__ == "__main__":
    unittest.main()
