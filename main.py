from __future__ import annotations

import argparse
import sys
from pathlib import Path

from output import format_output
from parser import parse_input
from subset_construction import construct_dfa


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert NFA(with eps) to DFA using subset construction."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        help="Path to an NFA input file in assignment text format or JSON.",
    )
    parser.add_argument("--stdin", action="store_true", help="Read NFA text from stdin.")
    return parser


def _resolve_raw_input(args: argparse.Namespace) -> str | Path:
    selected_count = int(bool(args.input_file)) + int(args.stdin)
    if selected_count != 1:
        raise ValueError("Choose exactly one input source: input_file or --stdin")

    if args.input_file:
        return Path(args.input_file)
    return sys.stdin.read()


def main(argv: list[str] | None = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(argv)

    try:
        raw_input = _resolve_raw_input(args)
    except ValueError as exc:
        parser.error(str(exc))

    try:
        nfa = parse_input(raw_input)
    except (OSError, TypeError, ValueError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

    dfa = construct_dfa(nfa)
    print(format_output(dfa))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
