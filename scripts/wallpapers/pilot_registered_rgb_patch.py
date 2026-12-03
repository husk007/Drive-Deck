#!/usr/bin/env python3
"""Replay a source-bound registered RGB candidate patch, without alpha changes."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, PngImagePlugin

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("patch", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--expected-result", type=Path)
    args = p.parse_args()
    patch = json.loads(args.patch.read_text())
    assert digest(args.source.read_bytes()) == patch["source_sha256"]
    assert args.source.resolve() != args.output.resolve()
    assert not args.output.exists()
    with Image.open(args.source) as im:
        im.load()
        assert im.mode == "RGBA" and im.size == (patch["width"], patch["height"])
        data = bytearray(im.tobytes())
        alpha = bytes(data[3::4])
        seen = set()
        for x,y,r,g,b,nr,ng,nb in patch["changes"]:
            assert 0 <= x < im.width and 0 <= y < im.height and (x,y) not in seen
            seen.add((x,y))
            i = 4*(y*im.width+x)
            assert data[i:i+3] == bytes((r,g,b)) and data[i+3] > 0
            data[i:i+3] = bytes((nr,ng,nb))
        assert bytes(data[3::4]) == alpha
        if args.expected_result:
            with Image.open(args.expected_result) as expected:
                expected.load()
                assert expected.mode == "RGBA" and expected.size == im.size
                assert expected.tobytes() == data
        info = PngImagePlugin.PngInfo()
        if "srgb" in im.info:
            info.add(b"sRGB", bytes([im.info["srgb"]]))
        Image.frombytes("RGBA", im.size, bytes(data)).save(args.output, pnginfo=info, optimize=True)
    with Image.open(args.output) as result:
        result.load()
        assert result.tobytes() == data
    print(digest(args.output.read_bytes()), args.output.stat().st_size)

if __name__ == "__main__":
    main()
