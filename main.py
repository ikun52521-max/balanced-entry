#!/usr/bin/env python3
"""Balanced brackets checker for make.fun.

Reads the single file in /input and writes one verdict per line to the
matching file in /output: "true" when the line's brackets (), [] and {}
are balanced and properly nested, otherwise "false". Every other
character is ignored.

The scan works on raw bytes. The six bracket characters are ASCII, and
no byte of a multi-byte UTF-8 sequence ever equals an ASCII byte, so
scanning bytes counts exactly the bracket characters of the decoded
text, whatever other scripts, emoji, BOMs or NULs the line holds.
Lines end at LF and nowhere else: splitting on b"\\n" keeps empty
lines (including a trailing empty line, which ends the file with two
LFs) and never breaks a line at a vertical tab, form feed or Unicode
line separator.
"""

import os
import sys

# Closing byte -> the opening byte it must match.
MATCH = {41: 40, 93: 91, 125: 123}  # ) -> (, ] -> [, } -> {
OPENERS = frozenset((40, 91, 123))  # ( [ {


def line_is_balanced(line: bytes) -> bool:
    """True when every bracket in the line closes in reverse order."""
    stack = bytearray()
    push = stack.append
    pop = stack.pop
    match_get = MATCH.get
    for byte in line:
        if byte in OPENERS:
            push(byte)
            continue
        opener = match_get(byte)
        if opener is not None and (not stack or pop() != opener):
            return False
    return not stack


def verdicts(data: bytes) -> bytes:
    """One b"true\\n" / b"false\\n" per LF-terminated line of data."""
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        # The file ends with an LF; the empty piece after it is not a
        # line. (A trailing empty line ends with two LFs, so its empty
        # piece survives this trim.)
        lines.pop()
    out = []
    append = out.append
    for line in lines:
        append(b"true\n" if line_is_balanced(line) else b"false\n")
    return b"".join(out)


def main() -> int:
    # The brief puts exactly one <id>.in file in /input.
    names = [n for n in os.listdir("/input") if n.endswith(".in")]
    name = names[0] if names else os.listdir("/input")[0]
    with open(os.path.join("/input", name), "rb") as handle:
        data = handle.read()
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", stem + ".out"), "wb") as handle:
        handle.write(verdicts(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
