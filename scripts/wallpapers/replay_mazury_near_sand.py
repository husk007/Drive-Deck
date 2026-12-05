#!/usr/bin/env python3
"""Replay the source-pinned near-terrain sand patch; candidate only."""
import argparse
import hashlib
from pathlib import Path
from PIL import Image

SOURCE = "assets/wallpapers/candidates/region-mazury-v2/terrain_near.png"
PATCH = "assets/wallpapers/fixtures/mazury-near-sand-donor-20261205/near-terrain-patch.png"
SPECS = (
    (SOURCE, "c1e178b8e4476b217c745ba6e0f82042b618fa46f47c55bc9b760c65bdfd6fa1", (1672, 941)),
    (PATCH, "7f74ba30d8667e72be96b5fca2dc7bd20ad46134c7ea9cc3d33fc09a037d2a5e", (1672, 126)),
)
BOX = (0, 815, 1672, 941)
EXPECTED = "3b1a4d57f80d1d061a48ae85b10c367012269c51dd56d1a6f7c265940f5bb2f7"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load(root, spec):
    rel, digest, size = spec
    path = root / rel
    if sha(path.read_bytes()) != digest:
        raise ValueError(f"Source SHA-256 mismatch: {path}")
    with Image.open(path) as im:
        im.load()
        if im.mode != "RGBA" or im.size != size:
            raise ValueError(f"Source format mismatch: {path}")
        return im.copy()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise ValueError("Output must be new; never overwrite inputs")
    original, patch = (load(args.root, s) for s in SPECS)
    alpha = original.getchannel("A").tobytes()
    if patch.getchannel("A").tobytes() != original.crop(BOX).getchannel("A").tobytes():
        raise ValueError("Patch alpha differs")
    original.paste(patch, BOX[:2])
    if original.getchannel("A").tobytes() != alpha or sha(original.tobytes()) != EXPECTED:
        raise ValueError("Decoded replay differs")
    output.parent.mkdir(parents=True, exist_ok=True)
    original.save(output, format="PNG", optimize=True)
    with Image.open(output) as im:
        im.load()
        if im.mode != "RGBA" or im.size != (1672, 941) or sha(im.tobytes()) != EXPECTED:
            raise ValueError("Output roundtrip mismatch")
    print(f"Candidate only: {output} SHA-256 {sha(output.read_bytes())}")

if __name__ == "__main__":
    main()
