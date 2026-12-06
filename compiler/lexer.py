from .tokens import Token, KEYWORDS
from .error_handler import LexError

class Lexer:
    def __init__(self, source): self.source=source; self.i=0; self.line=1; self.col=1; self.tokens=[]
    def advance(self):
        c=self.source[self.i]; self.i+=1
        if c=='\n': self.line+=1; self.col=1
        else: self.col+=1
        return c
    def tokenize(self):
        s=self.source
        while self.i<len(s):
            c=s[self.i]
            if c.isspace(): self.advance(); continue
            if c=='/' and s[self.i:self.i+2]=='//':
                while self.i<len(s) and self.advance()!='\n': pass
                continue
            if c=='#':
                while self.i<len(s) and self.advance()!='\n': pass
                continue
            line,col=self.line,self.col
            if c.isalpha() or c=='_':
                start=self.i
                while self.i<len(s) and (s[self.i].isalnum() or s[self.i]=='_'): self.advance()
                val=s[start:self.i]; upper=val.upper()
                self.tokens.append(Token(KEYWORDS.get(upper,'IDENT'), upper if upper in KEYWORDS else val,line,col)); continue
            if c.isdigit():
                start=self.i
                while self.i<len(s) and s[self.i].isdigit(): self.advance()
                if self.i<len(s) and s[self.i]=='.' and self.i+1<len(s) and s[self.i+1].isdigit():
                    self.advance()
                    while self.i<len(s) and s[self.i].isdigit(): self.advance()
                value=s[start:self.i]; self.tokens.append(Token('NUMBER',float(value) if '.' in value else int(value),line,col)); continue
            pair=s[self.i:self.i+2]
            if pair in ('==','!=','<=','>='):
                self.advance(); self.advance(); self.tokens.append(Token('OP',pair,line,col)); continue
            if c in '<>+-*/': self.advance(); self.tokens.append(Token('OP',c,line,col)); continue
            if c in '{}():;.,': self.advance(); self.tokens.append(Token(c,c,line,col)); continue
            raise LexError(f"Unexpected character {c!r}",line,col,'lexer')
        self.tokens.append(Token('EOF',None,self.line,self.col)); return self.tokens
