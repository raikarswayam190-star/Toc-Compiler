import pytest
from compiler.compiler_engine import CompilerEngine
from compiler.error_handler import SemanticError

def test_rejects_invalid_device_operation():
    with pytest.raises(SemanticError): CompilerEngine().compile('HOME X { DEVICE d : DOOR; TURN d ON; }')

def test_accepts_example_programs():
    from pathlib import Path
    for p in Path('examples').glob('*.shs'):
        if not p.name.startswith('invalid'): CompilerEngine().compile(p.read_text())

def test_rejects_every_invalid_example_for_compile_error():
    from pathlib import Path
    from compiler.error_handler import LexError, ParseError, SemanticError
    expected={
        'invalid_lexical.shs':LexError,
        'invalid_syntax.shs':ParseError,
        'invalid_semantic.shs':SemanticError,
        'invalid_undeclared.shs':SemanticError,
        'invalid_type.shs':SemanticError,
        'invalid_program.shs':SemanticError,
    }
    for filename,error_type in expected.items():
        with pytest.raises(error_type):
            CompilerEngine().compile((Path('examples')/filename).read_text())
