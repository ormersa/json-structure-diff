"""Command line front end for the JSON structure differ."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence, TextIO

from diffcore import compare


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jsondiff",
        description="Print structural differences between two JSON documents.",
    )
    parser.add_argument("left", type=Path, help="baseline document")
    parser.add_argument("right", type=Path, help="document to compare against")
    parser.add_argument(
        "--ignore-keys",
        default="",
        help="comma separated keys skipped at every depth",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="output style (default: text)",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="suppress output but keep the exit code",
    )
    return parser


def parse_ignore(raw: str) -> list[str]:
    return [part.strip() for part in raw.split(",") if part.strip()]


def load(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def emit(diffs: Sequence[Any], style: str, stream: TextIO) -> None:
    if style == "json":
        json.dump([item.as_dict() for item in diffs], stream, indent=2, sort_keys=True)
        stream.write("\n")
        return
    for item in diffs:
        stream.write(item.render() + "\n")


def run(
    argv: Sequence[str] | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    out = stdout or sys.stdout
    err = stderr or sys.stderr
    args = build_parser().parse_args(argv)
    try:
        left = load(args.left)
        right = load(args.right)
    except OSError as exc:
        print(f"jsondiff: {exc}", file=err)
        return 2
    except json.JSONDecodeError as exc:
        print(f"jsondiff: invalid json: {exc}", file=err)
        return 2

    diffs = compare(left, right, parse_ignore(args.ignore_keys))
    if not args.quiet:
        emit(diffs, args.format, out)
    return 1 if diffs else 0


def main(argv: Sequence[str] | None = None) -> int:
    return run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
