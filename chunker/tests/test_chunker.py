from pathlib import Path

import pytest

from chunker.core import chunk_file, parse_size


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("1B", 1),
        ("1KB", 1000),
        ("1MB", 1_000_000),
        ("1GB", 1_000_000_000),
        ("1KiB", 1024),
        ("1MiB", 1024**2),
        ("1GiB", 1024**3),
        ("2.5MiB", 2_621_440),
    ],
)
def test_parse_size(value, expected):
    assert parse_size(value) == expected


def test_chunk_file_streams_and_preserves_original(tmp_path: Path):
    source = tmp_path / "sample.bin"
    source.write_bytes(bytes(range(256)) * 10)

    output = tmp_path / "chunks"
    chunks = chunk_file(source, output, 1000)

    assert len(chunks) == 3
    assert [p.stat().st_size for p in chunks] == [1000, 1000, 560]
    assert b"".join(p.read_bytes() for p in chunks) == source.read_bytes()
    assert source.exists()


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
