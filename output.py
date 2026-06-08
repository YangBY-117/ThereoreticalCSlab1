from __future__ import annotations

import re

from model import CFG, Rhs


def _natural_key(value: str) -> tuple:
    pieces = re.split(r"(\d+)", value)
    return tuple(int(piece) if piece.isdigit() else piece for piece in pieces)


def _ordered_symbols(symbols: set[str], first: str | None = None) -> list[str]:
    ordered = sorted(symbols, key=_natural_key)
    if first in ordered:
        ordered.remove(first)
        ordered.insert(0, first)
    return ordered


def format_rhs(rhs: Rhs, epsilon_symbol: str = "eps") -> str:
    if len(rhs) == 0:
        return epsilon_symbol
    return " ".join(rhs)


def format_cfg(cfg: CFG, title: str | None = None) -> str:
    lines: list[str] = []
    if title:
        lines.append(title)

    lines.append(f"Variables: {' '.join(_ordered_symbols(cfg.variables, cfg.start_symbol))}")
    lines.append(f"Terminals: {' '.join(_ordered_symbols(cfg.terminals))}")
    lines.append(f"Start: {cfg.start_symbol}")
    lines.append("Productions:")

    for lhs in _ordered_symbols(cfg.variables, cfg.start_symbol):
        alternatives = cfg.productions.get(lhs, set())
        if not alternatives:
            continue
        formatted_alternatives = sorted(
            (format_rhs(rhs, cfg.epsilon_symbol) for rhs in alternatives),
            key=_natural_key,
        )
        lines.append(f"{lhs} -> {' | '.join(formatted_alternatives)}")

    return "\n".join(lines)
