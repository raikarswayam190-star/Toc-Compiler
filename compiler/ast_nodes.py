from dataclasses import dataclass, field
from typing import Any

@dataclass
class Expr: pass
@dataclass
class Literal(Expr): value: Any
@dataclass
class Name(Expr): identifier: str
@dataclass
class Attribute(Expr): base: Expr; name: str
@dataclass
class Unary(Expr): op: str; operand: Expr
@dataclass
class Binary(Expr): left: Expr; op: str; right: Expr
@dataclass
class Statement: line: int = 1; column: int = 1
@dataclass
class DeviceDecl(Statement): name: str = ""; device_type: str = ""
@dataclass
class Action(Statement): action: str = ""; device: str = ""; value: Any = None
@dataclass
class When(Statement): condition: Expr = None; body: list = field(default_factory=list)
@dataclass
class If(Statement): condition: Expr = None; then_body: list = field(default_factory=list); else_body: list = field(default_factory=list)
@dataclass
class At(Statement): hour: int = 0; minute: int = 0; body: list = field(default_factory=list)
@dataclass
class Home: name: str; statements: list

def tree(node, depth=0):
    pad = "  "*depth
    if isinstance(node, Home): return pad+f"Home({node.name})\n"+"\n".join(tree(s,depth+1) for s in node.statements)
    if isinstance(node, DeviceDecl): return pad+f"Device({node.name}: {node.device_type})"
    if isinstance(node, Action): return pad+f"Action({node.action} {node.device} {node.value or ''})"
    if isinstance(node, When): return pad+f"When({node.condition})\n"+"\n".join(tree(s,depth+1) for s in node.body)
    if isinstance(node, If): return pad+f"If({node.condition})\n"+"\n".join(tree(s,depth+1) for s in node.then_body+node.else_body)
    if isinstance(node, At): return pad+f"At({node.hour:02}:{node.minute:02})\n"+"\n".join(tree(s,depth+1) for s in node.body)
    return pad+repr(node)
