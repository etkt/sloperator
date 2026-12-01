"""Regression test: unary '-' must reject booleans (SlopLang has no numeric booleans)."""

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


def fails(source: str) -> str:
    result = run_source(source)
    assert result.exit_code == 1
    return result.stderr.rstrip("\n")


def test_unary_minus_rejects_booleans():
    assert fails("hallucinate(-✅)✨") == (
        "SlopLang runtime error at line 1: operand of unary '-' must be a number, got boolean"
    )


def test_unary_minus_still_negates_numbers():
    assert run("hallucinate(-1)✨") == "-1\n"
