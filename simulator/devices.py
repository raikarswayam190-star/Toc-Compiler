from dataclasses import dataclass

@dataclass
class Device:
    name: str
    kind: str
    on: bool = False
    brightness: int = 100
    speed: int = 1
    locked: bool = False
    temperature: float = 22.0
    motion: bool = False
    def as_dict(self): return dict(self.__dict__)
