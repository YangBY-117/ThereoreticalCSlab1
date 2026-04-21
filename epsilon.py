from __future__ import annotations

from collections import deque
from typing import Iterable, Set

from model import CanonicalSubset, State, StateSet, TransitionTable


def canonical_subset(state_set: Iterable[State]) -> CanonicalSubset:
    """Return stable canonical subset form for visited/map keys."""
    return frozenset(state_set)


def epsilon_closure(
    state_set: StateSet,
    transitions: TransitionTable,
    eps_symbol: str = "eps",
) -> StateSet:
    """
    Compute ε-closure(state_set).

    Correctness notes / invariants:
    1) Result includes input `state_set` itself.
    2) Uses visited set to avoid infinite loops under ε-cycles.
    3) Traversal strategy is BFS with queue, consistent with project style.
    """
    closure: Set[State] = set(state_set)
    bfs_queue = deque(state_set)

    while bfs_queue:
        current_state = bfs_queue.popleft()
        next_states = transitions.get(current_state, {}).get(eps_symbol, set())

        for next_state in next_states:
            if next_state not in closure:
                closure.add(next_state)
                bfs_queue.append(next_state)

    return closure


def move(
    state_set: StateSet,
    symbol: str,
    transitions: TransitionTable,
) -> StateSet:
    """
    One-step move without ε-expansion.

    Returns union of transitions[s][symbol] for s in state_set.
    """
    result: Set[State] = set()
    for from_state in state_set:
        result |= transitions.get(from_state, {}).get(symbol, set())
    return result
