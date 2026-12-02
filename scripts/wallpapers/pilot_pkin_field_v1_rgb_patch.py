#!/usr/bin/env python3
"""Replay source-bound PKiN RGB edge patch; not a production layer acceptance."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, PngImagePlugin

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    patch = json.loads(args.patch.read_text())
    assert digest(args.source.read_bytes()) == patch["source_sha256"]
    assert args.source.resolve() != args.output.resolve()
    with Image.open(args.source) as im:
        im.load()
        assert im.mode == "RGBA" and im.size == (patch["width"], patch["height"])
        data = bytearray(im.tobytes())
        assert digest(data) == patch["source_decoded_rgba_sha256"]
        old_alpha = data[3::4]
        seen = set()
        for x,y,r,g,b,nr,ng,nb in patch["rows"]:
            assert 0 <= x < im.width and 0 <= y < im.height and (x,y) not in seen
            seen.add((x,y))
            i = 4*(y*im.width+x)
            assert data[i:i+3] == bytes((r,g,b)) and data[i+3] > 0
            data[i:i+3] = bytes((nr,ng,nb))
        assert old_alpha == data[3::4]
        assert digest(data) == patch["result_decoded_rgba_sha256"]
        info = PngImagePlugin.PngInfo()
        if "srgb" in im.info:
            info.add(b"sRGB", bytes([im.info["srgb"]]))
        Image.frombytes("RGBA", im.size, bytes(data)).save(args.output, pnginfo=info, optimize=True)
    with Image.open(args.output) as result:
        result.load()
        assert digest(result.tobytes()) == patch["result_decoded_rgba_sha256"]
    print(digest(args.output.read_bytes()), args.output.stat().st_size)

if __name__ == "__main__":
    main()
