from dataclasses import dataclass
from typing import Optional


@dataclass
class CommandResult:
    command: str
    arguments: list[str]
    stdout: str
    stderr: str
    return_code: int


@dataclass
class CommandInfo:
    name: str
    path: str
    help_text: Optional[str] = None
