from .ast_nodes import *
from .symbol_table import SymbolTable
from .error_handler import SemanticError

class SemanticAnalyzer:
    def __init__(self): self.table=SymbolTable()
    def fail(self,msg,node): raise SemanticError(msg,node.line,node.column,'semantic')
    def analyze(self,home):
        for s in home.statements:
            if isinstance(s,DeviceDecl) and not self.table.declare(s.name,s.device_type,s): self.fail(f"Duplicate device {s.name}",s)
        self.statements(home.statements); return self.table
    def check_expr(self,e,node):
        if isinstance(e,Literal): return 'bool' if isinstance(e.value,bool) else 'number'
        if isinstance(e,Name):
            if not self.table.lookup(e.identifier): self.fail(f"Undeclared device {e.identifier}",node)
            return 'device'
        if isinstance(e,Attribute):
            if not isinstance(e.base,Name) or not self.table.lookup(e.base.identifier): self.fail('Sensor reference must name a declared device',node)
            typ=self.table.lookup(e.base.identifier)['type']
            if typ!='SENSOR': self.fail(f"{e.base.identifier} is not a sensor",node)
            if e.name.lower() not in ('temperature','motion'): self.fail(f"Unknown sensor property {e.name}",node)
            return 'number' if e.name.lower()=='temperature' else 'bool'
        if isinstance(e,Unary):
            kind=self.check_expr(e.operand,node)
            if e.op=='NOT' and kind!='bool': self.fail('NOT requires a boolean expression',node)
            return 'bool' if e.op=='NOT' else 'number'
        if isinstance(e,Binary):
            a=self.check_expr(e.left,node); b=self.check_expr(e.right,node)
            if e.op in ('AND','OR') and (a!='bool' or b!='bool'): self.fail(f"{e.op} requires boolean operands",node)
            if e.op in ('+','-','*','/') and (a!='number' or b!='number'): self.fail('Arithmetic requires numeric operands',node)
            return 'bool' if e.op in ('AND','OR','==','!=','<','>','<=','>=') else 'number'
    def statements(self,items):
        for s in items:
            if isinstance(s,DeviceDecl): continue
            if isinstance(s,Action):
                info=self.table.lookup(s.device)
                if not info: self.fail(f"Undeclared device {s.device}",s)
                ty=info['type']; a=s.action
                if a=='TURN' and ty not in ('LIGHT','FAN'): self.fail('TURN is valid only for lights and fans',s)
                if a in ('LOCK','UNLOCK') and ty!='DOOR': self.fail(f"{a} is valid only for doors",s)
                if a=='SET_SPEED' and ty!='FAN': self.fail('SPEED is valid only for fans',s)
                if a=='SET_BRIGHTNESS' and ty!='LIGHT': self.fail('BRIGHTNESS is valid only for lights',s)
                if a.startswith('SET_'):
                    self.check_expr(s.value,s)
                    if not isinstance(s.value,Literal) or not isinstance(s.value.value,(int,float)): self.fail('Device setting must be a numeric literal',s)
                    n=s.value.value
                    if a=='SET_SPEED' and not 1<=n<=5: self.fail('Fan speed must be from 1 to 5',s)
                    if a=='SET_BRIGHTNESS' and not 0<=n<=100: self.fail('Brightness must be from 0 to 100',s)
            if isinstance(s,(When,If)):
                if self.check_expr(s.condition,s)!='bool': self.fail('Condition must be boolean',s)
                if isinstance(s,When): self.statements(s.body)
                else: self.statements(s.then_body); self.statements(s.else_body)
            if isinstance(s,At):
                if not 0<=s.hour<=23 or not 0<=s.minute<=59: self.fail('Schedule time must be valid 24-hour time',s)
                self.statements(s.body)
