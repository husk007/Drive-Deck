#!/usr/bin/env python3
"""Replay the exact, source-bound alpha repair; never overwrite input or output."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from PIL import Image

SOURCE_SHA256 = "0537c450c8ec5e8950b0b22b843bfb85dcb6f1a3a86595b37c3b1a80bb53da65"
MASK_SHA256 = "d199ed9ab3687b860cb2e01202df1d2e9e0e67380d792878c5e09b7fb0d4471c"
RESULT_RGBA_SHA256 = "92b6f6ed622027fd289059ad18f64c6cf96dd0c80e606cdb1b81c4c3f85323ce"
SOURCE_RGBA_SHA256 = "6434511a95723bbb74f68cd955ce55ffda8a7c4196f9843ef7eb7f7e49d5717a"
SIZE = (1672, 941)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("mask", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = args.source.read_bytes()
    mask_raw = args.mask.read_bytes()
    if sha(source) != SOURCE_SHA256 or sha(mask_raw) != MASK_SHA256:
        raise SystemExit("Source or mask SHA-256 mismatch; refusing repair.")
    mask = json.loads(mask_raw)
    if (mask["source_sha256"] != SOURCE_SHA256
            or mask["result_decoded_rgba_sha256"] != RESULT_RGBA_SHA256
            or (mask["width"], mask["height"]) != SIZE
            or len(mask["rows"]) != SIZE[1]):
        raise SystemExit("Mask contract mismatch.")
    with Image.open(io.BytesIO(source)) as im:
        if im.mode != "RGBA" or im.size != SIZE:
            raise SystemExit("Unexpected source canvas or mode.")
        original = im.tobytes()
    if sha(original) != SOURCE_RGBA_SHA256:
        raise SystemExit("Decoded source mismatch.")
    out = bytearray(original)
    count = 0
    for y, row in enumerate(mask["rows"]):
        if len(row) % 2:
            raise SystemExit("Invalid span list.")
        prev = 0
        for start, end in zip(row[::2], row[1::2]):
            if not (prev <= start < end <= SIZE[0]):
                raise SystemExit("Overlapping or invalid spans.")
            prev = end
            for x in range(start, end):
                i = 4 * (y * SIZE[0] + x) + 3
                if not 240 <= original[i] < 255:
                    raise SystemExit("Span targets unapproved alpha.")
                out[i] = 255
                count += 1
    if count != 1336320 or sha(out) != RESULT_RGBA_SHA256:
        raise SystemExit("Repaired RGBA digest mismatch.")
    image = Image.frombytes("RGBA", SIZE, bytes(out))
    buf = io.BytesIO()
    image.save(buf, format="PNG", compress_level=9)
    data = buf.getvalue()
    with Image.open(io.BytesIO(data)) as check:
        if check.mode != "RGBA" or check.size != SIZE or sha(check.tobytes()) != RESULT_RGBA_SHA256:
            raise SystemExit("PNG encode/decode mismatch.")
    with args.output.open("xb") as file:
        file.write(data)
    if sha(args.output.read_bytes()) != sha(data):
        raise SystemExit("Output full readback mismatch.")
    print(json.dumps({"bytes": len(data), "sha256": sha(data),
                      "decoded_rgba_sha256": RESULT_RGBA_SHA256,
                      "changed_alpha_pixels": count, "production_ready": False}))

if __name__ == "__main__":
    main()
