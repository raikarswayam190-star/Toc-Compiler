from dataclasses import dataclass

@dataclass(frozen=True)
class Token:
    kind: str
    value: object
    line: int
    column: int
    def __repr__(self): return f"{self.kind}({self.value!r})@{self.line}:{self.column}"

KEYWORDS = {x: x for x in "HOME DEVICE LIGHT FAN DOOR SENSOR TURN ON OFF LOCK UNLOCK SET SPEED BRIGHTNESS WHEN IF ELSE AT TRUE FALSE AND OR NOT".split()}
