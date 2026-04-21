from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Set


State = str
Symbol = str
StateSet = Set[State]
CanonicalSubset = FrozenSet[State]
# 作用: NFA 统一转移表结构。
# 输入格式: from_state(str) -> symbol(str) -> to_states(set[str])。
# 输出格式: Dict[State, Dict[Symbol, Set[State]]]。
TransitionTable = Dict[State, Dict[Symbol, Set[State]]]


@dataclass
class NFA:
    """
    作用: 表示输入解析后的 NFA 统一数据模型。

    输入格式(各字段):
    - nfa_states: Set[str]
    - alphabet: Set[str]
    - start_state: str
    - accept_states: Set[str]
    - transitions: Dict[str, Dict[str, Set[str]]]
    - eps_symbol: str

    输出格式:
    - NFA 实例(供 epsilon_closure/move/子集构造主流程直接消费)。
    """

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
