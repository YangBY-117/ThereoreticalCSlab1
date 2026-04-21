from __future__ import annotations

import re

from model import DFA


def _state_sort_key(state: str) -> tuple[int, str]:
    match = re.fullmatch(r"q(\d+)", state)
    if match:
        return (int(match.group(1)), state)
    return (10**9, state)


def format_output(dfa: DFA) -> str:
    """
    Format DFA in assignment-required deterministic text format.
    """
    lines = []
    ordered_accept_states = sorted(dfa.accept_states, key=_state_sort_key)
    lines.append(str(len(dfa.dfa_states)))
    lines.append(str(dfa.start_state))
    lines.append(f"{len(ordered_accept_states)} {' '.join(ordered_accept_states)}".rstrip())

    for from_state in sorted(dfa.dfa_transitions, key=_state_sort_key):
        for symbol in sorted(dfa.dfa_transitions[from_state]):
            to_state = dfa.dfa_transitions[from_state][symbol]
            lines.append(f"{from_state} {symbol} {to_state}")

    return "\n".join(lines)
