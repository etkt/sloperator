import pytest

from sloperator.errors import LexicalError
from sloperator.lexer import tokenize


def test_slash_slash_comment_is_rejected_regression_guard():
    """Regression guard: comments must start with an em dash (—), not ``//``.

    Pins the exact lexical error contract (line number, message, and ``str()``
    rendering) so the rule cannot silently regress into accepting ``//`` as a
    comment.
    """
    source = "x = 1\n// not a comment"
    with pytest.raises(LexicalError) as info:
        tokenize(source)
    assert info.value.line == 2
    assert info.value.message == "comments start with an em dash (—), not //"
    assert (
        str(info.value)
        == "SlopLang lexical error at line 2: comments start with an em dash (—), not //"
    )
