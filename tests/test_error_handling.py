import pytest
from compiler.lexer import Lexer
from compiler.error_handler import LexError

def test_lexical_error_has_position():
    with pytest.raises(LexError,match='1:') : Lexer('@').tokenize()
