class CodeGenerator:
    """Produces a structured instruction stream; never evaluates source text."""
    def generate(self,ir):
        return [{'op':row[0], 'args':list(row[1:])} for row in ir]
