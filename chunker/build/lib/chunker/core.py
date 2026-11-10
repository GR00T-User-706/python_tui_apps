"""Streaming file chunking logic."""

from __future__ import annotations

import re
from pathlib import Path
from typing import BinaryIO

UNITS = {
    "b": 1,
    "kb": 1000,
    "mb": 1000**2,
    "gb": 1000**3,
    "kib": 1024,
    "mib": 1024**2,
    "gib": 1024**3,
}

_SIZE_RE = re.compile(r"^([0-9]+(?:\.[0-9]+)?)\s*([kmgt]?i?b)?$", re.IGNORECASE)


def parse_size(value: str) -> int:
    """Parse a byte size such as 4MB, 4MiB, or 500KB."""
    match = _SIZE_RE.fullmatch(value.strip())
    if not match:
        raise ValueError(f"invalid size: {value!r}")
    number = float(match.group(1))
    unit = (match.group(2) or "b").lower()
    multiplier = UNITS.get(unit)
    if multiplier is None:
        raise ValueError(f"unsupported size unit: {unit}")
    size = int(number * multiplier)
    if size < 1:
        raise ValueError("chunk size must be at least 1 byte")
    return size


def chunk_file(
    input_path: Path,
    output_dir: Path,
    chunk_size: int,
    *,
    output_name: str = "chunk",
    extension: str = "auto",
    delete_original: bool = False,
) -> list[Path]:
    """Split input_path into sequential chunk files using bounded memory."""
    if not input_path.is_file():
        raise FileNotFoundError(f"input file not found: {input_path}")

    suffix = _resolve_extension(input_path, extension)

    output_dir.mkdir(parents=True, exist_ok=True)
    chunks: list[Path] = []
    index = 1

    with input_path.open("rb") as source:
        while True:
            chunk_path = output_dir / f"{output_name}_{index:06d}{suffix}"
            written = _write_chunk(source, chunk_path, chunk_size)
            if written == 0:
                chunk_path.unlink(missing_ok=True)
                break
            chunks.append(chunk_path)
            index += 1

    if delete_original:
        input_path.unlink()

    return chunks


def _resolve_extension(input_path: Path, extension: str) -> str:
    if extension.lower() == "auto":
        return input_path.suffix
    if extension.lower() in {"none", "off"}:
        return ""
    if "/" in extension or "\\" in extension:
        raise ValueError("extension must not contain a path separator")
    return extension if extension.startswith(".") else f".{extension}"


def _write_chunk(source: BinaryIO, destination: Path, chunk_size: int) -> int:
    remaining = chunk_size
    total = 0

    with destination.open("wb") as target:
        while remaining:
            block = source.read(min(1024 * 1024, remaining))
            if not block:
                break
            target.write(block)
            total += len(block)
            remaining -= len(block)

    return total
