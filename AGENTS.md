# AGENTS.md

A SlopLang interpreter: a tree-walking Python implementation of the language specified in [`docs/spec.md`](docs/spec.md).

## Layout

- `sloperator.py` — CLI entry: `uv run sloperator.py [--check] file.slop`
- `sloperator/lexer/` → `sloperator/parser/` → `sloperator/evaluator/` — the three pipeline stages
- `sloperator/runner.py` — `run_program`, `check_program`, `run_source`; tests call `run_source` in-memory
- `tests/` — pytest suite; `tests/test_examples.py` executes every `examples/*.slop`, so examples must stay runnable
- `docs/spec.md` — the language specification

## Validation

Run from the project root (Python 3.13, always via `uv run`):

```bash
uv run pytest              # tests (single test: uv run pytest tests/test_evaluator.py::test_name)
uv run ruff format --check # formatting
uv run ruff check          # lint
uv run ty check            # types
```

The `validate` skill runs the first three; it does not run `ty check`.

Run the ruff formatter after every code change, including new or edited test files:

```bash
uv run ruff format
```

Then re-run `uv run ruff format --check` to confirm everything is formatted before moving on.

## Regression tests

Add a regression test whenever a bug fix or behavior change touches the lexer, parser, or evaluator: encode the exact source input and the expected output or exact error message that was wrong before the fix (see `tests/test_unary_minus.py`, `tests/test_nested_calls.py`). Use `run_source` from `sloperator.runner` — no CLI or fixtures needed — and put the test in the relevant existing file or a new `tests/test_<feature>.py`.

Comparison and operator-precedence regressions live in `tests/test_comparisons.py`; run them with:

```bash
uv run pytest tests/test_comparisons.py
```

## Language behavior

`docs/spec.md` is the source of truth for SlopLang semantics — grammar, values, operators, and error messages. Consult it before changing or "fixing" behavior, and update it when behavior changes. Its non-ASCII literals are real source code: statements end in `✨`, strings use curly quotes `“ ”`, booleans are `✅`/`❌`, comments start with `—` — never normalize them to ASCII in tests, examples, or the spec.
