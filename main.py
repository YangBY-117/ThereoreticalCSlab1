from __future__ import annotations

import argparse
import sys
from pathlib import Path

from grammar_transform import simplify_cfg
from output import format_cfg
from parser import parse_cfg_input, parse_pda_input
from pda_to_cfg import convert_pda_to_cfg


def _add_input_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("input_file", nargs="?", help="Path to an input text or JSON file.")
    parser.add_argument("--stdin", action="store_true", help="Read input from stdin.")


def _resolve_raw_input(args: argparse.Namespace) -> str | Path:
    selected_count = int(bool(args.input_file)) + int(args.stdin)
    if selected_count != 1:
        raise ValueError("Choose exactly one input source: input_file or --stdin")
    if args.input_file:
        return Path(args.input_file)
    return sys.stdin.read()


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Experiment 2: CFG simplification and PDA-to-CFG construction."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    cfg_parser = subparsers.add_parser("cfg", help="Simplify a context-free grammar.")
    _add_input_arguments(cfg_parser)
    cfg_parser.add_argument("--show-original", action="store_true", help="Print the parsed CFG first.")

    pda_parser = subparsers.add_parser("pda", help="Convert a PDA to an equivalent CFG and simplify it.")
    _add_input_arguments(pda_parser)
    pda_parser.add_argument(
        "--simplified-only",
        action="store_true",
        help="Only print the simplified CFG instead of both CFGs.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    arg_parser = _build_arg_parser()
    args = arg_parser.parse_args(argv)

    try:
        raw_input = _resolve_raw_input(args)
    except ValueError as exc:
        arg_parser.error(str(exc))

    try:
        if args.command == "cfg":
            cfg = parse_cfg_input(raw_input)
            simplified = simplify_cfg(cfg)
            if args.show_original:
                print(format_cfg(cfg, "Original CFG"))
                print()
            print(format_cfg(simplified, "Simplified CFG"))
            return 0

        if args.command == "pda":
            pda = parse_pda_input(raw_input)
            converted = convert_pda_to_cfg(pda)
            simplified = simplify_cfg(converted)
            if not args.simplified_only:
                print(format_cfg(converted, "Equivalent CFG generated from PDA"))
                print()
            print(format_cfg(simplified, "Simplified CFG"))
            return 0
    except (OSError, TypeError, ValueError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

    arg_parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
