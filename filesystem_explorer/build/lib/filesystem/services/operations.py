from __future__ import annotations

import shutil
from pathlib import Path


class FileOperations:
    """Filesystem mutation operations."""

    def create_file(self, path: Path | str) -> Path:
        target = Path(path).expanduser()
        target.touch(exist_ok=False)
        return target

    def create_directory(self, path: Path | str) -> Path:
        target = Path(path).expanduser()
        target.mkdir(parents=False, exist_ok=False)
        return target

    def copy(self, source: Path | str, destination: Path | str) -> Path:
        source_path = Path(source).expanduser()
        destination_path = Path(destination).expanduser()

        if source_path.is_dir():
            return Path(shutil.copytree(source_path, destination_path))
        return Path(shutil.copy2(source_path, destination_path))

    def move(self, source: Path | str, destination: Path | str) -> Path:
        return Path(
            shutil.move(
                str(Path(source).expanduser()),
                str(Path(destination).expanduser()),
            )
        )

    def rename(self, source: Path | str, destination: Path | str) -> Path:
        return Path(source).expanduser().rename(Path(destination).expanduser())

    def delete(self, path: Path | str) -> None:
        target = Path(path).expanduser()

        if target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        else:
            target.unlink()
