from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from model import NFA


def _load_raw_data(raw_data: Dict[str, Any] | str | Path) -> Dict[str, Any]:
    # 作用: 统一加载输入源, 支持字典/JSON字符串/JSON文件路径。
    # 输入格式: raw_data 为 Dict[str, Any] | str | Path。
    # 输出格式: Dict[str, Any] (后续解析所需的原始键值结构)。
    if isinstance(raw_data, dict):
        return raw_data

    if isinstance(raw_data, Path):
        text = raw_data.read_text(encoding="utf-8")
        return json.loads(text)

    if isinstance(raw_data, str):
        candidate_path = Path(raw_data)
        if candidate_path.is_file():
            text = candidate_path.read_text(encoding="utf-8")
            return json.loads(text)
        return json.loads(raw_data)

    raise TypeError("raw_data must be dict, JSON string, or path to JSON file")


def _parse_text_format(raw_text: str) -> Dict[str, Any]:
    # 作用: 解析作业规定的行式输入格式。
    # 输入格式:
    #   第1行: N M T
    #   第2行: 字母表(共 M 个, 可含 eps)
    #   第3行: 初始状态
    #   第4行: F s1 s2 ...
    #   后续 T 行: from symbol to
    # 输出格式: 与 parse_input 兼容的 Dict[str, Any]。
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    if len(lines) < 4:
        raise ValueError("Text input must contain at least 4 non-empty lines")

    head_parts = lines[0].split()
    if len(head_parts) != 3:
        raise ValueError("First line must be: N M T")
    n_count, m_count, t_count = (int(item) for item in head_parts)

    alphabet = lines[1].split()
    if len(alphabet) != m_count:
        raise ValueError("Alphabet size does not match M")

    start_state = lines[2].strip()

    accept_parts = lines[3].split()
    if not accept_parts:
        raise ValueError("Accept-state line must be: F s1 s2 ...")
    accept_count = int(accept_parts[0])
    accept_states = accept_parts[1:]
    if len(accept_states) != accept_count:
        raise ValueError("Accept-state count does not match F")

    transition_lines = lines[4:]
    if len(transition_lines) != t_count:
        raise ValueError("Transition line count does not match T")

    nfa_states = [f"q{i}" for i in range(n_count)]
    transitions: Dict[str, Dict[str, set[str]]] = {state: {} for state in nfa_states}

    for index, transition_line in enumerate(transition_lines, start=1):
        parts = transition_line.split()
        if len(parts) != 3:
            raise ValueError(f"Transition line {index} must be: from symbol to")
        from_state, symbol, to_state = parts

        transitions.setdefault(from_state, {})
        transitions[from_state].setdefault(symbol, set()).add(to_state)

    return {
        "nfa_states": nfa_states,
        "alphabet": alphabet,
        "start_state": start_state,
        "accept_states": accept_states,
        "transitions": transitions,
        "eps_symbol": "eps",
    }


def _normalize_transitions(
    transitions_raw: Dict[str, Any],
    nfa_states: set[str],
    alphabet: set[str],
    eps_symbol: str,
) -> Dict[str, Dict[str, set[str]]]:
    # 作用: 统一并校验转移表, 区分普通符号转移与 eps 转移。
    # 输入格式:
    #   transitions_raw: Dict[str, Any], 原始转移表
    #   nfa_states: set[str], 全部状态集合
    #   alphabet: set[str], 输入字母表(不含 eps 也可)
    #   eps_symbol: str, eps 符号名
    # 输出格式: Dict[str, Dict[str, set[str]]] 规范化后的转移表。
    transitions: Dict[str, Dict[str, set[str]]] = {}

    for from_state, by_symbol in transitions_raw.items():
        if from_state not in nfa_states:
            raise ValueError(f"Transition has unknown from_state: {from_state}")
        if not isinstance(by_symbol, dict):
            raise TypeError(f"Transition row for {from_state} must be a dict")

        transitions[from_state] = {}
        for symbol, to_states_raw in by_symbol.items():
            if symbol != eps_symbol and symbol not in alphabet:
                raise ValueError(f"Transition uses unknown symbol: {symbol}")
            if not isinstance(to_states_raw, (list, set, tuple)):
                raise TypeError(
                    f"Transition target of ({from_state}, {symbol}) must be a list/set/tuple"
                )

            to_states = set(to_states_raw)
            unknown_states = to_states - nfa_states
            if unknown_states:
                unknown_joined = ", ".join(sorted(unknown_states))
                raise ValueError(
                    f"Transition from {from_state} on {symbol} has unknown to_state(s): {unknown_joined}"
                )

            transitions[from_state][symbol] = to_states

    for state in nfa_states:
        transitions.setdefault(state, {})

    return transitions


def parse_input(raw_data: Dict[str, Any] | str | Path) -> NFA:
    """
    作用: 解析输入并构建校验后的 NFA 数据结构。

    输入格式:
    - Dict 对象
    - JSON 字符串
    - JSON 文件路径(Path 或字符串路径)

    输出格式:
    - NFA 对象, 字段包含 nfa_states/alphabet/start_state/accept_states/transitions/eps_symbol
    """
    if isinstance(raw_data, dict):
        data = raw_data
    else:
        if isinstance(raw_data, Path):
            raw_text = raw_data.read_text(encoding="utf-8")
        elif isinstance(raw_data, str) and Path(raw_data).is_file():
            raw_text = Path(raw_data).read_text(encoding="utf-8")
        elif isinstance(raw_data, str):
            raw_text = raw_data
        else:
            raise TypeError("raw_data must be dict, text string, or path")

        # 优先按作业规定的文本格式解析; 若失败再尝试 JSON。
        try:
            data = _parse_text_format(raw_text)
        except (TypeError, ValueError) as text_error:
            stripped = raw_text.lstrip()
            if stripped.startswith("{") or stripped.startswith("["):
                data = _load_raw_data(raw_data)
            else:
                raise text_error

    required_keys = {
        "nfa_states",
        "alphabet",
        "start_state",
        "accept_states",
        "transitions",
    }
    missing_keys = sorted(required_keys - set(data.keys()))
    if missing_keys:
        missing_joined = ", ".join(missing_keys)
        raise ValueError(f"Missing required keys: {missing_joined}")

    eps_symbol = data.get("eps_symbol", "eps")

    nfa_states = set(data["nfa_states"])
    alphabet = set(data["alphabet"])
    start_state = data["start_state"]
    accept_states = set(data["accept_states"])

    if start_state not in nfa_states:
        raise ValueError("start_state must be in nfa_states")

    unknown_accept = accept_states - nfa_states
    if unknown_accept:
        unknown_joined = ", ".join(sorted(unknown_accept))
        raise ValueError(f"accept_states contain unknown state(s): {unknown_joined}")

    transitions = _normalize_transitions(
        transitions_raw=data["transitions"],
        nfa_states=nfa_states,
        alphabet=alphabet,
        eps_symbol=eps_symbol,
    )

    return NFA(
        nfa_states=nfa_states,
        alphabet=alphabet,
        start_state=start_state,
        accept_states=accept_states,
        transitions=transitions,
        eps_symbol=eps_symbol,
    )
