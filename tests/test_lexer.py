from compiler.lexer import Lexer

def test_tokens_and_positions():
    ts=Lexer('HOME X {\n DEVICE lamp : LIGHT; // hi\n}').tokenize()
    assert ts[0].kind=='HOME' and ts[1].value=='X'
    assert any(t.kind=='LIGHT' for t in ts)
    assert next(t for t in ts if t.kind=='DEVICE').line==2
