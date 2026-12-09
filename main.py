#!/usr/bin/env python3
"""One-Sentence Debugging Rule — make.fun entry.

Writes a single paste-ready debugging rule to /output/entry.txt.

The rule targets the silent-success failure mode: a step reports success
while nothing actually changed, and the developer debugs the code for
hours when the real fault is the unverified claim. The rule closes that
loop by naming the exact check — the log line, the row, the file — and
what to do before touching any code.

Standard library only. Deterministic. No network, no secrets, no input.
"""

import os
import sys

# The entry: one debugging rule, paste-ready into a runbook or CLAUDE.md.
LINE = (
    "When a step reports success but nothing changed, stop and verify "
    "what it claims it did \u2014 the log line, the row, the file \u2014 "
    "before changing any code."
)


def candidate_paths():
    """Output locations, in preference order."""
    paths = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        paths.append(os.path.join(env_dir, "entry.txt"))
    paths.append("/output/entry.txt")
    paths.append(os.path.join(os.getcwd(), "out", "entry.txt"))
    return paths


def check_entry():
    """Validate the entry line against the gate without writing any file.

    Gate: 1-200 chars, single line, valid UTF-8. Exit 0 on pass,
    non-zero with a stderr message on fail.
    """
    line = LINE.strip()
    if not (1 <= len(line) <= 200):
        print(f"entry line is {len(line)} chars, must be 1-200", file=sys.stderr)
        return 1
    if "\n" in line or "\r" in line:
        print("entry line must be a single line", file=sys.stderr)
        return 1
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        print(f"entry line is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    print(
        f"gate ok: {len(line)} chars, single line, valid UTF-8 "
        f"(1-200 chars, single line, valid UTF-8)"
    )
    return 0


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv == ["--check"]:
        return check_entry()
    line = LINE.strip()
    if not (1 <= len(line) <= 200):
        print(f"entry line is {len(line)} chars, must be 1-200", file=sys.stderr)
        return 1
    if "\n" in line or "\r" in line:
        print("entry line must be a single line", file=sys.stderr)
        return 1

    data = (line + "\n").encode("utf-8")
    last_error = None
    for path in candidate_paths():
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            # Read back what was written: a silent partial write must not
            # pass as a valid entry.
            with open(path, "rb") as f:
                written = f.read().decode("utf-8").rstrip("\n")
            if written != line:
                print(f"read-back mismatch at {path}", file=sys.stderr)
                return 1
            print(f"wrote {len(line)} chars to {path} (read-back verified)")
            return 0
        except (OSError, UnicodeDecodeError) as exc:
            last_error = exc
    print(f"could not write entry.txt: {last_error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
