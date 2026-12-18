#!/usr/bin/env python3
"""Replay the source-specific Gdynia rigging RGB delta, candidate only.

Does not change alpha, source file, geometry or the application runtime.
Use exact source and fixture bytes from the report. Not a production audit.
"""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path
from PIL import Image

SOURCE_SHA = "60c3d3d97df2a3c471716a68fae54361b4053c114c8995059401a727d9606512"
DELTA_SHA = "fce24c8b00f74583b8159b3377fcc576711c9b6d439fb299ca217cb832dd10ad"
RGBA_BEFORE = "5d85d11ea165f889728897d58ea6639756aab781f96388c359d27401851f634c"
RGBA_AFTER = "77664ed6ad3623ed18eb711a105f5c10866d03327be0973b64698fc8c1e0e36f"
BOXES = [[340,188,403,412],[420,166,455,212],[423,319,489,389],[630,184,735,548],[755,76,848,143],[767,285,922,367],[1005,221,1110,540],[1120,126,1191,175],[1252,302,1320,395]]
W, H = 1672, 941

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("delta", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.resolve() in (args.source.resolve(), args.delta.resolve()):
        raise SystemExit("Refusing to overwrite an existing file")
    raw, delta = args.source.read_bytes(), args.delta.read_bytes()
    if len(raw) != 1165757 or digest(raw) != SOURCE_SHA:
        raise SystemExit("Wrong source bytes")
    if len(delta) != 47729 or digest(delta) != DELTA_SHA:
        raise SystemExit("Wrong delta bytes")
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        if im.mode != "RGBA" or im.size != (W, H):
            raise SystemExit("Wrong source mode or dimensions")
        original = im.tobytes()
        metadata = {k: im.info[k] for k in ("icc_profile", "dpi") if k in im.info}
    if digest(original) != RGBA_BEFORE:
        raise SystemExit("Wrong decoded RGBA")
    output = bytearray(original)
    last = -1
    count = 0
    for i, r, g, b, nr, ng, nb, alpha in struct.iter_unpack("<I7B", delta):
        if not (last < i < W * H) or not alpha:
            raise SystemExit("Invalid delta index or alpha")
        x, y = i % W, i // W
        if not any(x0 <= x < x1 and y0 <= y < y1 for x0,y0,x1,y1 in BOXES):
            raise SystemExit("Delta outside permitted geometry")
        j = i * 4
        if output[j:j+4] != bytes((r,g,b,alpha)):
            raise SystemExit("Before pixel mismatch")
        if (r,g,b) == (nr,ng,nb):
            raise SystemExit("Empty delta")
        output[j:j+3] = bytes((nr,ng,nb))
        count += 1
        last = i
    if count != 4339 or digest(output) != RGBA_AFTER or output[3::4] != original[3::4]:
        raise SystemExit("Output/alpha validation failed")
    image = Image.frombytes("RGBA", (W,H), bytes(output))
    buf = io.BytesIO()
    image.save(buf, format="PNG", optimize=True, **metadata)
    png = buf.getvalue()
    with Image.open(io.BytesIO(png)) as check:
        check.load()
        if check.mode != "RGBA" or check.size != (W,H) or digest(check.tobytes()) != RGBA_AFTER:
            raise SystemExit("PNG roundtrip mismatch")
    with args.output.open("xb") as f:
        f.write(png)
    print(json.dumps({"candidate_only": True, "changed": count, "rgba_sha256": RGBA_AFTER,
                      "png_sha256": digest(png), "bytes": len(png)}, indent=2))

if __name__ == "__main__":
    main()
