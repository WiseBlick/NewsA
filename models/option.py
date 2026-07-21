from dataclasses import dataclass


@dataclass(frozen=True)
class Option:
    code: str
    name: str
    blocked: bool = False