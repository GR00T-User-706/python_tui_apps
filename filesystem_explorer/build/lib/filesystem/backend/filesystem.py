from __future__ import annotations

import os
from pathlib import Path
from dataclasses import dataclass
from typing import Iterable


@dataclass(slots=True)
class FilesystemEntry:
    path: Path
    name: str
    is_dir: bool
    is_file: bool
    is_symlink: bool


class FilesystemBackend:
    """Low-level filesystem access used by the explorer."""

    def list_directory(self, path: Path | str) -> list[FilesystemEntry]:
        directory = Path(path).expanduser()

        entries: list[FilesystemEntry] = []

        try:
            with os.scandir(directory) as iterator:
                for entry in iterator:
                    entry_path = Path(entry.path)
                    try:
                        is_dir = entry.is_dir(follow_symlinks=False)
                        is_file = entry.is_file(follow_symlinks=False)
                        is_symlink = entry.is_symlink()
                    except OSError:
                        is_dir = False
                        is_file = False
                        is_symlink = True

                    entries.append(
                        FilesystemEntry(
                            path=entry_path,
                            name=entry.name,
                            is_dir=is_dir,
                            is_file=is_file,
                            is_symlink=is_symlink,
                        )
                    )
        except OSError:
            return []

        entries.sort(key=lambda item: (not item.is_dir, item.name.lower()))
        return entries

    def exists(self, path: Path | str) -> bool:
        return Path(path).expanduser().exists()

    def is_directory(self, path: Path | str) -> bool:
        return Path(path).expanduser().is_dir()

    def is_file(self, path: Path | str) -> bool:
        return Path(path).expanduser().is_file()

    def stat(self, path: Path | str):
        return Path(path).expanduser().stat()

    def resolve(self, path: Path | str) -> Path:
        return Path(path).expanduser().resolve(strict=False)
