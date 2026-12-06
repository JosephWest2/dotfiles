#!/usr/bin/env python3
"""Convert fish's command history to zsh's, so history search and
autosuggestions keep working after switching shells. One-off, run by hand:

    python3 setup/fish-history-to-zsh.py

It refuses to touch an existing zsh history file; move that aside first and
concatenate the two afterwards (zsh reads entries in file order).
"""

import argparse
import os
from pathlib import Path
import sys


def fish_entries(raw):
    """Yield (timestamp, command) from fish_history's YAML-like records."""
    command, when = None, 0
    for line in raw.split(b"\n"):
        if line.startswith(b"- cmd: "):
            if command is not None:
                yield when, command
            command, when = unescape(line[len(b"- cmd: "):]), 0
        elif line.startswith(b"  when: ") and command is not None:
            try:
                when = int(line[len(b"  when: "):])
            except ValueError:
                pass
    if command is not None:
        yield when, command


def unescape(text):
    """fish stores a newline as \\n and a backslash as \\\\."""
    out = bytearray()
    i = 0
    while i < len(text):
        if text[i:i + 1] == b"\\" and i + 1 < len(text):
            following = text[i + 1:i + 2]
            out += b"\n" if following == b"n" else following if following == b"\\" else b"\\" + following
            i += 2
        else:
            out += text[i:i + 1]
            i += 1
    return bytes(out)


def metafy(text):
    """zsh keeps bytes 0x83-0xa2 (its internal tokens) as 0x83 then byte^0x20."""
    out = bytearray()
    for byte in text:
        if 0x83 <= byte <= 0xA2:
            out += bytes((0x83, byte ^ 0x20))
        else:
            out.append(byte)
    return bytes(out)


def zsh_line(when, command):
    # Extended-history format; a newline inside a command is written as
    # backslash-newline.
    return b": %d:0;%s\n" % (when, metafy(command.replace(b"\n", b"\\\n")))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    parser.add_argument("--fish", type=Path, default=data_home / "fish/fish_history")
    parser.add_argument("--zsh", type=Path, default=Path.home() / ".zsh_history")
    args = parser.parse_args()
    if args.zsh.exists():
        print(f"{args.zsh} already exists; move it aside first.", file=sys.stderr)
        return 1
    entries = list(fish_entries(args.fish.read_bytes()))
    descriptor = os.open(args.zsh, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as output:
        for when, command in entries:
            output.write(zsh_line(when, command))
    print(f"Wrote {len(entries)} commands to {args.zsh}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
