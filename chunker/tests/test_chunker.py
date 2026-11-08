from pathlib import Path

import pytest

from chunker.core import chunk_file, parse_size


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("1B", 1), ("1KB", 1000), ("1MB", 1_000_000), ("1GB", 1_000_000_000),
        ("1KiB", 1024), ("1MiB", 1024**2), ("1GiB", 1024**3),
        ("2.5MiB", 2_621_440),
    ],
)
def test_parse_size(value, expected):
    assert parse_size(value) == expected


def test_chunk_file_preserves_input_extension(tmp_path: Path):
    source = tmp_path / "sample.txt"
    source.write_bytes(bytes(range(256)) * 10)
    chunks = chunk_file(source, tmp_path / "chunks", 1000)
    assert [p.name for p in chunks] == ["chunk_000001.txt", "chunk_000002.txt", "chunk_000003.txt"]
    assert b"".join(p.read_bytes() for p in chunks) == source.read_bytes()


def test_chunk_file_custom_extension(tmp_path: Path):
    source = tmp_path / "sample.data"
    source.write_bytes(b"x" * 10)
    chunks = chunk_file(source, tmp_path / "chunks", 4, extension="md")
    assert [p.name for p in chunks] == ["chunk_000001.md", "chunk_000002.md", "chunk_000003.md"]


def test_chunk_file_without_extension(tmp_path: Path):
    source = tmp_path / "sample.txt"
    source.write_bytes(b"x" * 10)
    chunks = chunk_file(source, tmp_path / "chunks", 4, extension="none")
    assert [p.name for p in chunks] == ["chunk_000001", "chunk_000002", "chunk_000003"]


def test_delete_original(tmp_path: Path):
    source = tmp_path / "sample.bin"
    source.write_bytes(b"x" * 10)
    chunks = chunk_file(source, tmp_path / "out", 4, delete_original=True)
    assert [p.stat().st_size for p in chunks] == [4, 4, 2]
    assert not source.exists()


def test_empty_file(tmp_path: Path):
    source = tmp_path / "empty"
    source.write_bytes(b"")
    chunks = chunk_file(source, tmp_path / "out", 1024)
    assert chunks == []
    assert source.exists()
