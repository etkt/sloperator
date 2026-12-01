"""Regression test: identifiers may contain digits after the first character."""

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


def fails(source: str) -> str:
    result = run_source(source)
    assert result.exit_code == 1
    return result.stderr.rstrip("\n")


def test_identifier_with_trailing_digits_runs():
    """Regression guard: names like ``score2`` must lex as a single identifier."""
    assert run("slop score2 = 40✨\nscore2 = score2 + 2✨\nhallucinate(score2)✨\n") == "42\n"


def test_identifier_with_underscore_and_digits_runs():
    assert run("slop _score2 = 40✨\n_score2 = _score2 + 2✨\nhallucinate(_score2)✨\n") == "42\n"


def test_identifier_starting_with_a_digit_is_still_rejected():
    assert fails("slop 2score = 40✨\n") == (
        "SlopLang syntax error at line 1: expected a variable name after 'slop', found '2'"
    )
