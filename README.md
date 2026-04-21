# NFA -> DFA (with ε transitions) Lab Skeleton

This repository provides a collaboration-friendly skeleton for subset construction.

## Project Structure

- `main.py`: entrypoint and workflow wiring.
- `model.py`: core data structures (`NFA`, `DFA`, shared type aliases).
- `parser.py`: input parsing (`parse_input`).
- `epsilon.py`: `epsilon_closure`, `move`, `canonical_subset`.
- `subset_construction.py`: BFS subset construction (`construct_dfa`).
- `output.py`: output formatting (`format_output`).
- `tests.py`: minimal verification tests.

## Module Responsibilities

- **model**: keeps shared data contracts stable for all contributors.
- **parser**: turns raw input into normalized `NFA` model.
- **epsilon**: isolated, unit-testable epsilon logic.
- **subset_construction**: single source of truth for BFS state discovery.
- **output**: keeps presentation independent from algorithm logic.
- **main**: only orchestration, no business logic.

## Naming Convention (snake_case)

Key unified names:

- `nfa_states`, `alphabet`, `start_state`, `accept_states`, `transitions`, `eps_symbol`
- `epsilon_closure`, `move`, `canonical_subset`, `construct_dfa`, `format_output`
- `subset_to_dfa_id`, `dfa_id_to_subset`, `dfa_transitions`, `dfa_accept_states`
- `visited_subsets`, `bfs_queue`, `current_subset`, `next_subset`

## Core Flow

`parse_input` -> initial `epsilon_closure({start_state})` -> BFS subset construction -> `format_output`

Subset construction follows lab constraints:

1. start DFA state is closure of NFA start state.
2. transition rule: `epsilon_closure(move(S, a))` for non-`eps` symbols only.
3. empty subset is skipped (no explicit dead state output).
4. accepting DFA states are subsets intersecting NFA accepting set.
5. DFA naming is `q0`, `q1`, ... by BFS discovery order.

## Run

```bash
python main.py path/to/nfa.txt
cat nfa.txt | python main.py --stdin
```

Input sources are mutually exclusive: choose one of `input_file` or `--stdin`.

NFA text input format:

```text
N M T
<alphabet symbols separated by spaces>
<start_state>
F <accept_state_1> <accept_state_2> ...
<from symbol to>
... (T lines)
```

DFA output format:

```text
<dfa_state_count>
<dfa_start_state>
K <dfa_accept_state_1> <dfa_accept_state_2> ...
<from symbol to>
...
```

## Test

```bash
python -m unittest tests.py -v
```

## Collaboration Suggestion

- **Parser owner**: focus on `parser.py` + `model.py`.
- **Epsilon owner**: focus on `epsilon.py` + closure-focused tests.
- **BFS owner**: focus on `subset_construction.py`.
- **Output/Test owner**: focus on `output.py` + `tests.py`.

## Current Assumptions

- `eps_symbol` is fixed to `"eps"` unless overridden in parser input.
- Assignment text input format is fully supported and validated by `parse_input`.
- Parser also accepts dict/JSON input for internal tests and debugging.
