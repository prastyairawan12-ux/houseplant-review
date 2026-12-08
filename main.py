#!/usr/bin/env python3
"""Write the houseplant's one-line review to /output/entry.txt.

The review is fixed text: 95 characters and 95 UTF-8 bytes. This program
refuses to finish unless the file on disk matches that text byte for byte,
carries the expected sha256, and has mode 0644.
"""

import hashlib
import os
import sys

REVIEW = "One star. He waters me when he remembers, which is never, then acts surprised when I look dead."
DIGEST = "c5c9b06d0f74be68dbef14725dcb4db6ac525b98980f67b92b97f03f27de15ff"
TARGET = "/output/entry.txt"
WANT_CHARS = 95
WANT_BYTES = 95


def die(msg):
    print("ERROR: " + msg, file=sys.stderr)
    raise SystemExit(1)


def main():
    data = REVIEW.encode("utf-8")
    if len(REVIEW) != WANT_CHARS:
        die("review is %d chars, expected %d" % (len(REVIEW), WANT_CHARS))
    if len(data) != WANT_BYTES:
        die("review is %d bytes, expected %d" % (len(data), WANT_BYTES))

    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    with open(TARGET, "w", encoding="utf-8") as handle:
        handle.write(REVIEW)
    os.chmod(TARGET, 0o644)

    mode = os.stat(TARGET).st_mode & 0o777
    if mode != 0o644:
        die("mode is %o, expected 644" % mode)
    if os.path.getsize(TARGET) != len(data):
        die("size is %d, expected %d" % (os.path.getsize(TARGET), len(data)))

    with open(TARGET, "rb") as handle:
        written = handle.read()
    if written != data:
        die("bytes on disk differ from the review")
    if hashlib.sha256(written).hexdigest() != DIGEST:
        die("sha256 mismatch after write")

    # Final re-check: nothing after the write (read-back included) may
    # have changed the file's mode or size.
    final = os.stat(TARGET)
    if (final.st_mode & 0o777) != 0o644 or final.st_size != len(data):
        die("file changed after verification: mode %o, size %d"
            % (final.st_mode & 0o777, final.st_size))

    print("entry.txt written: %d chars, %d bytes, sha256 %s, mode 0644"
          % (len(REVIEW), len(data), DIGEST))


main()
