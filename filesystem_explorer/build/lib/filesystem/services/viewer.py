from __future__ import annotations

from pathlib import Path


class FileViewer:
    """Reads files for display. Binary data is not decoded as text."""

    def read_text(self, path: Path | str, encoding: str = "utf-8") -> str:
        file_path = Path(path).expanduser()

        with file_path.open("r", encoding=encoding) as handle:
            return handle.read()

    def read_preview(
        self,
        path: Path | str,
        max_bytes: int = 64 * 1024,
        encoding: str = "utf-8",
    ) -> str:
        file_path = Path(path).expanduser()

        with file_path.open("rb") as handle:
            data = handle.read(max_bytes)

        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            return "[Binary file or non-UTF-8 content]"
