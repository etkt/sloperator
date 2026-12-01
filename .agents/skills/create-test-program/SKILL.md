---
name: create-test-program
description: Create a test program for a SlopLang feature: read docs/spec.md, write an example in examples/, and add an exact-output test in tests/test_example_outputs.py.
---

# Create Test Program

Given a language feature, from the project root:

1. Read `docs/spec.md` and find the feature's exact behavior (grammar, values, operators, error messages). The spec is the source of truth — never guess at behavior.
2. Write a small program in `examples/<feature>.slop` that demonstrates the feature. Start with an em-dash comment saying what it demonstrates, keep it to a handful of statements, and use SlopLang source exactly: statements end with `✨`, strings use curly quotes `“ ”`, booleans are `✅`/`❌`. Print each value to be checked with its own `hallucinate`.
3. Run `uv run sloperator.py examples/<feature>.slop` to get the actual output.
4. Add an exact-output test to `tests/test_example_outputs.py` (create the file first with this header if it does not exist):

```python
"""Exact output tests for the example programs."""

from pathlib import Path

from sloperator.runner import run_source

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
```

One test per example, asserting `result.stdout` byte-for-byte:

```python
def test_<feature>_example_output():
    result = run_source((EXAMPLES / "<feature>.slop").read_text(encoding="utf-8"))
    assert result.stdout == "<exact output, one line per hallucinate>"
```

5. Run `uv run ruff format` (per AGENTS.md), then `uv run pytest tests/test_example_outputs.py tests/test_examples.py -v`, and report the example's actual output.
