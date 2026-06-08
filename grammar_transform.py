from __future__ import annotations

from itertools import combinations

from model import CFG, ProductionMap, Rhs, Variable


def compute_nullable_variables(cfg: CFG) -> set[Variable]:
    nullable: set[Variable] = set()

    changed = True
    while changed:
        changed = False
        for lhs, alternatives in cfg.productions.items():
            if lhs in nullable:
                continue
            for rhs in alternatives:
                if len(rhs) == 0 or all(symbol in nullable for symbol in rhs):
                    nullable.add(lhs)
                    changed = True
                    break

    return nullable


def _fresh_variable(base: str, existing: set[str]) -> str:
    candidate = base
    index = 0
    while candidate in existing:
        index += 1
        candidate = f"{base}{index}"
    return candidate


def _nullable_variants(rhs: Rhs, nullable: set[Variable]) -> set[Rhs]:
    positions = [index for index, symbol in enumerate(rhs) if symbol in nullable]
    variants = {rhs}

    for remove_count in range(1, len(positions) + 1):
        for removed_positions in combinations(positions, remove_count):
            removed = set(removed_positions)
            variant = tuple(symbol for index, symbol in enumerate(rhs) if index not in removed)
            variants.add(variant)

    return variants


def eliminate_epsilon_productions(cfg: CFG, preserve_start_epsilon: bool = True) -> CFG:
    nullable = compute_nullable_variables(cfg)
    result = cfg.normalized()
    new_productions: ProductionMap = {variable: set() for variable in result.variables}

    for lhs, alternatives in result.productions.items():
        for rhs in alternatives:
            if len(rhs) == 0:
                continue
            for variant in _nullable_variants(rhs, nullable):
                if len(variant) > 0:
                    new_productions[lhs].add(variant)

    if preserve_start_epsilon and result.start_symbol in nullable:
        new_start = _fresh_variable(f"{result.start_symbol}0", result.variables)
        result.variables.add(new_start)
        new_productions[new_start] = {(result.start_symbol,), ()}
        result.start_symbol = new_start

    result.productions = new_productions
    return result


def eliminate_unit_productions(cfg: CFG) -> CFG:
    result = cfg.normalized()
    unit_edges: dict[Variable, set[Variable]] = {variable: set() for variable in result.variables}

    for lhs, alternatives in result.productions.items():
        for rhs in alternatives:
            if len(rhs) == 1 and rhs[0] in result.variables:
                unit_edges[lhs].add(rhs[0])

    unit_closure: dict[Variable, set[Variable]] = {}
    for variable in result.variables:
        closure = {variable}
        stack = list(unit_edges[variable])
        while stack:
            current = stack.pop()
            if current in closure:
                continue
            closure.add(current)
            stack.extend(unit_edges.get(current, set()))
        unit_closure[variable] = closure

    new_productions: ProductionMap = {variable: set() for variable in result.variables}
    for variable, reachable_variables in unit_closure.items():
        for reachable in reachable_variables:
            for rhs in result.productions.get(reachable, set()):
                if len(rhs) == 1 and rhs[0] in result.variables:
                    continue
                new_productions[variable].add(rhs)

    result.productions = new_productions
    return result


def remove_useless_symbols(cfg: CFG) -> CFG:
    result = cfg.normalized()
    generating: set[Variable] = set()

    changed = True
    while changed:
        changed = False
        for lhs, alternatives in result.productions.items():
            if lhs in generating:
                continue
            for rhs in alternatives:
                if all(symbol in result.terminals or symbol in generating for symbol in rhs):
                    generating.add(lhs)
                    changed = True
                    break

    if result.start_symbol not in generating:
        return CFG(
            variables={result.start_symbol},
            terminals=set(),
            start_symbol=result.start_symbol,
            productions={result.start_symbol: set()},
            epsilon_symbol=result.epsilon_symbol,
        )

    generating_productions: ProductionMap = {variable: set() for variable in generating}
    for lhs in generating:
        for rhs in result.productions.get(lhs, set()):
            if all(symbol in result.terminals or symbol in generating for symbol in rhs):
                generating_productions[lhs].add(rhs)

    reachable = {result.start_symbol}
    changed = True
    while changed:
        changed = False
        for lhs in list(reachable):
            for rhs in generating_productions.get(lhs, set()):
                for symbol in rhs:
                    if symbol in generating and symbol not in reachable:
                        reachable.add(symbol)
                        changed = True

    useful_variables = generating & reachable
    new_productions: ProductionMap = {variable: set() for variable in useful_variables}
    used_terminals: set[str] = set()

    for lhs in useful_variables:
        for rhs in generating_productions.get(lhs, set()):
            if all(symbol in result.terminals or symbol in useful_variables for symbol in rhs):
                new_productions[lhs].add(rhs)
                used_terminals.update(symbol for symbol in rhs if symbol in result.terminals)

    return CFG(
        variables=useful_variables,
        terminals=used_terminals,
        start_symbol=result.start_symbol,
        productions=new_productions,
        epsilon_symbol=result.epsilon_symbol,
    )


def simplify_cfg(cfg: CFG) -> CFG:
    without_epsilon = eliminate_epsilon_productions(cfg)
    without_unit = eliminate_unit_productions(without_epsilon)
    return remove_useless_symbols(without_unit)


def has_epsilon_production(cfg: CFG, ignore_start: bool = True) -> bool:
    for lhs, alternatives in cfg.productions.items():
        for rhs in alternatives:
            if len(rhs) == 0 and not (ignore_start and lhs == cfg.start_symbol):
                return True
    return False


def has_unit_production(cfg: CFG) -> bool:
    for alternatives in cfg.productions.values():
        for rhs in alternatives:
            if len(rhs) == 1 and rhs[0] in cfg.variables:
                return True
    return False
