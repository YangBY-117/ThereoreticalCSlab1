from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Set


State = str
Symbol = str
StateSet = Set[State]
CanonicalSubset = FrozenSet[State]
TransitionTable = Dict[State, Dict[Symbol, Set[State]]]


@dataclass
class NFA:
    """Core NFA model used across parser/epsilon/subset_construction modules."""

    nfa_states: Set[State]
    alphabet: Set[Symbol]
    start_state: State
    accept_states: Set[State]
    transitions: TransitionTable
    eps_symbol: Symbol = "eps"


@dataclass
class DFA:
    """Canonical DFA result generated from subset construction."""

    dfa_states: Set[State] = field(default_factory=set)
    alphabet: Set[Symbol] = field(default_factory=set)
    start_state: State | None = None
    accept_states: Set[State] = field(default_factory=set)
    dfa_transitions: Dict[State, Dict[Symbol, State]] = field(default_factory=dict)

    # Mapping tables kept explicit for teamwork/debug/report writing.
    subset_to_dfa_id: Dict[CanonicalSubset, State] = field(default_factory=dict)
    dfa_id_to_subset: Dict[State, CanonicalSubset] = field(default_factory=dict)
