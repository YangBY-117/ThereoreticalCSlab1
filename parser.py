from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from model import CFG, PDA, PDATransition


EPSILON_ALIASES = {"eps", "epsilon", "lambda", "\u03b5", "\u03bb"}


def _read_text(raw_data: str | Path) -> str:
    if isinstance(raw_data, Path):
        return raw_data.read_text(encoding="utf-8")

    if isinstance(raw_data, str):
        if "\n" not in raw_data and "\r" not in raw_data:
            candidate_path = Path(raw_data)
            try:
                if candidate_path.is_file():
                    return candidate_path.read_text(encoding="utf-8")
            except OSError:
                pass
        return raw_data

    raise TypeError("raw_data must be a dict, text string, or file path")


def _clean_lines(text: str) -> list[str]:
    lines: list[str] = []
    for raw_line in text.replace("\u2192", "->").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if line:
            lines.append(line)
    return lines


def _split_symbols(value: str) -> list[str]:
    return [item for item in value.replace(",", " ").split() if item]


def _tokenize_compact(text: str, known_symbols: set[str]) -> list[str]:
    if text in EPSILON_ALIASES:
        return []

    tokens: list[str] = []
    candidates = sorted((symbol for symbol in known_symbols if symbol), key=len, reverse=True)
    index = 0
    while index < len(text):
        if text[index] == "[":
            end_index = text.find("]", index)
            if end_index == -1:
                raise ValueError(f"Unclosed variable token in RHS: {text}")
            tokens.append(text[index : end_index + 1])
            index = end_index + 1
            continue

        matched = None
        for symbol in candidates:
            if text.startswith(symbol, index):
                matched = symbol
                break

        if matched is None:
            matched = text[index]

        tokens.append(matched)
        index += len(matched)

    return tokens


def _parse_rhs(rhs_text: str, known_symbols: set[str]) -> tuple[str, ...]:
    stripped = rhs_text.strip()
    if stripped in EPSILON_ALIASES:
        return ()

    if any(character.isspace() for character in stripped):
        tokens = _split_symbols(stripped)
    else:
        tokens = _tokenize_compact(stripped, known_symbols)

    if len(tokens) == 1 and tokens[0] in EPSILON_ALIASES:
        return ()
    if any(token in EPSILON_ALIASES for token in tokens):
        raise ValueError("eps can only appear alone on the right-hand side")

    return tuple(tokens)


def _normalize_cfg_dict(data: dict[str, Any]) -> CFG:
    variables = set(data["variables"])
    terminals = set(data["terminals"])
    start_symbol = data["start_symbol"]
    epsilon_symbol = data.get("epsilon_symbol", "eps")
    productions: dict[str, set[tuple[str, ...]]] = {variable: set() for variable in variables}

    for lhs, alternatives in data["productions"].items():
        productions.setdefault(lhs, set())
        variables.add(lhs)
        for rhs in alternatives:
            if isinstance(rhs, str):
                parsed_rhs = _parse_rhs(rhs, variables | terminals)
            else:
                parsed_rhs = tuple(rhs)
            productions[lhs].add(parsed_rhs)

    return _validate_cfg(CFG(variables, terminals, start_symbol, productions, epsilon_symbol))


def _validate_cfg(cfg: CFG) -> CFG:
    if cfg.start_symbol not in cfg.variables:
        raise ValueError("start_symbol must be in variables")

    for lhs, alternatives in cfg.productions.items():
        if lhs not in cfg.variables:
            raise ValueError(f"Production lhs is not a variable: {lhs}")
        for rhs in alternatives:
            unknown = set(rhs) - cfg.variables - cfg.terminals
            if unknown:
                joined = ", ".join(sorted(unknown))
                raise ValueError(f"Production {lhs} uses unknown symbol(s): {joined}")

    for variable in cfg.variables:
        cfg.productions.setdefault(variable, set())
    return cfg


