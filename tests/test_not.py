"""Regression tests for the unary '!' (not) operator."""

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


def fails(source: str) -> str:
    result = run_source(source)
    assert result.exit_code == 1
    return result.stderr.rstrip("\n")


def test_not_flips_a_boolean():
    assert run("hallucinate(!✅, !❌, !!✅)✨") == "❌ ✅ ✅\n"


def test_not_rejects_non_boolean_operands():
    assert fails("hallucinate(!1)✨") == (
        "SlopLang runtime error at line 1: operand of unary '!' must be a boolean, got number"
    )
    assert fails("hallucinate(!“a”)✨") == (
        "SlopLang runtime error at line 1: operand of unary '!' must be a boolean, got string"
    )


def test_not_binds_tighter_than_logical_operators():
    # `!✅ || !❌` is `(❌) || (✅)`, not `!(✅ || ❌)`.
    assert run("hallucinate(!✅ || !❌)✨") == "✅\n"
