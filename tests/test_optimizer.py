from compiler.optimizer import Optimizer

def test_constant_folding():
    assert ('CONST','t1',6) in Optimizer().optimize([('BINARY','*',2,3,'t1')])
