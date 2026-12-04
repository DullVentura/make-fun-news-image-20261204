"""Penyalin art.png untuk bounty news-image-20261204.

Satu-satunya tugas program ini: memastikan art.png yang duduk di folder
yang sama dengan file ini adalah PNG 1024x1024 yang utuh, lalu menyalin
byte-nya apa adanya ke $MAKEFUN_OUTPUT_DIR/entry.png (jatuh ke /output
bila variabel itu tidak disetel).

Nilai yang diharapkan dari art.png:
  sha256 : bd69216783f892ccde0df425226b9818320360eb58a316203bc793f9310e2caf
  ukuran : 163051 byte
  dimensi: 1024 x 1024

Stdlib saja. Tanpa network. Deterministik: byte yang keluar sama persis
dengan byte yang masuk, dan program menolak menulis bila ada yang janggal.
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

EXPECTED_DIGEST = "bd69216783f892ccde0df425226b9818320360eb58a316203bc793f9310e2caf"
EXPECTED_SIZE = 163051
SIDE_PX = 1024
BYTE_CEILING = 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
IEND_TRAILER = b"\x00\x00\x00\x00IEND\xaeB`\x82"


class ArtworkProblem(Exception):
    """Artwork tidak lolos validasi, jadi tidak disalin."""


def _bail(message):
    raise ArtworkProblem(message)


def _read_source(path):
    """Baca art.png, tolak bila ukurannya melewati batas atau bukan PNG."""
    try:
        blob = path.read_bytes()
    except OSError as exc:
        _bail(f"tidak bisa membaca {path}: {exc}")
    if len(blob) > BYTE_CEILING:
        _bail(f"ukuran {path} {len(blob)} byte melewati batas {BYTE_CEILING} byte")
    if len(blob) < len(PNG_MAGIC) or blob[:8] != PNG_MAGIC:
        _bail(f"signature PNG {path} tidak cocok")
    return blob


def _iter_chunks(blob):
    """Jalani chunk demi chunk, hasilkan (nama, isi, crc_tersimpan)."""
    pos = len(PNG_MAGIC)
    while pos < len(blob):
        if pos + 8 > len(blob):
            _bail("chunk terpotong: header panjangnya tidak lengkap")
        (length,) = struct.unpack(">I", blob[pos:pos + 4])
        name = blob[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(blob):
            _bail(f"chunk {name.decode('latin-1')} terpotong di tengah data")
        payload = blob[pos + 8:pos + 8 + length]
        (stored_crc,) = struct.unpack(">I", blob[pos + 8 + length:end])
        yield name, payload, stored_crc
        pos = end


def _check_artwork(blob, path):
    """Validasi isi PNG lewat pemindaian chunk; kembalikan (lebar, tinggi)."""
    ihdr_seen = False
    iend_seen = False
    names_seen = []
    width = height = None
    for index, (name, payload, stored_crc) in enumerate(_iter_chunks(blob)):
        names_seen.append(name)
        if index == 0 and name != b"IHDR":
            _bail(f"chunk pertama {path} adalah {name.decode('latin-1')}, harus IHDR")
        actual_crc = zlib.crc32(name + payload) & 0xFFFFFFFF
        if actual_crc != stored_crc:
            _bail(f"CRC chunk {name.decode('latin-1')} di {path} tidak cocok")
        if name == b"IHDR":
            if ihdr_seen:
                _bail(f"chunk IHDR ganda di {path}")
            ihdr_seen = True
            if len(payload) != 13:
                _bail(f"isi IHDR {path} harus 13 byte, ketemu {len(payload)}")
            width, height, depth, colour, comp, filt, interlace = struct.unpack(
                ">IIBBBBB", payload
            )
            if (width, height) != (SIDE_PX, SIDE_PX):
                _bail(f"dimensi {path} {width}x{height}, harus {SIDE_PX}x{SIDE_PX}")
            if depth != 8:
                _bail(f"bit depth {path} {depth}, harus 8")
            if colour != 2:
                _bail(f"colour type {path} {colour}, harus 2 (RGB truecolour)")
            if comp != 0 or filt != 0:
                _bail(f"metode kompresi/filter {path} tidak standar")
            if interlace not in (0, 1):
                _bail(f"nilai interlace {path} {interlace} tidak dikenal")
        elif name == b"IEND":
            iend_seen = True
            if len(payload) != 0:
                _bail(f"chunk IEND {path} harus kosong")
    if not ihdr_seen:
        _bail(f"tidak ada chunk IHDR di {path}")
    if b"IDAT" not in names_seen:
        _bail(f"tidak ada chunk IDAT di {path} (PNG tanpa data piksel)")
    if not iend_seen:
        _bail(f"tidak ada chunk IEND di {path}")
    if blob[-12:] != IEND_TRAILER:
        _bail(f"12 byte terakhir {path} bukan chunk IEND yang benar")
    return width, height


def _digest(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    here = Path(__file__).resolve().parent
    source = here / "art.png"
    try:
        blob = _read_source(source)
        width, height = _check_artwork(blob, source)
        digest = _digest(blob)
        if digest != EXPECTED_DIGEST:
            _bail(f"sha256 {source} {digest} tidak sama dengan yang diharapkan")
        if len(blob) != EXPECTED_SIZE:
            _bail(f"ukuran {source} {len(blob)} byte, diharapkan {EXPECTED_SIZE}")
        out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / "entry.png"
        target.write_bytes(blob)
        if _digest(target.read_bytes()) != digest:
            _bail(f"salinan {target} rusak: sha256 berubah setelah ditulis")
        print(f"OK {target} {len(blob)} bytes {width}x{height} sha256={digest}")
        return 0
    except ArtworkProblem as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"ERROR: gagal menulis output: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
