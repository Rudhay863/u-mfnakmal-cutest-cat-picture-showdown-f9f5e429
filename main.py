"""Cutest Cat Picture Showdown entry.

Writes the bundled AI-generated kitten picture to /output/entry.png.

The image is shipped in this repository (assets/cat.png) and is copied
deterministically: no network access, no randomness, no generation at
runtime. main.py only validates the bundled image against the
competition gate (whole PNG, at most 1 MiB, at most 1024x1024 pixels)
and writes it to the required output path.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "assets", "cat.png")
OUTPUT = "/output/entry.png"

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def png_dimensions(path):
    """Return (width, height) of a PNG file, raising ValueError if invalid."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        print("missing bundled image: %s" % SOURCE, file=sys.stderr)
        return 1

    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print("image too large: %d bytes > %d" % (size, MAX_BYTES),
              file=sys.stderr)
        return 1

    width, height = png_dimensions(SOURCE)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print("image too big: %dx%d > %dx%d"
              % (width, height, MAX_DIMENSION, MAX_DIMENSION),
              file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)

    with open(OUTPUT, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (OUTPUT, width, height, size, digest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
