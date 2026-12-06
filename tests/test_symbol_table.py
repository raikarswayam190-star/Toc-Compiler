from compiler.symbol_table import SymbolTable

def test_declare_and_lookup():
    t=SymbolTable(); assert t.declare('x','LIGHT'); assert not t.declare('x','FAN'); assert t.lookup('x')['type']=='LIGHT'
