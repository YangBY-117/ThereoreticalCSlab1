from __future__ import annotations

from collections import deque
from typing import Iterable, Set

from model import CanonicalSubset, State, StateSet, TransitionTable


def canonical_subset(state_set: Iterable[State]) -> CanonicalSubset:
    """Convert a state collection to a hashable canonical subset."""
    return frozenset(state_set)


def epsilon_closure(
    state_set: StateSet,
    transitions: TransitionTable,
    eps_symbol: str = "eps",
) -> StateSet:
    """Return all states reachable from state_set using only epsilon edges."""
    closure: Set[State] = set(state_set)
    queue = deque(closure)

    while queue:
        current_state = queue.popleft()
        next_states = transitions.get(current_state, {}).get(eps_symbol, set())

        for next_state in next_states:
            if next_state not in closure:
                closure.add(next_state)
                queue.append(next_state)

    return closure


def move(
    state_set: StateSet,
    symbol: str,
    transitions: TransitionTable,
) -> StateSet:
    """Return one-step NFA move on symbol without epsilon expansion."""
    result: Set[State] = set()
    for state in state_set:
        result.update(transitions.get(state, {}).get(symbol, set()))
    return result
