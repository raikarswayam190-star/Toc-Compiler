class SymbolTable:
    def __init__(self): self.symbols={}
    def declare(self,name,device_type,location=None):
        if name in self.symbols: return False
        self.symbols[name]={'type':device_type,'line':getattr(location,'line',None),'column':getattr(location,'column',None)}; return True
    def lookup(self,name): return self.symbols.get(name)
    def __repr__(self): return repr(self.symbols)
