"""Tiny Robot Coffee Buddy Art Jam entry.

Ships the winning artwork (a tiny robot buddy hugging a cup of coffee)
as entry.png next to this script. At run time the PNG is validated and
then copied, byte for byte, to /output/entry.png. Deterministic: the
same bytes are written on every run.
"""

import os
import struct

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_SIZE = 1024 * 1024  # 1 MiB
EXPECTED_SIZE = (1024, 1024)
# Layout of a PNG header: 8-byte signature, then the IHDR chunk made of
# a 4-byte length, the 4-byte type "IHDR", then width and height as
# big-endian uint32s. So width sits at offset 16, height at offset 20.
IHDR_TYPE = b"IHDR"
WIDTH_OFFSET = 16
HEIGHT_OFFSET = 20
HEADER_BYTES = 24

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")


def load_artwork():
    """Read entry.png and validate it before it is shipped.

    Checks, in order: the file fits the 1 MiB budget, it starts with
    the PNG signature, its first chunk really is the IHDR, and the
    IHDR dimensions are exactly the expected 1024x1024.
    """
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_SIZE:
        raise ValueError(
            "entry.png is %d bytes, over the 1 MiB limit" % len(data)
        )
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    if len(data) < HEADER_BYTES or data[12:16] != IHDR_TYPE:
        raise ValueError("entry.png is truncated or its first chunk is not IHDR")
    width, height = struct.unpack(
        ">II", data[WIDTH_OFFSET:HEIGHT_OFFSET + 4]
    )
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_SIZE[0], EXPECTED_SIZE[1])
        )
    return data


def main():
    data = load_artwork()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
