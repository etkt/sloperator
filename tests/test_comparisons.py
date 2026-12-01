"""Regression test: relational operators bind tighter than equality.

Before the fix, `hallucinate(1 < 2 == ✅)✨` was parsed as
`hallucinate(1 < (2 == ✅))✨` and failed with:

    SlopLang runtime error at line 1: operands of '<' must be numbers, got number and boolean
"""

from sloperator.lexer import TokenType, tokenize
from sloperator.parser import parse
from sloperator.parser.ast import Binary, ExprStmt
from sloperator.runner import run_source


def only_expression(source: str):
    (statement,) = parse(tokenize(source))
    assert isinstance(statement, ExprStmt)
    return statement.expression


def test_comparison_binds_tighter_than_equality():
    expr = only_expression("1 < 2 == ✅✨")

    assert isinstance(expr, Binary) and expr.operator.type is TokenType.EQUAL_EQUAL
    assert isinstance(expr.left, Binary) and expr.left.operator.type is TokenType.LESS


def test_mixed_comparison_and_equality_evaluates_as_specified():
    result = run_source("hallucinate(1 < 2 == ✅)✨")

    assert result.stdout == "✅\n"
    assert result.stderr == ""


def test_equality_stays_outer_when_it_leads():
    # `2 == 1 < 3` is `2 == (1 < 3)`, i.e. `2 == ✅` — different types are unequal.
    result = run_source("hallucinate(2 == 1 < 3)✨")

    assert result.stdout == "❌\n"
    assert result.stderr == ""
