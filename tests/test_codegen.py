from compiler.compiler_engine import CompilerEngine

def test_structured_safe_instructions():
    r=CompilerEngine().compile('HOME X { DEVICE d : LIGHT; TURN d ON; }')
    assert r.instructions[-1]=={'op':'TURN','args':['d','ON']}
