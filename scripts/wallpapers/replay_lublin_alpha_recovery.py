#!/usr/bin/env python3
"""Replay the source-pinned Lublin V2 candidate patch; no production approval."""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path
from PIL import Image

SOURCE_SHA = "7fc2289c2241bb1bf1ecbb6723a1d03ed12dde1dcb0208a2dc83ca5eb4f1d7bb"
SOURCE_RGBA = "189e67d164bc4b0e986ab6aa90a5e343f0884dba92a29165525800ea7585399b"
PATCH_SHA = "bf8d0fe2ededf69ddfebaadc5b0e1eed0d53ea463071422a7a1b0b6904f9000b"
RESULT_RGBA = "e8fea71c9f7dbe8119bb727e96e1317ea1f71a30a4554e9614e13b5d98c46733"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = args.source.read_bytes()
    patch = args.patch.read_bytes()
    if sha(source) != SOURCE_SHA or sha(patch) != PATCH_SHA:
        raise ValueError("Source or patch SHA-256 mismatch")
    with Image.open(io.BytesIO(source)) as im:
        im.load()
        if im.mode != "RGBA" or im.size != (1672, 941):
            raise ValueError("Unexpected source geometry or mode")
        pixels = bytearray(im.tobytes())
    if sha(pixels) != SOURCE_RGBA:
        raise ValueError("Source RGBA mismatch")
    magic, w, h, nr, ng = struct.unpack_from("<4sIIII", patch)
    if (magic, w, h, nr, ng) != (b"LBA1", 1672, 941, 1455, 913):
        raise ValueError("Unexpected patch header")
    if len(patch) != 20 + nr * 8 + ng * 11:
        raise ValueError("Unexpected patch size")
    offset, prev_end, count = 20, 0, 0
    for _ in range(nr):
        start, length = struct.unpack_from("<II", patch, offset)
        offset += 8
        if start < prev_end or length == 0 or start + length > w * h:
            raise ValueError("Invalid alpha run")
        for p in range(start, start + length):
            i = p * 4 + 3
            if not 225 <= pixels[i] < 255:
                raise ValueError("Unexpected source alpha")
            pixels[i] = 255
        prev_end = start + length
        count += length
    if count != 802997:
        raise ValueError("Unexpected alpha count")
    prev = -1
    for _ in range(ng):
        p, r, g, b, rr, gg, bb, a = struct.unpack_from("<I7B", patch, offset)
        offset += 11
        if p <= prev or p >= w * h:
            raise ValueError("Invalid RGB record")
        i = p * 4
        if bytes(pixels[i:i+4]) != bytes((r, g, b, a)):
            raise ValueError("Unexpected source RGB/alpha")
        pixels[i:i+3] = bytes((rr, gg, bb))
        prev = p
    if sha(pixels) != RESULT_RGBA:
        raise ValueError("Replayed RGBA mismatch")
    result = Image.frombytes("RGBA", (w, h), bytes(pixels))
    # Exclusive output: preserve source and any previous candidate.
    with args.output.open("xb") as f:
        result.save(f, format="PNG", optimize=True)
    with Image.open(args.output) as im:
        im.load()
        if im.mode != "RGBA" or im.size != (w, h) or sha(im.tobytes()) != RESULT_RGBA:
            raise ValueError("Output pixel readback mismatch")
    raw = args.output.read_bytes()
    print(json.dumps({"bytes": len(raw), "sha256": sha(raw),
                      "decoded_rgba_sha256": RESULT_RGBA,
                      "candidate_only": True, "production_ready": False}))

if __name__ == "__main__":
    main()
