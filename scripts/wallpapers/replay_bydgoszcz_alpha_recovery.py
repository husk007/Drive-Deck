#!/usr/bin/env python3
"""Replay the source-pinned Bydgoszcz V2 candidate patch; no production approval."""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path
from PIL import Image

SOURCE_SHA = "31f1e1c76755cf3e88d0ed82c7ba5b07dca38cf289a14ca3c122c8f7d6d9e2e2"
SOURCE_RGBA = "2775882c83a10a4e7461ff8e7e83594cfd08b11b104c187081e2dd5becaa3319"
PATCH_SHA = "d601ecd578ee9993925909814478320baf6ce9a2f96f2a4dac9eb4f91dbbca16"
RESULT_RGBA = "ecb0425be126cc3491411f2b2be454ab1699e3a2e76c7153eb8b878969bfad8a"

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
    if (magic, w, h, nr, ng) != (b"BGA1", 1672, 941, 768, 217):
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
    if count != 978995:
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
