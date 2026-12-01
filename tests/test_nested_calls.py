"""Regression test: a call may be used directly as an argument to another call."""

import pytest

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            "clanker add(left, right) {\n    ship left + right✨\n}\nhallucinate(add(2, 3))✨",
            "5\n",
        ),
        (
            "clanker add(left, right) {\n"
            "    ship left + right✨\n"
            "}\n"
            "clanker double(n) {\n"
            "    ship n * 2✨\n"
            "}\n"
            "hallucinate(add(double(5), double(10)))✨",
            "30\n",
        ),
        (
            "clanker double(n) {\n    ship n * 2✨\n}\nhallucinate(double(double(3)))✨",
            "12\n",
        ),
    ],
)
def test_call_used_directly_as_an_argument(source: str, expected: str):
    assert run(source) == expected
