from __future__ import annotations

import stat
from datetime import datetime
from pathlib import Path


class MetadataService:
    """Provides display-friendly metadata for filesystem entries."""

    def describe(self, path: Path | str) -> dict[str, str]:
        target = Path(path).expanduser()
        info = target.stat()

        if target.is_dir():
            entry_type = "Directory"
        elif target.is_file():
            entry_type = "File"
        elif target.is_symlink():
            entry_type = "Symlink"
        else:
            entry_type = "Other"

        return {
            "Name": target.name or str(target),
            "Type": entry_type,
            "Path": str(target),
            "Size": str(info.st_size),
            "Permissions": stat.filemode(info.st_mode),
            "Modified": datetime.fromtimestamp(info.st_mtime).isoformat(
                sep=" ",
                timespec="seconds",
            ),
        }
