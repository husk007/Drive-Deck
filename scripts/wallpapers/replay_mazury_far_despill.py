#!/usr/bin/env python3
"""Replay registered far-shore RGB despill; diagnostic patch, not production BASE."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image

SOURCE = "assets/wallpapers/candidates/region-mazury-v2/terrain_far.png"
PATCH = "assets/wallpapers/fixtures/mazury-far-despill-20261205/far-despill-patch.png"
SOURCES = {
    SOURCE: "46a2eb1c914d45d0663b0083527673b823f15ff2154ee0856f59a754b33a8adb",
    PATCH: "c75ed6435ec28adb0b5c4b1782ee87e6a680844b7c5fb0465f0ebfaff35d3fb6",
}
EXPECTED = "4a7a7bfb55cd7bd3c124769d570c1f4099e8f992dba8c24898e438e8453e97b2"
def sha(b):
    return hashlib.sha256(b).hexdigest()
def load(root, p, size):
    pth = root / p
    if sha(pth.read_bytes()) != SOURCES[p]:
        raise ValueError(f"source hash: {p}")
    with Image.open(pth) as im:
        im.load()
        if im.mode != "RGBA" or im.size != size:
            raise ValueError(f"source dimensions/mode: {p}")
        return np.array(im)
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("refusing overwrite")
    src = load(args.root, SOURCE, (1672, 941))
    patch = load(args.root, PATCH, (1672, 17))
    region = src[356:373]
    if not np.array_equal(region[:,:,3], patch[:,:,3]):
        raise ValueError("alpha changed")
    if np.count_nonzero(np.any(region[:,:,:3] != patch[:,:,:3], axis=2)) != 2725:
        raise ValueError("unexpected RGB change count")
    result = src.copy()
    result[356:373] = patch
    if sha(result.tobytes()) != EXPECTED:
        raise ValueError("decoded result mismatch")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(result).save(args.output, optimize=True)
    with Image.open(args.output) as im:
        im.load()
        if im.mode != "RGBA" or im.size != (1672,941) or sha(im.tobytes()) != EXPECTED:
            raise ValueError("encoded result mismatch")
    print(args.output, sha(args.output.read_bytes()), args.output.stat().st_size)
if __name__ == "__main__":
    main()
