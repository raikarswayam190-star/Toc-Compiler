from compiler.compiler_engine import CompilerEngine

def test_generates_labels_and_operations():
    r=CompilerEngine().compile('HOME X { DEVICE d : LIGHT; IF TRUE { TURN d ON; } }')
    assert any(x[0]=='JUMP_IF_FALSE' for x in r.intermediate)
