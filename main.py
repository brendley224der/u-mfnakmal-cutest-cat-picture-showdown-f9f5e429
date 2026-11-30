"""Cutest Cat Picture Showdown entry.

Writes the AI-generated cat picture shipped with this repository
(kitten.png) to /output/entry.png, where the sealed scorer reads it.

Pure Python standard library only: no third-party packages, no network.
The picture is a single 960x960 PNG, 1,004,603 bytes -- inside the
gate's limits (a whole PNG or JPEG, at most 1 MiB, at most 1024x1024).
"""

import os
import shutil
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "kitten.png")
DEST_DIR = "/output"
DEST = os.path.join(DEST_DIR, "entry.png")

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def png_dimensions(path):
    """Return (width, height) of a PNG file, verifying its signature,
    the IHDR chunk length, and the IHDR chunk's CRC."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: bad signature")
    length = struct.unpack(">I", header[8:12])[0]
    if length != 13:
        raise ValueError("not a PNG file: IHDR chunk length is %d, not 13"
                         % length)
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: missing IHDR chunk")
    stored_crc = struct.unpack(">I", header[29:33])[0]
    actual_crc = zlib.crc32(header[12:29]) & 0xFFFFFFFF
    if actual_crc != stored_crc:
        raise ValueError("not a PNG file: IHDR chunk CRC mismatch")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        print("error: kitten.png not found next to main.py", file=sys.stderr)
        return 1

    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print("error: kitten.png is %d bytes, over the 1 MiB gate" % size,
              file=sys.stderr)
        return 1

    width, height = png_dimensions(SOURCE)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print("error: kitten.png is %dx%d, over the 1024x1024 gate"
              % (width, height), file=sys.stderr)
        return 1

    os.makedirs(DEST_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)

    written = os.path.getsize(DEST)
    print("wrote %s (%dx%d PNG, %d bytes)" % (DEST, width, height, written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
