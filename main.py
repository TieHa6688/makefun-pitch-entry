#!/usr/bin/env python3
"""Write a single make.fun pitch entry to /output/entry.txt.

The entry is one English sentence, 1-140 characters, written as a single
UTF-8 line. By default it lands in /output/entry.txt, the absolute path the
platform expects; set ENTRY_OUTPUT to redirect it for local testing.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

PITCH = (
    "Tidewright: fold the sea like paper and steer lost ships home "
    "before the storm wakes."
)
MIN_CHARS = 1
MAX_CHARS = 140
DEFAULT_OUTPUT = Path("/output/entry.txt")


def normalize(pitch: str) -> str:
    """Collapse the pitch to one trimmed line and check the length rule."""
    entry = " ".join(pitch.split())
    if len(entry) < MIN_CHARS:
        raise ValueError("pitch is empty")
    if len(entry) > MAX_CHARS:
        raise ValueError(
            "pitch is %d characters, the limit is %d" % (len(entry), MAX_CHARS)
        )
    return entry


def resolve_output(argv: list[str]) -> Path:
    """CLI argument, then ENTRY_OUTPUT, then DEFAULT_OUTPUT."""
    if len(argv) > 1:
        return Path(argv[1])
    raw = os.environ.get("ENTRY_OUTPUT", "").strip()
    if raw:
        return Path(os.path.expandvars(os.path.expanduser(raw)))
    return DEFAULT_OUTPUT


def write_entry(path: Path, entry: str) -> Path:
    """Create the parent directories, then write the entry as UTF-8."""
    # A rooted path such as /output/entry.txt is passed through untouched: on
    # Linux it is absolute, and on Windows it means the current drive's root.
    if not path.is_absolute() and not path.anchor:
        path = Path.cwd() / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(entry, encoding="utf-8", newline="\n")
    return path


def verify(path: Path, entry: str) -> str:
    """Read the file back and confirm it holds exactly one short line."""
    written = path.read_bytes().decode("utf-8")
    if written != entry:
        raise ValueError("file content does not match the pitch")
    if "\n" in written or "\r" in written:
        raise ValueError("file content is not a single line")
    if not MIN_CHARS <= len(written) <= MAX_CHARS:
        raise ValueError("file content is outside %d-%d characters" % (MIN_CHARS, MAX_CHARS))
    return written


def main(argv: list[str]) -> int:
    entry = normalize(PITCH)
    path = write_entry(resolve_output(argv), entry)
    written = verify(path, entry)
    print("file: %s" % path)
    print("chars: %d" % len(written))
    print("entry: %s" % written)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