def parse_cfg_input(raw_data: dict[str, Any] | str | Path) -> CFG:
    if isinstance(raw_data, dict):
        return _normalize_cfg_dict(raw_data)

    text = _read_text(raw_data)
    stripped = text.lstrip()
    if stripped.startswith("{"):
        return _normalize_cfg_dict(json.loads(text))

    lines = _clean_lines(text)
    if lines and lines[0].upper() == "CFG":
        lines = lines[1:]

    declared_variables: list[str] = []
    declared_terminals: list[str] = []
    start_symbol: str | None = None
    production_lines: list[str] = []

    in_productions = False
    for line in lines:
        lower_line = line.lower()
        if lower_line in {"productions:", "production:"}:
            in_productions = True
            continue

        if "->" in line:
            production_lines.append(line)
            continue

        if not in_productions and ":" in line:
            key, value = line.split(":", 1)
            key = key.strip().lower()
            value = value.strip()
            if key in {"variables", "nonterminals", "v"}:
                declared_variables = _split_symbols(value)
            elif key in {"terminals", "t"}:
                declared_terminals = _split_symbols(value)
            elif key in {"start", "start_symbol"}:
                start_symbol = value
            continue

        if in_productions:
            production_lines.append(line)

    if not production_lines:
        raise ValueError("CFG input must contain at least one production")

    lhs_variables = [line.split("->", 1)[0].strip() for line in production_lines]
    variables = set(declared_variables or lhs_variables)
    terminals = set(declared_terminals)
    known_symbols = variables | terminals
    productions: dict[str, set[tuple[str, ...]]] = {variable: set() for variable in variables}

    for line in production_lines:
        lhs, rhs_text = line.split("->", 1)
        lhs = lhs.strip()
        variables.add(lhs)
        productions.setdefault(lhs, set())
        for alternative in rhs_text.split("|"):
            rhs = _parse_rhs(alternative, known_symbols | variables | terminals)
            productions[lhs].add(rhs)

    if start_symbol is None:
        start_symbol = lhs_variables[0]

    if not terminals:
        referenced_symbols = {symbol for alternatives in productions.values() for rhs in alternatives for symbol in rhs}
        terminals = referenced_symbols - variables

    return _validate_cfg(CFG(variables, terminals, start_symbol, productions))


def _parse_push_symbols(push_text: str, stack_symbols: set[str]) -> tuple[str, ...]:
    stripped = push_text.strip()
    if not stripped or stripped in EPSILON_ALIASES:
        return ()
    if any(character.isspace() for character in stripped):
        tokens = _split_symbols(stripped)
    else:
        tokens = _tokenize_compact(stripped, stack_symbols)
    if len(tokens) == 1 and tokens[0] in EPSILON_ALIASES:
        return ()
    if any(token in EPSILON_ALIASES for token in tokens):
        raise ValueError("eps can only appear alone as a push string")
    return tuple(tokens)


def _normalize_transition_dict(item: dict[str, Any], epsilon_symbol: str, stack_symbols: set[str]) -> PDATransition:
    push_raw = item.get("push_symbols", item.get("push", []))
    if isinstance(push_raw, str):
        push_symbols = _parse_push_symbols(push_raw, stack_symbols)
    else:
        push_symbols = tuple(push_raw)

    input_symbol = item.get("input_symbol", item.get("input", epsilon_symbol))
    if input_symbol in EPSILON_ALIASES:
        input_symbol = epsilon_symbol

    return PDATransition(
        from_state=item["from_state"],
        input_symbol=input_symbol,
        stack_top=item["stack_top"],
        to_state=item["to_state"],
        push_symbols=push_symbols,
    )


def _normalize_pda_dict(data: dict[str, Any]) -> PDA:
    states = set(data["states"])
    input_symbols = set(data["input_symbols"])
    stack_symbols = set(data["stack_symbols"])
    start_state = data["start_state"]
    start_stack_symbol = data.get("start_stack_symbol", data.get("start_stack"))
    epsilon_symbol = data.get("epsilon_symbol", "eps")
    accept_states = set(data.get("accept_states", []))
    transitions = [
        _normalize_transition_dict(item, epsilon_symbol, stack_symbols)
        for item in data.get("transitions", [])
    ]

    return _validate_pda(
        PDA(
            states=states,
            input_symbols=input_symbols,
            stack_symbols=stack_symbols,
            start_state=start_state,
            start_stack_symbol=start_stack_symbol,
            transitions=transitions,
            accept_states=accept_states,
            epsilon_symbol=epsilon_symbol,
        )
    )


