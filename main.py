#!/usr/bin/env python3
"""Copy the bundled world-news summary image to the output folder.

The image (art.png, 1024x1024, sha256
bd69216783f892ccde0df425226b9818320360eb58a316203bc793f9310e2caf)
sums up the world's news of Friday 4 December 2026: 13 illustrated
stories plus an index of 30 more, 12 regions. It was drawn at build
time; this script only checks that the file sitting next to it is a
well-formed PNG and then places an identical copy at
$MAKEFUN_OUTPUT_DIR/entry.png.
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1 << 20
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def inspect_png(data):
    """Run every structural check we care about; return (width, height)."""
    if len(data) < 8 or data[:8] != PNG_MAGIC:
        fail("not a PNG file (bad signature)")
    if len(data) > MAX_BYTES:
        fail(f"file too large: {len(data)} bytes, limit is {MAX_BYTES}")
    if len(data) < 8 + 8 + 13 + 4 + 12:
        fail("file too short to hold IHDR and IEND")

    chunk_len = struct.unpack(">I", data[8:12])[0]
    chunk_tag = data[12:16]
    if chunk_tag != b"IHDR":
        fail(f"first chunk is {chunk_tag!r}, expected IHDR")
    if chunk_len != 13:
        fail(f"IHDR length is {chunk_len}, expected 13")

    ihdr = data[16:29]
    width, height = struct.unpack(">II", ihdr[:8])
    depth = ihdr[8]
    colour = ihdr[9]
    if depth != 8:
        fail(f"bit depth is {depth}, expected 8")
    if colour != 2:
        fail(f"colour type is {colour}, expected 2 (truecolour RGB)")
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"dimensions are {width}x{height}, expected 1024x1024")

    stored_crc = struct.unpack(">I", data[29:33])[0]
    actual_crc = zlib.crc32(b"IHDR" + ihdr) & 0xFFFFFFFF
    if stored_crc != actual_crc:
        fail("IHDR CRC mismatch")

    # IEND is the PNG terminator: without it the file is truncated,
    # so checking the last 12 bytes catches a cut-off copy.
    if data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        fail("file does not end with an IEND chunk")
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "art.png"
    if not source.is_file():
        fail(f"art.png missing next to {__file__}")

    raw = source.read_bytes()
    width, height = inspect_png(raw)
    digest = hashlib.sha256(raw).hexdigest()

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(raw)

    reread = target.read_bytes()
    if hashlib.sha256(reread).hexdigest() != digest:
        fail("written copy does not match art.png byte for byte")

    print(f"wrote {target} ({len(raw)} bytes, {width}x{height}, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
