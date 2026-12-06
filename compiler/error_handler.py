class CompileError(Exception):
    def __init__(self, message, line=1, column=1, phase="compiler"):
        self.message, self.line, self.column, self.phase = message, line, column, phase
        super().__init__(f"{phase} error at {line}:{column}: {message}")

class LexError(CompileError): pass
class ParseError(CompileError): pass
class SemanticError(CompileError): pass
