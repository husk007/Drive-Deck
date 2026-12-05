#!/usr/bin/env python3
"""Replay source-pinned right and left bank repairs; candidate only, not production."""
import argparse
import hashlib
from pathlib import Path
from PIL import Image

BASE = "assets/wallpapers/candidates/region-mazury-v2-water-reed-pilot-20261203/water.png"
RIGHT = "assets/wallpapers/fixtures/mazury-right-bank-broad-donor-20261205/right-bank-patch.png"
LEFT = "assets/wallpapers/fixtures/mazury-left-bank-broad-donor-20261205/left-bank-patch.png"
SOURCES = (
    (BASE, "faa16f0041cd3aadae7f87dc913b6e3de2dfb68589e95e2cb23d2fe7191f138e", (1672, 941)),
    (RIGHT, "3bcd7743e664cdce02f220e75cd492b877a946bf320c68c6f254df2183a94818", (592, 360)),
    (LEFT, "3fac09e33b9c9fe116e7d9ec2e87fc7d0a67ee4cbf486d8a71aed5b6277cf910", (480, 330)),
)
BOXES = ((1080, 470, 1672, 830), (0, 500, 480, 830))
RGBA_HASHES = ("5f9038e8e0b5067329ced5ff6c2ff01cb755be4c7d55c6e9c5f32edaecbd9261", "a94f95d4f11764edc1e9e4eda13d1ea1e2b0f612c5e02897f5c6d1b13eae8a0b")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def load(root, spec):
    name, expected, size = spec
    path = root / name
    if sha(path.read_bytes()) != expected:
        raise ValueError(f"Source bytes changed: {path}")
    with Image.open(path) as image:
        image.load()
        if image.mode != "RGBA" or image.size != size:
            raise ValueError(f"Wrong image format: {path}")
        return image.copy()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists() or out in [(args.root / s[0]).resolve() for s in SOURCES]:
        raise ValueError("Output must be new; sources are immutable")
    base, right, left = [load(args.root, s) for s in SOURCES]
    alpha = base.getchannel("A").tobytes()
    for patch, box, expected in zip((right, left), BOXES, RGBA_HASHES):
        if patch.getchannel("A").tobytes() != base.crop(box).getchannel("A").tobytes():
            raise ValueError("Patch alpha mismatch")
        base.paste(patch, box[:2])
        if base.getchannel("A").tobytes() != alpha or sha(base.tobytes()) != expected:
            raise ValueError("Decoded result mismatch")
    out.parent.mkdir(parents=True, exist_ok=True)
    base.save(out, format="PNG", optimize=True)
    with Image.open(out) as check:
        check.load()
        if check.mode != "RGBA" or check.size != (1672, 941) or sha(check.tobytes()) != RGBA_HASHES[-1]:
            raise ValueError("Output roundtrip mismatch")
    print(f"candidate only: {out} {out.stat().st_size} B SHA-256 {sha(out.read_bytes())}")

if __name__ == "__main__":
    main()
