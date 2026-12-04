#!/usr/bin/env python3
"""news-image-20261204 v3 entrypoint.

Reproduces the front-page image byte for byte: it reads the bundled
``art.png`` (drawn at build time by news-image-20261204-poster-v3.py),
checks that the file is a whole, well-formed PNG and that it matches
the pinned digest and size, then writes those exact bytes to
``entry.png`` inside the output directory.

Standard library only, no network, no clock, no randomness, so two
runs write identical bytes.

Layout of the image (1024x1024, "THE WORLD IN ONE DAY — FRIDAY
4 DECEMBER 2026"): a uniform 3x4 grid of 12 illustrated stories
(Kyiv, Sarov, US payrolls, Bitcoin, Huang/Senate, Gonzalez,
the fake Macron-Burnham call, Papua, Myanmar, Senegal, Gaza,
Sydney heatwave), an ALSO TODAY strip with 8 more stories, and a
sources footer counting 20 stories, 13 regions, 6 continents.
"""

import hashlib
import os
import struct
import sys
import zlib

ART_FILENAME = "art.png"
# Pinned by the build script's output; any drift fails loudly instead
# of shipping a different image.
EXPECTED_SHA256 = "12f27b58134a3a13de38f609b5f23964ee98c53a26e540f59e6a77b08a78c699"
EXPECTED_SIZE = 169490
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def abort(message):
    raise SystemExit("entry error: " + message)


def walk_chunks(blob):
    """Yield (kind, payload) for every PNG chunk, checking structure.

    Verifies the 8-byte signature, that IHDR comes first, that every
    chunk's CRC matches its type + data, that an IEND chunk closes
    the file, and that nothing trails the IEND chunk.
    """
    if blob[:8] != PNG_MAGIC:
        abort("not a PNG (bad signature)")
    pos = 8
    kinds = []
    while True:
        if pos + 8 > len(blob):
            abort("truncated chunk header")
        length, kind = struct.unpack(">I4s", blob[pos:pos + 8])
        end = pos + 8 + length + 4
        if end > len(blob):
            abort("truncated chunk %r" % kind)
        payload = blob[pos + 8:pos + 8 + length]
        stored_crc, = struct.unpack(">I", blob[pos + 8 + length:end])
        actual_crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            abort("CRC mismatch in chunk %r" % kind)
        kinds.append(kind)
        yield kind, payload
        if kind == b"IHDR":
            width, height = struct.unpack(">II", payload[:8])
            if (width, height) != (1024, 1024):
                abort("IHDR is %dx%d, want 1024x1024" % (width, height))
        pos = end
        if kind == b"IEND":
            break
    if not kinds or kinds[0] != b"IHDR":
        abort("first chunk is not IHDR")
    if pos != len(blob):
        abort("trailing bytes after IEND")


def load_artwork():
    """Read the bundled image and prove it is the pinned one."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, ART_FILENAME)
    try:
        with open(path, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        abort("cannot read %s: %s" % (ART_FILENAME, exc))
    for _kind, _payload in walk_chunks(blob):
        pass
    if len(blob) != EXPECTED_SIZE:
        abort("size %d != pinned %d" % (len(blob), EXPECTED_SIZE))
    digest = hashlib.sha256(blob).hexdigest()
    if digest != EXPECTED_SHA256:
        abort("sha256 %s != pinned %s" % (digest, EXPECTED_SHA256))
    return blob


def main():
    blob = load_artwork()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as handle:
        handle.write(blob)
    return 0


if __name__ == "__main__":
    sys.exit(main())
