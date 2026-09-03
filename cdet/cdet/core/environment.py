import os
import platform
import shutil
from dataclasses import dataclass


@dataclass
class EnvironmentInfo:
	system: str
	release: str
	machine: str
	shell: str
	termux: bool
	path: str


def detect_environment() -> EnvironmentInfo:

	prefix = os.environ.get("PREFIX", "")

	termux = (
		prefix.startswith("/data/data/com.termux/")
		or shutil.which("termux-info") is not None
	)

	return EnvironmentInfo(
		system=platform.system(),
		release=platform.release(),
		machine=platform.machine(),
		shell=os.environ.get("SHELL", "unknown"),
		termux=termux,
		path=os.environ.get("PATH", ""),
	)
