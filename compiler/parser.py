from .ast_nodes import *
from .error_handler import ParseError

class Parser:
    def __init__(self,tokens): self.ts=tokens; self.i=0
    @property
    def t(self): return self.ts[self.i]
    def take(self,kind=None):
        t=self.t
        if kind and t.kind!=kind: raise ParseError(f"Expected {kind}, found {t.kind}",t.line,t.column,'parser')
        self.i+=1; return t
    def accept(self,k):
        if self.t.kind==k: return self.take()
        return None
    def parse(self):
        self.take('HOME'); name=self.take('IDENT').value; self.take('{'); body=self.block(); self.take('EOF'); return Home(name,body)
    def block(self):
        out=[]
        while self.t.kind not in ('}','EOF'): out.append(self.statement())
        self.take('}'); return out
    def statement(self):
        t=self.t
        if self.accept('DEVICE'):
            n=self.take('IDENT'); self.take(':'); typ=self.take()
            if typ.kind not in ('LIGHT','FAN','DOOR','SENSOR'): raise ParseError('Expected device type LIGHT, FAN, DOOR, or SENSOR',typ.line,typ.column,'parser')
            self.take(';'); return DeviceDecl(t.line,t.column,n.value,typ.kind)
        if self.accept('TURN'):
            d=self.take('IDENT'); state=self.take()
            if state.kind not in ('ON','OFF'): raise ParseError('Expected ON or OFF',state.line,state.column,'parser')
            self.take(';'); return Action(t.line,t.column,'TURN',d.value,state.kind)
        if self.accept('LOCK') or self.accept('UNLOCK'):
            verb=self.ts[self.i-1]; d=self.take('IDENT'); self.take(';'); return Action(t.line,t.column,verb.kind,d.value)
        if self.accept('SET'):
            d=self.take('IDENT'); prop=self.take()
            if prop.kind not in ('SPEED','BRIGHTNESS'): raise ParseError('Expected SPEED or BRIGHTNESS',prop.line,prop.column,'parser')
            val=self.expression(); self.take(';'); return Action(t.line,t.column,'SET_'+prop.kind,d.value,val)
        if self.accept('WHEN'):
            cond=self.expression(); self.take('{'); return When(t.line,t.column,cond,self.block())
        if self.accept('IF'):
            cond=self.expression(); self.take('{'); yes=self.block(); no=[]
            if self.accept('ELSE'): self.take('{'); no=self.block()
            return If(t.line,t.column,cond,yes,no)
        if self.accept('AT'):
            h=self.take('NUMBER'); self.take(':'); m=self.take('NUMBER'); self.take('{'); return At(t.line,t.column,int(h.value),int(m.value),self.block())
        raise ParseError(f"Unexpected token {t.kind}",t.line,t.column,'parser')
    def expression(self,minp=0):
        t=self.take()
        if t.kind=='NOT' or (t.kind=='OP' and t.value=='-'): left=Unary(t.kind if t.kind=='NOT' else '-',self.expression(6))
        elif t.kind=='(': left=self.expression(); self.take(')')
        elif t.kind=='NUMBER': left=Literal(t.value)
        elif t.kind in ('TRUE','FALSE'): left=Literal(t.kind=='TRUE')
        elif t.kind=='IDENT':
            left=Name(t.value)
            while self.accept('.'): left=Attribute(left,self.take('IDENT').value)
        else: raise ParseError('Expected expression',t.line,t.column,'parser')
        prec={'OR':1,'AND':2,'==':3,'!=':3,'<':3,'>':3,'<=':3,'>=':3,'+':4,'-':4,'*':5,'/':5}
        while True:
            op=self.t.value if self.t.kind=='OP' else self.t.kind; p=prec.get(op,-1)
            if p<minp: break
            self.take(); left=Binary(left,op,self.expression(p+1))
        return left
