from __future__ import annotations

from typing import Any, Dict

from model import NFA


def parse_input(raw_data: Dict[str, Any]) -> NFA:
    """
    Parse input dictionary and build a normalized NFA model.

    Minimal skeleton for this lab:
    - Expects keys: nfa_states, alphabet, start_state, accept_states, transitions
    - Keeps eps_symbol fixed as "eps" by default unless provided.

    TODO: Extend parser to support file/CLI input format required by your class.
    """
    eps_symbol = raw_data.get("eps_symbol", "eps")

    return NFA(
        nfa_states=set(raw_data["nfa_states"]),
        alphabet=set(raw_data["alphabet"]),
        start_state=raw_data["start_state"],
        accept_states=set(raw_data["accept_states"]),
        transitions=raw_data["transitions"],
        eps_symbol=eps_symbol,
    )
