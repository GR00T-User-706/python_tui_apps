from __future__ import annotations

import os
import subprocess
from pathlib import Path


class FileExecutor:
    """Explicit command/file execution service."""

    def execute(
        self,
        command: list[str],
        cwd: Path | str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        working_directory = None
        if cwd is not None:
            working_directory = str(Path(cwd).expanduser())

        return subprocess.run(
            command,
            cwd=working_directory,
            text=True,
            capture_output=True,
            check=False,
            env=os.environ.copy(),
        )
