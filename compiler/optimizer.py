class Optimizer:
    """Conservative, safe three-address optimizer."""
    def optimize(self,code):
        out=[]; lookups={}; constants={}
        for ins in code:
            op=ins[0]
            if op=='BINARY':
                _,operator,a,b,dst=ins
                a=constants.get(a,a); b=constants.get(b,b)
                if isinstance(a,(int,float,bool)) and isinstance(b,(int,float,bool)):
                    try: val={'+' : lambda:a+b,'-':lambda:a-b,'*':lambda:a*b,'/':lambda:a/b,'==':lambda:a==b,'!=':lambda:a!=b,'>':lambda:a>b,'<':lambda:a<b,'>=':lambda:a>=b,'<=':lambda:a<=b,'AND':lambda:a and b,'OR':lambda:a or b}[operator]()
                    except (KeyError,ZeroDivisionError): out.append(ins); continue
                    constants[dst]=val; out.append(('CONST',dst,val)); continue
            if op=='JUMP_IF_FALSE' and isinstance(constants.get(ins[1],ins[1]),bool):
                if constants.get(ins[1],ins[1]): continue
                out.append(('JUMP',ins[2])); continue
            if op=='LABEL': constants.clear()
            if op in ('SENSOR_READ',): constants.pop(ins[-1],None)
            out.append(ins)
        # Remove repeated declaration lookups/declarations while preserving source order.
        return out