def _validate_pda(pda: PDA) -> PDA:
    if pda.start_state not in pda.states:
        raise ValueError("start_state must be in states")
    if pda.start_stack_symbol not in pda.stack_symbols:
        raise ValueError("start_stack_symbol must be in stack_symbols")
    if not pda.accept_states <= pda.states:
        raise ValueError("accept_states must be a subset of states")

    for transition in pda.transitions:
        if transition.from_state not in pda.states or transition.to_state not in pda.states:
            raise ValueError(f"Transition has unknown state: {transition}")
        if transition.input_symbol != pda.epsilon_symbol and transition.input_symbol not in pda.input_symbols:
            raise ValueError(f"Transition has unknown input symbol: {transition.input_symbol}")
        if transition.stack_top not in pda.stack_symbols:
            raise ValueError(f"Transition has unknown stack top: {transition.stack_top}")
        unknown_push = set(transition.push_symbols) - pda.stack_symbols
        if unknown_push:
            joined = ", ".join(sorted(unknown_push))
            raise ValueError(f"Transition pushes unknown stack symbol(s): {joined}")

    return pda


def parse_pda_input(raw_data: dict[str, Any] | str | Path) -> PDA:
    if isinstance(raw_data, dict):
        return _normalize_pda_dict(raw_data)

    text = _read_text(raw_data)
    stripped = text.lstrip()
    if stripped.startswith("{"):
        return _normalize_pda_dict(json.loads(text))

    lines = _clean_lines(text)
    if lines and lines[0].upper() == "PDA":
        lines = lines[1:]

    values: dict[str, str] = {}
    transition_lines: list[str] = []
    in_transitions = False

    for line in lines:
        lower_line = line.lower()
        if lower_line in {"transitions:", "delta:"}:
            in_transitions = True
            continue
        if "->" in line:
            transition_lines.append(line)
            continue
        if not in_transitions and ":" in line:
            key, value = line.split(":", 1)
            values[key.strip().lower()] = value.strip()

    states = set(_split_symbols(values["states"]))
    input_symbols = set(_split_symbols(values.get("input_symbols", values.get("input", ""))))
    stack_symbols = set(_split_symbols(values.get("stack_symbols", values.get("stack", ""))))
    start_state = values["start_state"]
    start_stack_symbol = values.get("start_stack_symbol", values.get("start_stack"))
    accept_states = set(_split_symbols(values.get("accept_states", "")))

    transitions: list[PDATransition] = []
    for line in transition_lines:
        lhs_text, rhs_text = line.split("->", 1)
        lhs_parts = _split_symbols(lhs_text)
        rhs_parts = _split_symbols(rhs_text)
        if len(lhs_parts) != 3 or len(rhs_parts) < 1:
            raise ValueError(f"Invalid PDA transition line: {line}")
        from_state, input_symbol, stack_top = lhs_parts
        to_state = rhs_parts[0]
        push_text = " ".join(rhs_parts[1:])
        if input_symbol in EPSILON_ALIASES:
            input_symbol = "eps"
        transitions.append(
            PDATransition(
                from_state=from_state,
                input_symbol=input_symbol,
                stack_top=stack_top,
                to_state=to_state,
                push_symbols=_parse_push_symbols(push_text, stack_symbols),
            )
        )

    return _validate_pda(
        PDA(
            states=states,
            input_symbols=input_symbols,
            stack_symbols=stack_symbols,
            start_state=start_state,
            start_stack_symbol=start_stack_symbol,
            transitions=transitions,
            accept_states=accept_states,
        )
    )
