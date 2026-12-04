#!/usr/bin/env python3
"""Ship art.png for the make.fun bounty news-image-20261204 (v2).

The poster itself is drawn by news-image-20261204-poster-v2.py (a
build-time Pillow script that lives outside this folder). This file is
the entry point: it only checks the finished PNG and copies it to the
output directory. Python 3.13, standard library only, no network, no
clock, no randomness — the bytes written are always identical to the
bytes of art.png next to this file.

Checks, in order:
  1. art.png exists in the same folder as this script.
  2. Its size is at most 1,048,576 bytes and exactly matches the
     pinned byte count below.
  3. It starts with the PNG signature.
  4. Every chunk has a valid CRC-32, and the chunk stream ends with
     a proper IEND chunk.
  5. The IHDR chunk says 1024x1024, bit depth 8, colour type 2
     (truecolour RGB).
  6. Its SHA-256 matches the pinned digest below.
  7. After copying to $MAKEFUN_OUTPUT_DIR/entry.png (or /output when
     the variable is unset), the copy is read back and its SHA-256
     must match again.

Any failed check prints an ERROR line to stderr and exits with
status 1, writing nothing to the output directory.
"""

import hashlib
import os
import struct
import sys
import zlib

# Pinned identity of art.png v2 (written by poster-v2.py, 4 Dec 2026).
# Recompute after redrawing: sha256sum art.png
PINNED_SHA256 = "576148d7e89091b3eb8466895e3a9ebd1130fd342ccd398308754f97c03fe9c1"
PINNED_BYTES = 146802

MAX_BYTES = 1048576
WANT_WIDTH = 1024
WANT_HEIGHT = 1024
WANT_BIT_DEPTH = 8
WANT_COLOUR_TYPE = 2  # truecolour RGB
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(reason):
    print("ERROR: " + reason, file=sys.stderr)
    sys.exit(1)


def walk_chunks(blob):
    """Yield (kind, payload) for each chunk; verify CRCs as we go."""
    if blob[:8] != PNG_MAGIC:
        fail("not a PNG file (bad signature)")
    pos = 8
    seen_iend = False
    while pos < len(blob):
        if pos + 8 > len(blob):
            fail("truncated chunk header at offset %d" % pos)
        length, kind = struct.unpack(">I4s", blob[pos:pos + 8])
        body_start = pos + 8
        body_end = body_start + length
        if body_end + 4 > len(blob):
            fail("truncated chunk %r at offset %d" % (kind, pos))
        payload = blob[body_start:body_end]
        stored_crc, = struct.unpack(">I", blob[body_end:body_end + 4])
        actual_crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            fail("bad CRC in chunk %r at offset %d" % (kind, pos))
        yield kind, payload
        pos = body_end + 4
        if kind == b"IEND":
            seen_iend = True
            break
    if not seen_iend:
        fail("no closing IEND chunk")
    if pos != len(blob):
        fail("trailing bytes after IEND chunk")


def check_image(blob):
    """Validate size, dimensions and format of the PNG bytes."""
    if len(blob) > MAX_BYTES:
        fail("art.png is %d bytes, over the 1 MiB limit" % len(blob))
    if len(blob) != PINNED_BYTES:
        fail("art.png is %d bytes, expected %d" % (len(blob), PINNED_BYTES))
    chunks = list(walk_chunks(blob))
    first_kind, ihdr = chunks[0]
    if first_kind != b"IHDR":
        fail("first chunk is %r, expected IHDR" % first_kind)
    width, height, depth, colour = struct.unpack(">IIBB", ihdr[:10])
    if (width, height) != (WANT_WIDTH, WANT_HEIGHT):
        fail("dimensions are %dx%d, expected 1024x1024" % (width, height))
    if depth != WANT_BIT_DEPTH:
        fail("bit depth is %d, expected 8" % depth)
    if colour != WANT_COLOUR_TYPE:
        fail("colour type is %d, expected 2 (truecolour RGB)" % colour)
    digest = hashlib.sha256(blob).hexdigest()
    if digest != PINNED_SHA256:
        fail("sha256 mismatch: got %s" % digest)
    return digest


def run():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, "art.png")
    try:
        with open(source_path, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        fail("cannot read art.png: %s" % exc)
    digest = check_image(blob)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("cannot create output directory %s: %s" % (out_dir, exc))
    target = os.path.join(out_dir, "entry.png")
    try:
        with open(target, "wb") as handle:
            handle.write(blob)
        with open(target, "rb") as handle:
            copied = handle.read()
    except OSError as exc:
        fail("cannot write or re-read %s: %s" % (target, exc))
    if hashlib.sha256(copied).hexdigest() != digest:
        fail("copied file sha256 differs from art.png")
    print("OK: entry.png written to %s (%d bytes, sha256 %s)"
          % (target, len(blob), digest))


if __name__ == "__main__":
    run()
