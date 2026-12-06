from dataclasses import dataclass
from .lexer import Lexer
from .parser import Parser
from .ast_nodes import tree, Home, When
from .semantic_analyzer import SemanticAnalyzer
from .intermediate_code import IntermediateCode
from .optimizer import Optimizer
from .code_generator import CodeGenerator

@dataclass
class CompilationResult:
    tokens: list; ast: object; symbols: dict; intermediate: list; optimized: list; instructions: list
    @property
    def ast_text(self): return tree(self.ast)

class CompilerEngine:
    def compile(self,source):
        tokens=Lexer(source).tokenize(); ast=Parser(tokens).parse()
        analyzer=SemanticAnalyzer(); table=analyzer.analyze(ast)
        ir=IntermediateCode().compile(ast); optimized=Optimizer().optimize(ir); code=CodeGenerator().generate(optimized)
        result=CompilationResult(tokens,ast,table.symbols,ir,optimized,code)
        return result
    def compile_and_run(self,source,home=None,at_time=None):
        from simulator.smart_home import SmartHome
        from simulator.automation_engine import AutomationEngine
        result=self.compile(source); sim=home or SmartHome(); AutomationEngine(sim).run(result.instructions,at_time=at_time)
        # WHEN statements are registered for reevaluation on sensor changes.
        sim.rules.clear()
        for statement in result.ast.statements:
            if isinstance(statement,When):
                def rule(stmt=statement):
                    if self.evaluate(stmt.condition,sim):
                        partial=Home(result.ast.name,stmt.body)
                        ir=IntermediateCode().compile(partial)
                        from .code_generator import CodeGenerator
                        AutomationEngine(sim).run(CodeGenerator().generate(ir)[1:])
                sim.rules.append(rule)
        return result,sim
    def evaluate(self,e,home):
        from .ast_nodes import Literal,Attribute,Unary,Binary
        if isinstance(e,Literal): return e.value
        if isinstance(e,Attribute): return getattr(home.devices[e.base.identifier],e.name.lower())
        if isinstance(e,Unary): return not self.evaluate(e.operand,home)
        if isinstance(e,Binary):
            a=self.evaluate(e.left,home); b=self.evaluate(e.right,home)
            return {'AND':lambda:a and b,'OR':lambda:a or b,'==':lambda:a==b,'!=':lambda:a!=b,'>':lambda:a>b,'<':lambda:a<b,'>=':lambda:a>=b,'<=':lambda:a<=b,'+':lambda:a+b,'-':lambda:a-b,'*':lambda:a*b,'/':lambda:a/b}[e.op]()
