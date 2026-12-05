#!/usr/bin/env python3
"""Replay the accepted Mazury right-bank candidate patch. Not production QA."""
import argparse
import hashlib
from pathlib import Path
from PIL import Image

BASE = "assets/wallpapers/candidates/region-mazury-v2-water-reed-pilot-20261203/water.png"
PATCH = "assets/wallpapers/fixtures/mazury-right-bank-broad-donor-20261205/right-bank-patch.png"
BASE_SHA = "faa16f0041cd3aadae7f87dc913b6e3de2dfb68589e95e2cb23d2fe7191f138e"
PATCH_SHA = "3bcd7743e664cdce02f220e75cd492b877a946bf320c68c6f254df2183a94818"
RESULT_RGBA_SHA = "5f9038e8e0b5067329ced5ff6c2ff01cb755be4c7d55c6e9c5f32edaecbd9261"
BOX = (1080, 470, 1672, 830)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def load(path, expected, size):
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
    base_path, patch_path = args.root / BASE, args.root / PATCH
    out = args.output.resolve()
    if out in (base_path.resolve(), patch_path.resolve()) or out.exists():
        raise ValueError("Output must be a new path; source images are immutable")
    base = load(base_path, BASE_SHA, (1672, 941))
    patch = load(patch_path, PATCH_SHA, (592, 360))
    alpha = base.getchannel("A").tobytes()
    if patch.getchannel("A").tobytes() != base.crop(BOX).getchannel("A").tobytes():
        raise ValueError("Patch alpha mismatch")
    base.paste(patch, BOX[:2])
    if base.getchannel("A").tobytes() != alpha or sha(base.tobytes()) != RESULT_RGBA_SHA:
        raise ValueError("Decoded result mismatch")
    out.parent.mkdir(parents=True, exist_ok=True)
    base.save(out, format="PNG", optimize=True)
    with Image.open(out) as check:
        check.load()
        if check.mode != "RGBA" or sha(check.tobytes()) != RESULT_RGBA_SHA:
            raise ValueError("Output roundtrip mismatch")
    print(f"candidate only: {out} {out.stat().st_size} B SHA-256 {sha(out.read_bytes())}")

if __name__ == "__main__":
    main()
