#!/usr/bin/env python3
"""Regenerate the embedded doctrine cascade in every output-style.

Each output-style is a persona preamble followed by a byte-identical copy of
`system-prompt-baseline.md`. The Claude Code loader does not resolve references, so the
copy cannot be replaced by a pointer -- it has to be embedded, and therefore generated.

The cascade starts at the file's SECOND `<role>` line: the first opens the persona voice,
the second opens the canonical charter.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CANONICAL = REPO_ROOT / "system-prompt-baseline.md"
STYLES_DIR = REPO_ROOT / "plugins" / "dstack-core" / "output-styles"
ROLE_LINE = b"<role>"


class CascadeError(Exception):
    pass


def read_utf8(path: Path) -> bytes:
    data = path.read_bytes()
    data.decode("utf-8")
    return data


def split_preamble(path: Path, data: bytes) -> bytes:
    lines = data.splitlines(keepends=True)
    roles = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == ROLE_LINE]
    if len(roles) < 2:
        raise CascadeError(
            f"{path.relative_to(REPO_ROOT)}: found {len(roles)} '<role>' line(s), "
            "need at least 2 (persona voice, then canonical charter)"
        )
    return b"".join(lines[: roles[1]])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="report drift and exit non-zero instead of rewriting",
    )
    parser.add_argument(
        "files",
        nargs="*",
        type=Path,
        help="style files to process (default: every output-styles/*.md)",
    )
    args = parser.parse_args()

    drifted: dict[Path, bytes] = {}
    try:
        canonical = read_utf8(CANONICAL)
        if not canonical or canonical.splitlines()[0] != ROLE_LINE:
            raise CascadeError(f"{CANONICAL}: expected an opening <role> line")
        for target in args.files or sorted(STYLES_DIR.glob("*.md")):
            path = target.resolve()
            if path.parent != STYLES_DIR:
                continue
            current = read_utf8(path)
            expected = split_preamble(path, current) + canonical
            if current != expected:
                drifted[path] = expected

        if not args.check:
            for path, expected in drifted.items():
                path.write_bytes(expected)
                print(f"synced {path.relative_to(REPO_ROOT)}")
    except (CascadeError, OSError, UnicodeDecodeError, RuntimeError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    if not drifted:
        return 0
    if args.check:
        print(
            "error: output-style cascade drifted from system-prompt-baseline.md:",
            file=sys.stderr,
        )
        for path in drifted:
            print(f"  {path.relative_to(REPO_ROOT)}", file=sys.stderr)
        print("run scripts/sync-baseline.py to fix", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
