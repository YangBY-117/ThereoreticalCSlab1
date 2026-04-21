from __future__ import annotations

import unittest

from epsilon import epsilon_closure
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


if __name__ == "__main__":
    unittest.main()
