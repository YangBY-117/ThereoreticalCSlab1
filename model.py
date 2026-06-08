from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Set, Tuple


Symbol = str
Variable = str
Rhs = Tuple[Symbol, ...]
ProductionMap = Dict[Variable, Set[Rhs]]


@dataclass
class CFG:
    variables: Set[Variable]
    terminals: Set[Symbol]
    start_symbol: Variable
    productions: ProductionMap = field(default_factory=dict)
    epsilon_symbol: str = "eps"

    def normalized(self) -> "CFG":
        productions = {variable: set(self.productions.get(variable, set())) for variable in self.variables}
        return CFG(
            variables=set(self.variables),
            terminals=set(self.terminals),
            start_symbol=self.start_symbol,
            productions=productions,
            epsilon_symbol=self.epsilon_symbol,
        )


@dataclass(frozen=True)
class PDATransition:
    from_state: str
    input_symbol: str
    stack_top: str
    to_state: str
    push_symbols: Tuple[str, ...]


@dataclass
class PDA:
    states: Set[str]
    input_symbols: Set[str]
    stack_symbols: Set[str]
    start_state: str
    start_stack_symbol: str
    transitions: list[PDATransition]
    accept_states: Set[str] = field(default_factory=set)
    epsilon_symbol: str = "eps"
