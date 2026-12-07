#!/usr/bin/env python3
"""One Line, One Excuse.

Writes a single funny sentence excusing another delay at a game studio
to /output/entry.txt (or the path given as the first argument).

The entry must be UTF-8 text of 1 to 200 characters, a single line, and
nothing else: no setup, no lists, no multiparagraph bits.
"""

import os
import sys
import tempfile
from pathlib import Path

EXCUSE = (
    "We're delaying the game again because the final boss has unionised "
    "the other bosses, and under the new contract they're entitled to a "
    "lunch break every time you die."
)

MAX_CHARS = 200


def validate(line: str) -> str:
    """Return the entry line, or raise ValueError if it breaks the gate."""
    line = line.strip()
    if not line:
        raise ValueError("excuse is empty or only whitespace")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"excuse is {len(line)} chars, over the {MAX_CHARS} limit")
    if "\n" in line or "\r" in line:
        raise ValueError("excuse must be a single line")
    if "  " in line:
        raise ValueError("excuse has a double space; keep it one clean sentence")
    return line


def write_entry(out_path: Path, line: str) -> None:
    """Write the line atomically, then re-read it to verify the write."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=out_path.parent, prefix=".entry-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(line + "\n")
        os.replace(tmp_name, out_path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    written = out_path.read_text(encoding="utf-8").strip()
    if written != line:
        raise ValueError("round-trip check failed: file differs from the line")


def main() -> int:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/output/entry.txt")
    try:
        line = validate(EXCUSE)
        write_entry(out_path, line)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(line)} chars to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
