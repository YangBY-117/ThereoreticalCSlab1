from __future__ import annotations

from output import format_output
from parser import parse_input
from subset_construction import construct_dfa


def run_demo() -> None:
    """
    Minimal demo entrypoint.

    TODO: Replace with CLI/file parser according to course input format.
    """
    sample_input = {
        "nfa_states": ["A", "B", "C"],
        "alphabet": ["0", "1", "eps"],
        "start_state": "A",
        "accept_states": ["C"],
        "transitions": {
            "A": {"eps": {"B"}},
            "B": {"1": {"C"}},
            "C": {},
        },
    }

    nfa = parse_input(sample_input)
    dfa = construct_dfa(nfa)
    print(format_output(dfa))


if __name__ == "__main__":
    run_demo()
