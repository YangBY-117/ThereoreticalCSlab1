from __future__ import annotations

from collections import deque

from epsilon import canonical_subset, epsilon_closure, move
from model import DFA, NFA


def construct_dfa(nfa: NFA) -> DFA:
    """
    Subset construction (NFA -> DFA) with ε-transitions.

    BFS invariants for collaboration consistency:
    - bfs_queue stores discovered-but-not-expanded canonical NFA subsets.
    - visited_subsets stores discovered canonical subsets (NOT DFA names).
    - subset_to_dfa_id maps canonical subsets to final q0, q1, ... IDs.
    - A subset is assigned ID immediately at first discovery.
    - For each current_subset and each non-eps symbol:
      next_subset = epsilon_closure(move(current_subset, symbol)).
    - Empty next_subset is skipped (no explicit dead state).
    """
    dfa = DFA()
    dfa.alphabet = {symbol for symbol in nfa.alphabet if symbol != nfa.eps_symbol}

    initial_subset = canonical_subset(
        epsilon_closure({nfa.start_state}, nfa.transitions, nfa.eps_symbol)
    )

    bfs_queue = deque([initial_subset])
    visited_subsets = {initial_subset}

    dfa.subset_to_dfa_id[initial_subset] = "q0"
    dfa.dfa_id_to_subset["q0"] = initial_subset
    dfa.start_state = "q0"
    dfa.dfa_states.add("q0")

    if set(initial_subset) & nfa.accept_states:
        dfa.accept_states.add("q0")

    while bfs_queue:
        current_subset = bfs_queue.popleft()
        current_dfa_state = dfa.subset_to_dfa_id[current_subset]
        dfa.dfa_transitions.setdefault(current_dfa_state, {})

        for symbol in sorted(dfa.alphabet):
            moved = move(set(current_subset), symbol, nfa.transitions)
            next_subset = canonical_subset(
                epsilon_closure(moved, nfa.transitions, nfa.eps_symbol)
            )

            if not next_subset:
                # Skip dead state by lab requirement.
                continue

            if next_subset not in visited_subsets:
                visited_subsets.add(next_subset)
                next_dfa_state = f"q{len(dfa.subset_to_dfa_id)}"
                dfa.subset_to_dfa_id[next_subset] = next_dfa_state
                dfa.dfa_id_to_subset[next_dfa_state] = next_subset
                dfa.dfa_states.add(next_dfa_state)
                bfs_queue.append(next_subset)

                if set(next_subset) & nfa.accept_states:
                    dfa.accept_states.add(next_dfa_state)

            dfa.dfa_transitions[current_dfa_state][symbol] = dfa.subset_to_dfa_id[next_subset]

    return dfa
