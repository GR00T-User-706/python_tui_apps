from dataclasses import dataclass
from enum import Enum
from typing import Optional


class CommandType(str, Enum):
	EXECUTABLE = "executable"
	BUILTIN = "builtin"
	FUNCTION = "function"
	ALIAS = "alias"
	KEYWORD = "keyword"
	UNKNOWN = "unknown"


@dataclass
class CommandInfo:
	name: str
	command_type: CommandType
	path: Optional[str] = None
	shell: Optional[str] = None
	description: Optional[str] = None
	source: Optional[str] = None
