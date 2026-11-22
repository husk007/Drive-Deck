#!/usr/bin/env python3
"""Losslessly recompress static PNG IDAT data, leaving every other chunk unchanged.

The default is a dry run. --output must name a new, separate file. No source file
is ever overwritten. Requires Pillow only to independently verify decoded RGBA.
This changes PNG bytes/hashes, so publishing needs a matching manifest update.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import zlib

from PIL import Image

SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_chunks(raw: bytes) -> list[tuple[bytes, bytes, bytes]]:
    """Return (type, payload, original serialized chunk), checking all CRCs."""
    if not raw.startswith(SIGNATURE):
        raise ValueError("Not a PNG file")
    chunks = []
    offset = len(SIGNATURE)
    while offset < len(raw):
        if offset + 12 > len(raw):
            raise ValueError("Truncated PNG chunk header")
        length = struct.unpack_from(">I", raw, offset)[0]
        end = offset + length + 12
        if end > len(raw):
            raise ValueError("Truncated PNG chunk payload")
        kind = raw[offset + 4:offset + 8]
        data = raw[offset + 8:end - 4]
        crc = struct.unpack_from(">I", raw, end - 4)[0]
        if zlib.crc32(kind + data) & 0xFFFFFFFF != crc:
            raise ValueError("CRC mismatch in " + kind.decode("ascii", "replace"))
        chunks.append((kind, data, raw[offset:end]))
        offset = end
        if kind == b"IEND":
            if length != 0 or offset != len(raw):
                raise ValueError("Invalid IEND or bytes after IEND")
            break
    kinds = [c[0] for c in chunks]
    if not chunks or kinds[0] != b"IHDR" or len(chunks[0][1]) != 13:
        raise ValueError("Missing or invalid first IHDR")
    if kinds.count(b"IHDR") != 1 or kinds[-1] != b"IEND":
        raise ValueError("Invalid PNG chunk sequence")
    if any(k in kinds for k in (b"acTL", b"fcTL", b"fdAT")):
        raise ValueError("Animated PNG is outside this static-asset tool's scope")
    indices = [i for i, k in enumerate(kinds) if k == b"IDAT"]
    if not indices or indices != list(range(indices[0], indices[-1] + 1)):
        raise ValueError("Missing or non-contiguous IDAT chunks")
    return chunks


def scanlines(chunks: list[tuple[bytes, bytes, bytes]]) -> bytes:
    inflater = zlib.decompressobj()
    result = inflater.decompress(b"".join(d for k, d, _ in chunks if k == b"IDAT"))
    result += inflater.flush()
    if not inflater.eof or inflater.unused_data or inflater.unconsumed_tail:
        raise ValueError("Invalid or trailing IDAT zlib stream")
    return result


def fingerprint(raw: bytes) -> dict:
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "git_blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
    }


def optimize(raw: bytes) -> tuple[bytes, dict]:
    original_chunks = png_chunks(raw)
    original_scanlines = scanlines(original_chunks)
    compressed = zlib.compress(original_scanlines, level=9)
    idat = (struct.pack(">I", len(compressed)) + b"IDAT" + compressed
            + struct.pack(">I", zlib.crc32(b"IDAT" + compressed) & 0xFFFFFFFF))
    parts = [SIGNATURE]
    written_idat = False
    for kind, _, original in original_chunks:
        if kind == b"IDAT":
            if not written_idat:
                parts.append(idat)
                written_idat = True
        else:
            parts.append(original)
    candidate = b"".join(parts)
    # Never enlarge a file merely to replace its existing deflate stream.
    optimized = candidate if len(candidate) < len(raw) else raw
    output_chunks = png_chunks(optimized)
    if scanlines(output_chunks) != original_scanlines:
        raise ValueError("Recompression changed PNG scanline bytes")
    before_other = [s for k, _, s in original_chunks if k != b"IDAT"]
    after_other = [s for k, _, s in output_chunks if k != b"IDAT"]
    if before_other != after_other:
        raise ValueError("Recompression changed a non-IDAT chunk")
    with Image.open(io.BytesIO(raw)) as before, Image.open(io.BytesIO(optimized)) as after:
        before.load()
        after.load()
        if before.size != after.size or before.convert("RGBA").tobytes() != after.convert("RGBA").tobytes():
            raise ValueError("Independent decoded RGBA verification failed")
        dimensions = list(before.size)
        mode = before.mode
    receipt = {
        "operation": "lossless PNG IDAT recompression",
        "compression_level": 9,
        "changed": optimized != raw,
        "before": fingerprint(raw),
        "after": fingerprint(optimized),
        "saved_bytes": len(raw) - len(optimized),
        "reduction_percent": round(100.0 * (1.0 - len(optimized) / len(raw)), 4),
        "dimensions": dimensions,
        "decoded_source_mode": mode,
        "checks": {
            "all_input_and_output_chunk_crcs_valid": True,
            "exact_scanline_bytes_preserved": True,
            "non_idat_serialized_chunks_preserved": True,
            "decoded_rgba_identical": True,
        },
        "manifest_update_required_if_published": optimized != raw,
    }
    return optimized, receipt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Existing static PNG; always read-only")
    parser.add_argument("--output", type=Path, help="New separate file; omission means dry-run")
    args = parser.parse_args()
    try:
        source = args.input.resolve(strict=True)
        target = args.output.resolve() if args.output is not None else None
        if target is not None:
            if target == source:
                raise ValueError("Output must be separate from the source")
            if target.exists():
                raise FileExistsError("Output already exists; refusing to overwrite")
        optimized, receipt = optimize(source.read_bytes())
        if target is not None:
            target.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive creation also prevents overwriting a concurrently created file.
            with target.open("xb") as output:
                output.write(optimized)
            if target.read_bytes() != optimized:
                raise IOError("Output readback mismatch")
        receipt.update({
            "input": str(source),
            "output": str(target) if target is not None else None,
            "dry_run": target is None,
            "written": target is not None,
        })
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, zlib.error) as error:
        print(json.dumps({"error": str(error), "error_type": type(error).__name__}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
