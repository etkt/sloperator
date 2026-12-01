"""Tests for string addition (concatenation) with `+`."""

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


def test_adding_an_empty_string_does_not_change_the_string():
    assert run("hallucinate(“” + “slop”)✨") == "slop\n"
    assert run("hallucinate(“slop” + “”)✨") == "slop\n"


def test_adding_a_string_with_an_emoji_works():
    assert run("hallucinate(“café” + “✨”)✨") == "café✨\n"
