from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.ast_nodes import Home

def test_parse_home_and_nested_if():
    ast=Parser(Lexer('HOME X { DEVICE d : LIGHT; IF TRUE { TURN d ON; } ELSE { TURN d OFF; } }').tokenize()).parse()
    assert isinstance(ast,Home) and ast.statements[1].else_body
