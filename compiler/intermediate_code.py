from .ast_nodes import *

class IntermediateCode:
    def __init__(self): self.code=[]; self.temp=0; self.label=0; self.lookups={}
    def emit(self,*row): self.code.append(tuple(row))
    def new_temp(self): self.temp+=1; return f"t{self.temp}"
    def new_label(self): self.label+=1; return f"L{self.label}"
    def expr(self,e):
        if isinstance(e,Literal): return e.value
        if isinstance(e,Attribute):
            t=self.new_temp(); self.emit('SENSOR_READ',e.base.identifier,e.name,t); return t
        if isinstance(e,Name): return e.identifier
        if isinstance(e,Unary):
            v=self.expr(e.operand); t=self.new_temp(); self.emit('UNARY',e.op,v,t); return t
        if isinstance(e,Binary):
            a=self.expr(e.left); b=self.expr(e.right); t=self.new_temp(); self.emit('BINARY',e.op,a,b,t); return t
    def compile(self,home):
        self.emit('HOME',home.name)
        self.statements(home.statements); return self.code
    def statements(self,items):
        for s in items:
            if isinstance(s,DeviceDecl): self.emit('DECLARE',s.name,s.device_type)
            elif isinstance(s,Action):
                if s.action.startswith('SET_'): self.emit(s.action,s.device,self.expr(s.value))
                else: self.emit(s.action,s.device,s.value)
            elif isinstance(s,When):
                cond=self.expr(s.condition); end=self.new_label(); self.emit('JUMP_IF_FALSE',cond,end); self.statements(s.body); self.emit('LABEL',end)
            elif isinstance(s,If):
                cond=self.expr(s.condition); els=self.new_label(); end=self.new_label(); self.emit('JUMP_IF_FALSE',cond,els); self.statements(s.then_body); self.emit('JUMP',end); self.emit('LABEL',els); self.statements(s.else_body); self.emit('LABEL',end)
            elif isinstance(s,At): self.emit('SCHEDULE',s.hour,s.minute); self.statements(s.body); self.emit('END_SCHEDULE')
