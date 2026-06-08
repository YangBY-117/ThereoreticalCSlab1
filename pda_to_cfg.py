from __future__ import annotations

from itertools import product

from model import CFG, PDA, PDATransition


def pda_variable(from_state: str, stack_symbol: str, to_state: str) -> str:
    return f"[{from_state},{stack_symbol},{to_state}]"


def transition_to_productions(
    transition: PDATransition,
    states: list[str],
    epsilon_symbol: str,
) -> dict[str, set[tuple[str, ...]]]:
    input_prefix: tuple[str, ...] = ()
    if transition.input_symbol != epsilon_symbol:
        input_prefix = (transition.input_symbol,)

    productions: dict[str, set[tuple[str, ...]]] = {}
    push_symbols = transition.push_symbols

    if not push_symbols:
        lhs = pda_variable(transition.from_state, transition.stack_top, transition.to_state)
        productions.setdefault(lhs, set()).add(input_prefix)
        return productions

    for endpoints in product(states, repeat=len(push_symbols)):
        lhs = pda_variable(transition.from_state, transition.stack_top, endpoints[-1])
        rhs_variables: list[str] = []
        previous_state = transition.to_state
        for stack_symbol, endpoint in zip(push_symbols, endpoints):
            rhs_variables.append(pda_variable(previous_state, stack_symbol, endpoint))
            previous_state = endpoint
        productions.setdefault(lhs, set()).add(input_prefix + tuple(rhs_variables))

    return productions


def convert_pda_to_cfg(pda: PDA) -> CFG:
    states = sorted(pda.states)
    variables = {"S"}
    productions: dict[str, set[tuple[str, ...]]] = {"S": set()}

    for from_state in states:
        for stack_symbol in sorted(pda.stack_symbols):
            for to_state in states:
                variable = pda_variable(from_state, stack_symbol, to_state)
                variables.add(variable)
                productions.setdefault(variable, set())

    for final_state in states:
        productions["S"].add((pda_variable(pda.start_state, pda.start_stack_symbol, final_state),))

    for transition in pda.transitions:
        transition_productions = transition_to_productions(
            transition=transition,
            states=states,
            epsilon_symbol=pda.epsilon_symbol,
        )
        for lhs, alternatives in transition_productions.items():
            variables.add(lhs)
            productions.setdefault(lhs, set()).update(alternatives)

    return CFG(
        variables=variables,
        terminals=set(pda.input_symbols),
        start_symbol="S",
        productions=productions,
        epsilon_symbol=pda.epsilon_symbol,
    )
