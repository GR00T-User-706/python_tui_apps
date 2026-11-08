"""Command-line interface for file-chunker."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import chunk_file, parse_size


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chunker",
        description="Split a file into sequential chunks without loading the whole file into memory.",
    )
    parser.add_argument("input", type=Path, help="input file to split")
    parser.add_argument(
        "-s", "--size", default="1MiB", metavar="SIZE",
        help="maximum size of each chunk (default: 1MiB; supports B, KB, MB, GB, KiB, MiB, GiB)",
    )
    parser.add_argument(
        "-o", "--output-dir", type=Path, default=None, metavar="DIR",
        help="directory for chunks (default: ./<input-name>/)",
    )
    parser.add_argument(
        "-n", "--name", default="chunk", metavar="NAME",
        help="chunk filename prefix (default: chunk)",
    )
    parser.add_argument(
        "-e", "--extension", default="auto", metavar="EXT",
        help="chunk extension: auto keeps the input extension, none removes it, or provide an extension such as txt/.md (default: auto)",
    )
    parser.add_argument(
        "--delete-original", action="store_true",
        help="delete the original file after all chunks are written successfully",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        chunk_size = parse_size(args.size)
        input_path = args.input.expanduser().resolve()
        output_dir = (
            Path.cwd() / input_path.stem
            if args.output_dir is None
            else args.output_dir.expanduser().resolve()
        )

        chunks = chunk_file(
            input_path,
            output_dir,
            chunk_size,
            output_name=args.name,
            extension=args.extension,
            delete_original=args.delete_original,
        )
        for path in chunks:
            print(path)
        return 0
    except (OSError, ValueError) as exc:
        print(f"chunker: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
