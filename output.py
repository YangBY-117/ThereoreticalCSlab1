from __future__ import annotations

from model import DFA


def format_output(dfa: DFA) -> str:
    """
    Format DFA in a report-friendly deterministic text format.

    TODO: adapt exact output schema to your course handout if needed.
    """
    lines = []
    lines.append(f"dfa_states: {sorted(dfa.dfa_states)}")
    lines.append(f"alphabet: {sorted(dfa.alphabet)}")
    lines.append(f"start_state: {dfa.start_state}")
    lines.append(f"accept_states: {sorted(dfa.accept_states)}")
    lines.append("transitions:")

    for from_state in sorted(dfa.dfa_transitions):
        for symbol in sorted(dfa.dfa_transitions[from_state]):
            to_state = dfa.dfa_transitions[from_state][symbol]
            lines.append(f"  {from_state} --{symbol}--> {to_state}")

    return "\n".join(lines)
